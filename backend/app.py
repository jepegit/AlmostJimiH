#!/usr/bin/env python3
"""
AlmostJimiH - Real-time Music Analysis Backend
Main Flask application with WebSocket support for real-time audio analysis
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import threading
import time
import json
import logging
from audio_processor import AudioProcessor
from chord_detector import ChordDetector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'almostjimih_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global components
audio_processor = None
chord_detector = None
is_listening = False
analysis_thread = None

class AlmostJimiHServer:
    def __init__(self):
        self.audio_processor = AudioProcessor()
        self.chord_detector = ChordDetector()
        self.is_listening = False
        self.current_key = None
        self.current_chords = []
        self.confidence = 0
        
    def start_listening(self):
        """Start the audio analysis process"""
        try:
            self.audio_processor.start_capture()
            self.is_listening = True
            logger.info("Started audio capture and analysis")
            return True
        except Exception as e:
            logger.error(f"Failed to start listening: {e}")
            return False
    
    def stop_listening(self):
        """Stop the audio analysis process"""
        try:
            self.audio_processor.stop_capture()
            self.is_listening = False
            self.current_key = None
            self.current_chords = []
            self.confidence = 0
            logger.info("Stopped audio capture and analysis")
            return True
        except Exception as e:
            logger.error(f"Failed to stop listening: {e}")
            return False
    
    def process_audio_chunk(self, audio_data):
        """Process a chunk of audio data and return analysis results"""
        try:
            # Get spectrogram data
            spectrogram = self.audio_processor.get_spectrogram(audio_data)
            
            # Detect key and chords
            key_info = self.chord_detector.detect_key(audio_data)
            chord_info = self.chord_detector.detect_current_chord(audio_data)
            
            # Update internal state
            if key_info['confidence'] > 0.7:
                self.current_key = key_info['key']
                self.current_chords = key_info['chords']
                self.confidence = key_info['confidence'] * 100
            
            return {
                'spectrogram': spectrogram,
                'key': self.current_key,
                'chords': self.current_chords,
                'current_chord': chord_info['chord'] if chord_info['confidence'] > 0.6 else None,
                'confidence': self.confidence,
                'audio_level': self.audio_processor.get_audio_level(audio_data),
                'timestamp': time.time()
            }
        except Exception as e:
            logger.error(f"Error processing audio chunk: {e}")
            return None

# Initialize server
server = AlmostJimiHServer()

@app.route('/')
def index():
    """Serve the main application page"""
    return jsonify({
        'message': 'AlmostJimiH Backend API',
        'version': '1.0.0',
        'status': 'running'
    })

@app.route('/api/status')
def get_status():
    """Get current system status"""
    return jsonify({
        'is_listening': server.is_listening,
        'current_key': server.current_key,
        'current_chords': server.current_chords,
        'confidence': server.confidence
    })

@app.route('/api/start', methods=['POST'])
def start_listening():
    """Start audio analysis"""
    global analysis_thread
    
    if server.start_listening():
        # Start analysis thread
        if analysis_thread is None or not analysis_thread.is_alive():
            analysis_thread = threading.Thread(target=audio_analysis_loop)
            analysis_thread.daemon = True
            analysis_thread.start()
        
        return jsonify({'success': True, 'message': 'Started listening'})
    else:
        return jsonify({'success': False, 'message': 'Failed to start listening'}), 500

@app.route('/api/stop', methods=['POST'])
def stop_listening():
    """Stop audio analysis"""
    if server.stop_listening():
        return jsonify({'success': True, 'message': 'Stopped listening'})
    else:
        return jsonify({'success': False, 'message': 'Failed to stop listening'}), 500

def audio_analysis_loop():
    """Main audio analysis loop that runs in a separate thread"""
    logger.info("Starting audio analysis loop")
    
    while server.is_listening:
        try:
            # Get audio data from the processor
            audio_data = server.audio_processor.get_audio_chunk()
            
            if audio_data is not None:
                # Process the audio chunk
                results = server.process_audio_chunk(audio_data)
                
                if results:
                    # Emit results to connected clients via WebSocket
                    socketio.emit('analysis_update', results)
            
            # Small delay to prevent overwhelming the system
            time.sleep(0.1)
            
        except Exception as e:
            logger.error(f"Error in audio analysis loop: {e}")
            time.sleep(0.5)
    
    logger.info("Audio analysis loop stopped")

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info(f"Client connected: {request.sid}")
    emit('status', {
        'connected': True,
        'is_listening': server.is_listening,
        'current_key': server.current_key,
        'confidence': server.confidence
    })

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info(f"Client disconnected: {request.sid}")

@socketio.on('start_listening')
def handle_start_listening():
    """Handle start listening request from client"""
    global analysis_thread
    
    if server.start_listening():
        if analysis_thread is None or not analysis_thread.is_alive():
            analysis_thread = threading.Thread(target=audio_analysis_loop)
            analysis_thread.daemon = True
            analysis_thread.start()
        
        emit('listening_started', {'success': True})
        logger.info("Client requested start listening - success")
    else:
        emit('listening_started', {'success': False, 'error': 'Failed to start audio capture'})
        logger.error("Client requested start listening - failed")

@socketio.on('stop_listening')
def handle_stop_listening():
    """Handle stop listening request from client"""
    if server.stop_listening():
        emit('listening_stopped', {'success': True})
        logger.info("Client requested stop listening - success")
    else:
        emit('listening_stopped', {'success': False, 'error': 'Failed to stop audio capture'})
        logger.error("Client requested stop listening - failed")

if __name__ == '__main__':
    print("=" * 60)
    print("🎸 AlmostJimiH Backend Server")
    print("=" * 60)
    print("Real-time Music Analysis & Guitar Learning")
    print(f"Server starting on http://localhost:5000")
    print("WebSocket endpoint: ws://localhost:5000")
    print("=" * 60)
    
    try:
        # Run the Flask-SocketIO server
        socketio.run(
            app, 
            host='0.0.0.0', 
            port=5000, 
            debug=True, 
            use_reloader=False  # Disable reloader to prevent thread issues
        )
    except KeyboardInterrupt:
        print("\n🛑 Server shutdown requested by user")
        if server.is_listening:
            server.stop_listening()
        print("👋 AlmostJimiH Backend stopped")
    except Exception as e:
        logger.error(f"Server error: {e}")
        if server.is_listening:
            server.stop_listening()