#!/usr/bin/env python3
"""
AudioProcessor - Handles system audio capture and basic audio processing
Captures "What You Hear" audio from the system (like Spotify, YouTube, etc.)
"""

import numpy as np
import sounddevice as sd
import librosa
import queue
import threading
import logging
from scipy import signal
import time

logger = logging.getLogger(__name__)

class AudioProcessor:
    def __init__(self, sample_rate=44100, channels=1, chunk_size=4096):
        """
        Initialize the audio processor
        
        Args:
            sample_rate (int): Audio sample rate in Hz
            channels (int): Number of audio channels (1 for mono, 2 for stereo)
            chunk_size (int): Size of audio chunks to process
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.is_capturing = False
        self.audio_queue = queue.Queue()
        self.capture_thread = None
        self.current_chunk = None
        
        # Audio processing parameters
        self.window_size = 2048
        self.hop_length = 512
        self.n_fft = 2048
        
        # Find the best audio device for system capture
        self.input_device = self._find_system_audio_device()
        
        logger.info(f"AudioProcessor initialized: {sample_rate}Hz, {channels} channel(s), chunk size: {chunk_size}")
    
    def _find_system_audio_device(self):
        """
        Find the best audio input device for capturing system audio
        Looks for loopback devices, stereo mix, or similar
        """
        devices = sd.query_devices()
        
        # Look for specific device types that can capture system audio
        loopback_keywords = ['loopback', 'stereo mix', 'what u hear', 'wave out mix', 'speakers']
        
        best_device = None
        best_score = -1
        
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                device_name = device['name'].lower()
                
                # Score based on keywords
                score = 0
                for keyword in loopback_keywords:
                    if keyword in device_name:
                        score += 10
                
                # Prefer devices with higher sample rates
                if device['default_samplerate'] >= 44100:
                    score += 5
                
                # Prefer stereo devices
                if device['max_input_channels'] >= 2:
                    score += 3
                
                if score > best_score:
                    best_score = score
                    best_device = i
        
        if best_device is not None:
            device_info = devices[best_device]
            logger.info(f"Selected audio device: {device_info['name']} (ID: {best_device})")
            return best_device
        else:
            logger.warning("No optimal system audio device found, using default input")
            return None
    
    def start_capture(self):
        """Start capturing audio from the system"""
        if self.is_capturing:
            logger.warning("Audio capture is already running")
            return
        
        try:
            self.is_capturing = True
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            logger.info("Audio capture started")
        except Exception as e:
            logger.error(f"Failed to start audio capture: {e}")
            self.is_capturing = False
            raise
    
    def stop_capture(self):
        """Stop capturing audio"""
        if not self.is_capturing:
            return
        
        self.is_capturing = False
        if self.capture_thread and self.capture_thread.is_alive():
            self.capture_thread.join(timeout=2.0)
        
        # Clear the queue
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        logger.info("Audio capture stopped")
    
    def _capture_loop(self):
        """Main audio capture loop"""
        def audio_callback(indata, frames, time, status):
            """Callback function for audio input"""
            if status:
                logger.warning(f"Audio callback status: {status}")
            
            # Convert to mono if stereo
            if indata.shape[1] > 1:
                mono_data = np.mean(indata, axis=1)
            else:
                mono_data = indata[:, 0]
            
            # Add to queue for processing
            try:
                self.audio_queue.put_nowait(mono_data.copy())
                self.current_chunk = mono_data.copy()
            except queue.Full:
                logger.warning("Audio queue is full, dropping frames")
        
        try:
            with sd.InputStream(
                device=self.input_device,
                channels=2,  # Capture stereo to handle most system audio
                samplerate=self.sample_rate,
                blocksize=self.chunk_size,
                callback=audio_callback,
                dtype=np.float32
            ):
                logger.info("Audio input stream started")
                while self.is_capturing:
                    time.sleep(0.1)
        except Exception as e:
            logger.error(f"Error in audio capture loop: {e}")
            self.is_capturing = False
    
    def get_audio_chunk(self):
        """Get the most recent audio chunk"""
        try:
            # Get the latest chunk, discarding older ones
            latest_chunk = None
            while not self.audio_queue.empty():
                try:
                    latest_chunk = self.audio_queue.get_nowait()
                except queue.Empty:
                    break
            
            return latest_chunk if latest_chunk is not None else self.current_chunk
        except Exception as e:
            logger.error(f"Error getting audio chunk: {e}")
            return None
    
    def get_audio_level(self, audio_data):
        """
        Calculate the current audio level (volume)
        
        Args:
            audio_data (np.array): Audio samples
            
        Returns:
            float: Audio level from 0-100
        """
        if audio_data is None or len(audio_data) == 0:
            return 0
        
        try:
            # Calculate RMS (Root Mean Square) for volume level
            rms = np.sqrt(np.mean(audio_data ** 2))
            
            # Convert to dB and normalize to 0-100 scale
            if rms > 0:
                db_level = 20 * np.log10(rms)
                # Normalize from typical range (-60 to 0 dB) to 0-100
                normalized = max(0, min(100, (db_level + 60) / 60 * 100))
                return normalized
            else:
                return 0
        except Exception as e:
            logger.error(f"Error calculating audio level: {e}")
            return 0
    
    def get_spectrogram(self, audio_data, n_freq_bins=50):
        """
        Generate spectrogram data for visualization
        
        Args:
            audio_data (np.array): Audio samples
            n_freq_bins (int): Number of frequency bins to return
            
        Returns:
            list: List of frequency magnitude data for visualization
        """
        if audio_data is None or len(audio_data) < self.window_size:
            return []
        
        try:
            # Compute Short-Time Fourier Transform
            frequencies, times, Zxx = signal.stft(
                audio_data,
                fs=self.sample_rate,
                window='hann',
                nperseg=self.window_size,
                noverlap=self.window_size // 2,
                nfft=self.n_fft
            )
            
            # Get magnitude spectrum
            magnitude = np.abs(Zxx)
            
            # Take the most recent time slice
            if magnitude.shape[1] > 0:
                current_spectrum = magnitude[:, -1]
                
                # Reduce to desired number of frequency bins
                if len(current_spectrum) > n_freq_bins:
                    # Downsample by averaging
                    bin_size = len(current_spectrum) // n_freq_bins
                    downsampled = []
                    for i in range(n_freq_bins):
                        start_idx = i * bin_size
                        end_idx = min((i + 1) * bin_size, len(current_spectrum))
                        avg_magnitude = np.mean(current_spectrum[start_idx:end_idx])
                        
                        downsampled.append({
                            'frequency': frequencies[start_idx],
                            'magnitude': float(avg_magnitude * 100),  # Scale for visualization
                            'time': time.time()
                        })
                    
                    return downsampled
                else:
                    return [
                        {
                            'frequency': float(frequencies[i]),
                            'magnitude': float(current_spectrum[i] * 100),
                            'time': time.time()
                        }
                        for i in range(len(current_spectrum))
                    ]
            
            return []
            
        except Exception as e:
            logger.error(f"Error generating spectrogram: {e}")
            return []
    
    def get_device_info(self):
        """Get information about available audio devices"""
        devices = sd.query_devices()
        return {
            'devices': [
                {
                    'id': i,
                    'name': device['name'],
                    'channels': device['max_input_channels'],
                    'sample_rate': device['default_samplerate']
                }
                for i, device in enumerate(devices)
                if device['max_input_channels'] > 0
            ],
            'current_device': self.input_device,
            'sample_rate': self.sample_rate
        }

if __name__ == "__main__":
    """Test the AudioProcessor"""
    import matplotlib.pyplot as plt
    
    print("Testing AudioProcessor...")
    processor = AudioProcessor()
    
    print("Available devices:")
    device_info = processor.get_device_info()
    for device in device_info['devices']:
        marker = " <- SELECTED" if device['id'] == device_info['current_device'] else ""
        print(f"  {device['id']}: {device['name']} ({device['channels']} ch, {device['sample_rate']} Hz){marker}")
    
    print(f"\nStarting audio capture for 5 seconds...")
    processor.start_capture()
    
    try:
        for i in range(50):  # 5 seconds at 10 FPS
            chunk = processor.get_audio_chunk()
            if chunk is not None:
                level = processor.get_audio_level(chunk)
                spectrogram = processor.get_spectrogram(chunk)
                print(f"Audio level: {level:.1f}%, Spectrogram bins: {len(spectrogram)}")
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Interrupted by user")
    
    processor.stop_capture()
    print("AudioProcessor test completed")