# 🎸 AlmostJimiH

**Real-time Music Analysis & Guitar Learning Tool**

AlmostJimiH is an intelligent music analysis application that listens to system audio (Spotify, YouTube, etc.) and provides real-time key detection, chord identification, and guitar tablature suggestions. Perfect for musicians who want to learn songs by ear with visual feedback and music theory assistance.

## ✨ Features

### 🎵 Real-time Audio Analysis
- **System Audio Capture**: Listens to any audio playing on your computer
- **Live Spectrograms**: Beautiful frequency visualizations
- **Key Detection**: Automatically identifies musical keys using advanced algorithms
- **Chord Recognition**: Detects currently playing chords with confidence scores

### 🎸 Guitar Learning Tools  
- **Interactive Fretboard**: Visual chord fingerings with finger positions
- **Complete Chord Database**: 200+ guitar chord fingerings (major, minor, diminished)
- **Tablature Suggestions**: Simplified tabs focusing on melody
- **All Key Support**: Works with all 24 major and minor keys

### 🎨 Beautiful Interface
- **Modern UI**: Glassmorphism design with smooth animations
- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Live data streaming via WebSockets
- **Visual Feedback**: Audio levels, spectrograms, and progress indicators

## 🏗️ Architecture

```
AlmostJimiH/
├── backend/                 # Python Flask + SocketIO server
│   ├── app.py              # Main application server
│   ├── audio_processor.py  # System audio capture & analysis  
│   ├── chord_detector.py   # AI-powered music analysis
│   └── requirements.txt    # Python dependencies
├── frontend/               # React web application
│   ├── src/               
│   │   └── App.js         # Main React component
│   ├── public/
│   └── package.json       # Node.js dependencies
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

**System Requirements:**
- Python 3.8+
- Node.js 16+
- Audio loopback capability (most modern systems)

**System Dependencies:**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install portaudio19-dev python3-dev python3-pip nodejs npm

# macOS  
brew install portaudio node npm
pip3 install --upgrade pip

# Windows
# Install Python from python.org
# Install Node.js from nodejs.org
# Most packages have pre-built wheels
```

### Backend Setup

1. **Clone and navigate to your repository:**
   ```bash
   git clone https://github.com/jepegit/AlmostJimiH.git
   cd AlmostJimiH
   ```

2. **Create Python virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Test audio setup:**
   ```bash
   python audio_processor.py  # Test system audio capture
   python chord_detector.py   # Test music analysis
   ```

5. **Start the backend server:**
   ```bash
   python app.py
   ```
   
   You should see:
   ```
   🎸 AlmostJimiH Backend Server
   ========================================
   Server starting on http://localhost:5000
   WebSocket endpoint: ws://localhost:5000
   ```

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd ../frontend  # From backend directory
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```

4. **Open your browser:**
   ```
   http://localhost:3000
   ```

## 🎯 Usage Guide

### Basic Operation

1. **Start the Application:**
   - Launch both backend (`python app.py`) and frontend (`npm start`)
   - Open http://localhost:3000 in your browser

2. **Begin Audio Analysis:**
   - Click "Start Listening" button
   - Play music in Spotify, YouTube, or any audio application
   - Watch real-time spectrograms and analysis

3. **View Results:**
   - **Key Detection**: See detected musical key with confidence
   - **Chord Progression**: View chords available in the key
   - **Current Chord**: See the currently playing chord highlighted
   - **Guitar Fretboard**: Interactive fingering diagrams

### Advanced Features

- **Multiple Key Support**: Works with all major and minor keys
- **Enharmonic Recognition**: Handles both sharp/flat naming (F#/Gb)
- **Chord Progressions**: Suggests common progressions for detected keys
- **Audio Device Selection**: Automatically finds best system audio input

### Troubleshooting

**No Audio Detected:**
- Ensure system audio is playing
- Check microphone permissions
- Try different audio applications
- Run `python audio_processor.py` to test audio capture

**Key Detection Issues:**
- Ensure music has clear harmonic content (not just percussion)
- Try songs with prominent chords/piano
- Acoustic and classical music work best

**WebSocket Connection Errors:**
- Ensure backend server is running on port 5000
- Check firewall settings
- Try refreshing the frontend page

## 🔧 Configuration

### Audio Settings
Edit `audio_processor.py` to customize:
```python
class AudioProcessor:
    def __init__(self, sample_rate=44100, channels=1, chunk_size=4096):
        # Adjust sample rate for quality vs performance
        # Increase chunk_size for more stable analysis
        # Set channels=2 for stereo capture
```

### Analysis Parameters  
Edit `chord_detector.py` to tune sensitivity:
```python
class ChordDetector:
    def __init__(self, sample_rate=44100):
        self.hop_length = 512     # Lower = more responsive
        self.n_fft = 2048        # Higher = better frequency resolution
```

### Frontend Settings
Edit the React component to customize UI:
- Spectrogram colors and animations
- Chord display layout  
- Audio level thresholds
- Update frequency

## 🎼 Music Theory

AlmostJimiH uses advanced music theory algorithms:

### Key Detection
- **Krumhansl-Schmuckler Algorithm**: Compares audio chroma to key profiles
- **24 Key Support**: All major and minor keys
- **Confidence Scoring**: Reliability indicators for detection

### Chord Recognition  
- **Chroma Feature Analysis**: 12-tone chromatic analysis
- **Template Matching**: Compares to known chord patterns
- **Triad Support**: Major, minor, and diminished chords

### Guitar Integration
- **Standard Tuning**: E-A-D-G-B-E fingerings
- **Multiple Positions**: Various fret positions per chord
- **Beginner Friendly**: Focuses on open and simple barre chords

## 🛠️ Development

### Adding New Features

**Custom Chord Types:**
1. Add chord templates to `chord_detector.py`
2. Update fingering database in React frontend
3. Add template matching logic

**New Audio Sources:**
1. Extend `audio_processor.py` device detection
2. Add ASIO/Core Audio support for pro interfaces
3. Implement file-based analysis

**Enhanced UI:**
1. Add new React components
2. Implement additional visualizations
3. Create chord progression trainers

### API Endpoints

**REST API:**
- `GET /api/status` - Current analysis status
- `POST /api/start` - Start audio analysis  
- `POST /api/stop` - Stop audio analysis

**WebSocket Events:**
- `analysis_update` - Real-time analysis data
- `listening_started` - Analysis started confirmation
- `listening_stopped` - Analysis stopped confirmation

### Data Formats

**Analysis Update:**
```json
{
    "spectrogram": [{"frequency": 440, "magnitude": 85, "time": 1234567890}],
    "key": "G Major", 
    "chords": ["G", "Am", "Bm", "C", "D", "Em", "F#dim"],
    "current_chord": "G",
    "confidence": 87,
    "audio_level": 65,
    "timestamp": 1234567890
}
```

## 📚 References

### Music Theory
- Krumhansl, C. L. (1990). *Cognitive Foundations of Musical Pitch*
- Temperley, D. (2001). *The Cognition of Basic Musical Structures*

### Audio Analysis
- [Librosa Documentation](https://librosa.org/)
- [Music21 Documentation](https://web.mit.edu/music21/)

### Guitar Resources
- [Ultimate Guitar Chord Database](https://www.ultimate-guitar.com/)
- [Guitar Fretboard Theory](https://www.guitarfretboard.com/)

## 🤝 Contributing

We welcome contributions! Here's how to help:

1. **Fork the repository**
2. **Create a feature branch:** `git checkout -b feature/amazing-feature`
3. **Make your changes and test thoroughly**
4. **Commit with clear messages:** `git commit -m 'Add amazing feature'`
5. **Push to your branch:** `git push origin feature/amazing-feature`
6. **Open a Pull Request**

### Development Guidelines
- Follow PEP 8 for Python code
- Use ESLint configuration for JavaScript
- Add tests for new features
- Update documentation for API changes

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **librosa** team for excellent audio analysis tools
- **music21** developers for music theory framework
- **Flask-SocketIO** for real-time communication
- **React** community for frontend framework
- **Guitar community** for chord fingering databases

---

**Made with ❤️ for musicians who want to learn by ear**

*AlmostJimiH - Because we're all trying to get a little closer to greatness* 🎸