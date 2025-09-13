#!/usr/bin/env python3
"""
ChordDetector - Advanced music analysis using librosa and music theory
Detects keys, chords, and musical progressions from audio data
"""

import numpy as np
import librosa
import logging
from scipy import signal
from collections import defaultdict, Counter
import music21
from music21 import key, scale, pitch, chord, stream
import warnings

# Suppress music21 warnings
warnings.filterwarnings('ignore', category=UserWarning)

logger = logging.getLogger(__name__)

class ChordDetector:
    def __init__(self, sample_rate=44100):
        """
        Initialize the chord detector with music theory knowledge
        
        Args:
            sample_rate (int): Audio sample rate
        """
        self.sample_rate = sample_rate
        self.hop_length = 512
        self.n_fft = 2048
        
        # Chromatic scale mapping
        self.chromatic_notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        self.note_to_index = {note: i for i, note in enumerate(self.chromatic_notes)}
        
        # Key signatures and their chord progressions
        self.key_signatures = {
            # Major keys
            'C Major': ['C', 'Dm', 'Em', 'F', 'G', 'Am', 'Bdim'],
            'G Major': ['G', 'Am', 'Bm', 'C', 'D', 'Em', 'F#dim'],
            'D Major': ['D', 'Em', 'F#m', 'G', 'A', 'Bm', 'C#dim'],
            'A Major': ['A', 'Bm', 'C#m', 'D', 'E', 'F#m', 'G#dim'],
            'E Major': ['E', 'F#m', 'G#m', 'A', 'B', 'C#m', 'D#dim'],
            'B Major': ['B', 'C#m', 'D#m', 'E', 'F#', 'G#m', 'A#dim'],
            'F# Major': ['F#', 'G#m', 'A#m', 'B', 'C#', 'D#m', 'Edim'],
            'Db Major': ['Db', 'Ebm', 'Fm', 'Gb', 'Ab', 'Bbm', 'Cdim'],
            'Ab Major': ['Ab', 'Bbm', 'Cm', 'Db', 'Eb', 'Fm', 'Gdim'],
            'Eb Major': ['Eb', 'Fm', 'Gm', 'Ab', 'Bb', 'Cm', 'Ddim'],
            'Bb Major': ['Bb', 'Cm', 'Dm', 'Eb', 'F', 'Gm', 'Adim'],
            'F Major': ['F', 'Gm', 'Am', 'Bb', 'C', 'Dm', 'Edim'],
            
            # Minor keys
            'A Minor': ['Am', 'Bdim', 'C', 'Dm', 'Em', 'F', 'G'],
            'E Minor': ['Em', 'F#dim', 'G', 'Am', 'Bm', 'C', 'D'],
            'B Minor': ['Bm', 'C#dim', 'D', 'Em', 'F#m', 'G', 'A'],
            'F# Minor': ['F#m', 'G#dim', 'A', 'Bm', 'C#m', 'D', 'E'],
            'C# Minor': ['C#m', 'D#dim', 'E', 'F#m', 'G#m', 'A', 'B'],
            'G# Minor': ['G#m', 'A#dim', 'B', 'C#m', 'D#m', 'E', 'F#'],
            'Eb Minor': ['Ebm', 'Fdim', 'Gb', 'Abm', 'Bbm', 'B', 'Db'],
            'Bb Minor': ['Bbm', 'Cdim', 'Db', 'Ebm', 'Fm', 'Gb', 'Ab'],
            'F Minor': ['Fm', 'Gdim', 'Ab', 'Bbm', 'Cm', 'Db', 'Eb'],
            'C Minor': ['Cm', 'Ddim', 'Eb', 'Fm', 'Gm', 'Ab', 'Bb'],
            'G Minor': ['Gm', 'Adim', 'Bb', 'Cm', 'Dm', 'Eb', 'F'],
            'D Minor': ['Dm', 'Edim', 'F', 'Gm', 'Am', 'Bb', 'C']
        }
        
        # Major key templates (Krumhansl-Schmuckler key profiles)
        self.major_template = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
        self.minor_template = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
        
        # Chord templates for major and minor triads
        self.chord_templates = {
            'major': np.array([1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0]),
            'minor': np.array([1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0]),
            'diminished': np.array([1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0])
        }
        
        logger.info("ChordDetector initialized with music theory database")
    
    def extract_chroma_features(self, audio_data):
        """
        Extract chromatic features from audio data
        
        Args:
            audio_data (np.array): Audio samples
            
        Returns:
            np.array: 12-dimensional chroma vector
        """
        if audio_data is None or len(audio_data) < self.n_fft:
            return np.zeros(12)
        
        try:
            # Extract chroma features using librosa
            chroma = librosa.feature.chroma_stft(
                y=audio_data,
                sr=self.sample_rate,
                hop_length=self.hop_length,
                n_fft=self.n_fft
            )
            
            # Average over time to get a single chroma vector
            chroma_mean = np.mean(chroma, axis=1)
            
            # Normalize
            if np.sum(chroma_mean) > 0:
                chroma_mean = chroma_mean / np.sum(chroma_mean)
            
            return chroma_mean
            
        except Exception as e:
            logger.error(f"Error extracting chroma features: {e}")
            return np.zeros(12)
    
    def detect_key(self, audio_data):
        """
        Detect the musical key of the audio using Krumhansl-Schmuckler algorithm
        
        Args:
            audio_data (np.array): Audio samples
            
        Returns:
            dict: Key detection results with confidence
        """
        if audio_data is None or len(audio_data) == 0:
            return {'key': None, 'chords': [], 'confidence': 0}
        
        try:
            # Extract chroma features
            chroma = self.extract_chroma_features(audio_data)
            
            if np.sum(chroma) == 0:
                return {'key': None, 'chords': [], 'confidence': 0}
            
            best_correlation = -1
            best_key = None
            best_mode = None
            
            # Test all 12 major and minor keys
            for root in range(12):
                # Test major key
                major_template_shifted = np.roll(self.major_template, root)
                major_correlation = np.corrcoef(chroma, major_template_shifted)[0, 1]
                
                if not np.isnan(major_correlation) and major_correlation > best_correlation:
                    best_correlation = major_correlation
                    best_key = self.chromatic_notes[root]
                    best_mode = 'Major'
                
                # Test minor key
                minor_template_shifted = np.roll(self.minor_template, root)
                minor_correlation = np.corrcoef(chroma, minor_template_shifted)[0, 1]
                
                if not np.isnan(minor_correlation) and minor_correlation > best_correlation:
                    best_correlation = minor_correlation
                    best_key = self.chromatic_notes[root]
                    best_mode = 'Minor'
            
            if best_key and best_mode:
                key_name = f"{best_key} {best_mode}"
                confidence = max(0, min(1, best_correlation))  # Normalize to 0-1
                
                # Get chords for this key
                chords = self.key_signatures.get(key_name, [])
                
                return {
                    'key': key_name,
                    'chords': chords,
                    'confidence': confidence
                }
            
            return {'key': None, 'chords': [], 'confidence': 0}
            
        except Exception as e:
            logger.error(f"Error detecting key: {e}")
            return {'key': None, 'chords': [], 'confidence': 0}
    
    def detect_current_chord(self, audio_data):
        """
        Detect the currently playing chord
        
        Args:
            audio_data (np.array): Audio samples
            
        Returns:
            dict: Chord detection results
        """
        if audio_data is None or len(audio_data) == 0:
            return {'chord': None, 'confidence': 0}
        
        try:
            # Extract chroma features
            chroma = self.extract_chroma_features(audio_data)
            
            if np.sum(chroma) == 0:
                return {'chord': None, 'confidence': 0}
            
            best_match = None
            best_score = -1
            
            # Test all possible chords
            for root in range(12):
                root_note = self.chromatic_notes[root]
                
                # Test major chord
                major_template = np.roll(self.chord_templates['major'], root)
                major_score = np.dot(chroma, major_template)
                
                if major_score > best_score:
                    best_score = major_score
                    best_match = root_note
                
                # Test minor chord
                minor_template = np.roll(self.chord_templates['minor'], root)
                minor_score = np.dot(chroma, minor_template)
                
                if minor_score > best_score:
                    best_score = minor_score
                    best_match = f"{root_note}m"
                
                # Test diminished chord
                dim_template = np.roll(self.chord_templates['diminished'], root)
                dim_score = np.dot(chroma, dim_template)
                
                if dim_score > best_score:
                    best_score = dim_score
                    best_match = f"{root_note}dim"
            
            # Calculate confidence based on score strength
            confidence = min(1.0, max(0.0, best_score / 2.0))
            
            return {
                'chord': best_match,
                'confidence': confidence
            }
            
        except Exception as e:
            logger.error(f"Error detecting chord: {e}")
            return {'chord': None, 'confidence': 0}
    
    def analyze_chord_progression(self, audio_segments):
        """
        Analyze a sequence of audio segments to detect chord progressions
        
        Args:
            audio_segments (list): List of audio data segments
            
        Returns:
            dict: Chord progression analysis
        """
        if not audio_segments:
            return {'progression': [], 'key': None, 'confidence': 0}
        
        try:
            detected_chords = []
            key_votes = Counter()
            
            # Analyze each segment
            for segment in audio_segments:
                # Detect key for this segment
                key_info = self.detect_key(segment)
                if key_info['key']:
                    key_votes[key_info['key']] += key_info['confidence']
                
                # Detect chord for this segment
                chord_info = self.detect_current_chord(segment)
                if chord_info['chord'] and chord_info['confidence'] > 0.5:
                    detected_chords.append(chord_info['chord'])
            
            # Determine most likely key
            most_likely_key = key_votes.most_common(1)[0][0] if key_votes else None
            key_confidence = key_votes[most_likely_key] / len(audio_segments) if most_likely_key else 0
            
            return {
                'progression': detected_chords,
                'key': most_likely_key,
                'confidence': key_confidence
            }
            
        except Exception as e:
            logger.error(f"Error analyzing chord progression: {e}")
            return {'progression': [], 'key': None, 'confidence': 0}
    
    def get_scale_notes(self, key_signature):
        """
        Get the notes in a given key signature
        
        Args:
            key_signature (str): Key signature (e.g., "C Major", "A Minor")
            
        Returns:
            list: List of notes in the scale
        """
        try:
            if not key_signature or key_signature not in self.key_signatures:
                return []
            
            # Parse key signature
            parts = key_signature.split()
            if len(parts) != 2:
                return []
            
            root_note = parts[0]
            mode = parts[1].lower()
            
            # Get root note index
            if root_note not in self.note_to_index:
                return []
            
            root_index = self.note_to_index[root_note]
            
            # Define scale intervals
            if mode == 'major':
                intervals = [0, 2, 4, 5, 7, 9, 11]  # Major scale intervals
            elif mode == 'minor':
                intervals = [0, 2, 3, 5, 7, 8, 10]  # Natural minor scale intervals
            else:
                return []
            
            # Generate scale notes
            scale_notes = []
            for interval in intervals:
                note_index = (root_index + interval) % 12
                scale_notes.append(self.chromatic_notes[note_index])
            
            return scale_notes
            
        except Exception as e:
            logger.error(f"Error getting scale notes: {e}")
            return []
    
    def suggest_chord_progressions(self, key_signature):
        """
        Suggest common chord progressions for a given key
        
        Args:
            key_signature (str): Key signature
            
        Returns:
            list: List of suggested chord progressions
        """
        if not key_signature or key_signature not in self.key_signatures:
            return []
        
        chords = self.key_signatures[key_signature]
        
        # Common chord progressions (using Roman numeral positions)
        common_progressions = [
            [0, 3, 5, 4],  # I-IV-vi-V
            [0, 5, 3, 4],  # I-vi-IV-V
            [5, 3, 0, 4],  # vi-IV-I-V
            [0, 4, 5, 3],  # I-V-vi-IV
            [0, 1, 3, 4],  # I-ii-IV-V
            [0, 6, 3, 4]   # I-vii°-IV-V
        ]
        
        suggestions = []
        for progression in common_progressions:
            try:
                chord_names = [chords[i] for i in progression if i < len(chords)]
                if len(chord_names) == len(progression):
                    suggestions.append(chord_names)
            except (IndexError, KeyError):
                continue
        
        return suggestions
    
    def get_chord_info(self, chord_name):
        """
        Get detailed information about a chord
        
        Args:
            chord_name (str): Name of the chord
            
        Returns:
            dict: Chord information including notes and intervals
        """
        try:
            # Parse chord name
            root = chord_name[0]
            if len(chord_name) > 1 and chord_name[1] in ['#', 'b']:
                root = chord_name[:2]
                suffix = chord_name[2:]
            else:
                suffix = chord_name[1:]
            
            if root not in self.note_to_index:
                return {'notes': [], 'intervals': [], 'type': 'unknown'}
            
            root_index = self.note_to_index[root]
            
            # Determine chord type and intervals
            if suffix == '' or suffix.lower() == 'maj':
                intervals = [0, 4, 7]  # Major triad
                chord_type = 'major'
            elif suffix == 'm' or suffix.lower() == 'min':
                intervals = [0, 3, 7]  # Minor triad
                chord_type = 'minor'
            elif suffix == 'dim':
                intervals = [0, 3, 6]  # Diminished triad
                chord_type = 'diminished'
            elif suffix == 'aug':
                intervals = [0, 4, 8]  # Augmented triad
                chord_type = 'augmented'
            elif suffix == '7':
                intervals = [0, 4, 7, 10]  # Dominant 7th
                chord_type = 'dominant7'
            elif suffix == 'maj7':
                intervals = [0, 4, 7, 11]  # Major 7th
                chord_type = 'major7'
            elif suffix == 'm7':
                intervals = [0, 3, 7, 10]  # Minor 7th
                chord_type = 'minor7'
            else:
                intervals = [0, 4, 7]  # Default to major
                chord_type = 'major'
            
            # Generate chord notes
            chord_notes = []
            for interval in intervals:
                note_index = (root_index + interval) % 12
                chord_notes.append(self.chromatic_notes[note_index])
            
            return {
                'notes': chord_notes,
                'intervals': intervals,
                'type': chord_type,
                'root': root
            }
            
        except Exception as e:
            logger.error(f"Error getting chord info for {chord_name}: {e}")
            return {'notes': [], 'intervals': [], 'type': 'unknown'}

if __name__ == "__main__":
    """Test the ChordDetector"""
    import sounddevice as sd
    import time
    
    print("Testing ChordDetector...")
    detector = ChordDetector()
    
    # Test key signature database
    print(f"Loaded {len(detector.key_signatures)} key signatures")
    
    # Test with some sample keys
    test_keys = ['C Major', 'G Major', 'A Minor', 'F# Minor']
    for key in test_keys:
        chords = detector.key_signatures.get(key, [])
        scale_notes = detector.get_scale_notes(key)
        progressions = detector.suggest_chord_progressions(key)
        
        print(f"\n{key}:")
        print(f"  Chords: {', '.join(chords)}")
        print(f"  Scale: {', '.join(scale_notes)}")
        print(f"  Suggested progressions: {len(progressions)}")
    
    # Test chord info
    test_chords = ['C', 'Am', 'F#dim', 'Gmaj7']
    print(f"\nChord Analysis:")
    for chord in test_chords:
        info = detector.get_chord_info(chord)
        print(f"  {chord}: {', '.join(info['notes'])} ({info['type']})")
    
    print("ChordDetector test completed")