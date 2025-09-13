import React, { useState, useEffect, useRef } from 'react';
import { Play, Pause, Volume2, Music, Guitar } from 'lucide-react';

const AlmostJimiH = () => {
  const [isListening, setIsListening] = useState(false);
  const [detectedKey, setDetectedKey] = useState('');
  const [confidence, setConfidence] = useState(0);
  const [chords, setChords] = useState([]);
  const [currentChord, setCurrentChord] = useState('');
  const [spectrogramData, setSpectrogramData] = useState([]);
  const [audioLevel, setAudioLevel] = useState(0);
  const canvasRef = useRef(null);
  const animationRef = useRef(null);

  // Guitar chord fingerings for G major scale
  const chordFingerings = {
    'G': { frets: [3, 2, 0, 0, 3, 3], fingers: [3, 1, 0, 0, 3, 4] },
    'Am': { frets: [0, 0, 2, 2, 1, 0], fingers: [0, 0, 2, 3, 1, 0] },
    'Bm': { frets: [2, 2, 4, 4, 3, 2], fingers: [1, 1, 3, 4, 2, 1] },
    'C': { frets: [0, 3, 2, 0, 1, 0], fingers: [0, 3, 2, 0, 1, 0] },
    'D': { frets: [2, 0, 0, 2, 3, 2], fingers: [1, 0, 0, 2, 3, 1] },
    'Em': { frets: [0, 2, 2, 0, 0, 0], fingers: [0, 1, 2, 0, 0, 0] },
    'F#dim': { frets: [2, 0, 1, 2, 1, 2], fingers: [2, 0, 1, 3, 1, 4] }
  };

  // Simulate audio processing with random key detection
  useEffect(() => {
    if (isListening) {
      const interval = setInterval(() => {
        // Simulate audio level fluctuation
        setAudioLevel(Math.random() * 100);
        
        // Simulate key detection progress
        if (Math.random() > 0.7) {
          // Randomly select a key signature
          const keys = Object.keys(keySignatures);
          const randomKey = keys[Math.floor(Math.random() * keys.length)];
          const keyChords = keySignatures[randomKey];
          
          setDetectedKey(randomKey);
          setConfidence(Math.min(confidence + 5, 95));
          setChords(keyChords);
          
          // Rotate through chords in the detected key
          setCurrentChord(keyChords[Math.floor(Math.random() * keyChords.length)]);
        }
        
        // Generate spectrogram data
        const newData = Array.from({ length: 50 }, (_, i) => ({
          frequency: i * 100,
          magnitude: Math.random() * 100,
          time: Date.now()
        }));
        setSpectrogramData(prev => [...prev.slice(-100), ...newData]);
      }, 200);

      return () => clearInterval(interval);
    }
  }, [isListening, confidence]);

  // Animate spectrogram
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      // Draw spectrogram
      spectrogramData.forEach((point, i) => {
        const x = (i / spectrogramData.length) * canvas.width;
        const y = canvas.height - (point.magnitude / 100) * canvas.height;
        const hue = (point.frequency / 100) % 360;
        
        ctx.fillStyle = `hsla(${hue}, 70%, 50%, 0.8)`;
        ctx.fillRect(x, y, 4, canvas.height - y);
      });
      
      // Draw waveform overlay
      ctx.strokeStyle = '#60A5FA';
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (let i = 0; i < canvas.width; i += 4) {
        const amplitude = Math.sin(i * 0.02 + Date.now() * 0.005) * audioLevel * 0.3;
        const y = canvas.height / 2 + amplitude;
        if (i === 0) ctx.moveTo(i, y);
        else ctx.lineTo(i, y);
      }
      ctx.stroke();
      
      animationRef.current = requestAnimationFrame(draw);
    };
    
    if (isListening) {
      draw();
    }
    
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isListening, spectrogramData, audioLevel]);

  const toggleListening = () => {
    setIsListening(!isListening);
    if (!isListening) {
      setDetectedKey('');
      setConfidence(0);
      setChords([]);
      setCurrentChord('');
      setSpectrogramData([]);
    }
  };

  const renderGuitarFretboard = (chord) => {
    const fingering = chordFingerings[chord];
    if (!fingering) return null;

    return (
      <div className="bg-amber-100 p-4 rounded-lg border-2 border-amber-300">
        <h4 className="text-lg font-bold text-amber-800 mb-3">{chord} Chord</h4>
        <div className="grid grid-cols-6 gap-1">
          {fingering.frets.map((fret, stringIndex) => (
            <div key={stringIndex} className="text-center">
              <div className="text-xs text-amber-600 mb-1">
                {6 - stringIndex}
              </div>
              <div className="relative h-16 w-6 bg-amber-200 rounded-sm border border-amber-400">
                {fret > 0 && (
                  <div 
                    className="absolute w-4 h-4 bg-red-500 rounded-full border-2 border-red-700 left-1/2 transform -translate-x-1/2"
                    style={{ top: `${(fret - 1) * 12}px` }}
                  >
                    <span className="text-xs text-white font-bold flex items-center justify-center h-full">
                      {fingering.fingers[stringIndex] || ''}
                    </span>
                  </div>
                )}
                {/* Fret lines */}
                {[1, 2, 3, 4].map(fretLine => (
                  <div 
                    key={fretLine}
                    className="absolute w-full h-px bg-amber-600"
                    style={{ top: `${fretLine * 12}px` }}
                  />
                ))}
              </div>
              <div className="text-xs text-amber-700 mt-1">
                {fret === 0 ? 'O' : fret}
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 text-white p-6">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <Guitar className="w-12 h-12 text-yellow-400 mr-4" />
            <h1 className="text-4xl font-bold bg-gradient-to-r from-yellow-400 to-orange-500 bg-clip-text text-transparent">
              AlmostJimiH
            </h1>
            <Music className="w-12 h-12 text-yellow-400 ml-4" />
          </div>
          <p className="text-xl text-blue-200">
            Real-time Music Analysis & Guitar Learning
          </p>
        </div>

        {/* Main Control Panel */}
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 mb-6 border border-white/20">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-4">
              <button
                onClick={toggleListening}
                className={`flex items-center space-x-2 px-6 py-3 rounded-lg font-semibold transition-all ${
                  isListening
                    ? 'bg-red-500 hover:bg-red-600 text-white'
                    : 'bg-green-500 hover:bg-green-600 text-white'
                }`}
              >
                {isListening ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
                <span>{isListening ? 'Stop Listening' : 'Start Listening'}</span>
              </button>
              
              <div className="flex items-center space-x-2 text-blue-200">
                <Volume2 className="w-5 h-5" />
                <div className="w-32 h-2 bg-gray-600 rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-gradient-to-r from-green-400 to-yellow-400 transition-all duration-200"
                    style={{ width: `${audioLevel}%` }}
                  />
                </div>
              </div>
            </div>

            {detectedKey && (
              <div className="text-right">
                <div className="text-2xl font-bold text-yellow-400">{detectedKey}</div>
                <div className="text-sm text-blue-200">Confidence: {confidence}%</div>
              </div>
            )}
          </div>

          {/* Spectrogram Display */}
          <div className="bg-black/30 rounded-lg p-4 mb-6">
            <h3 className="text-lg font-semibold mb-3 text-center">Audio Analysis</h3>
            <canvas
              ref={canvasRef}
              width={800}
              height={200}
              className="w-full h-48 border border-blue-500/30 rounded"
            />
            {isListening && (
              <div className="mt-2 text-center text-sm text-blue-300">
                {detectedKey ? 'Analyzing chord progressions...' : 'Listening for audio input...'}
              </div>
            )}
          </div>
        </div>

        {/* Results Panel */}
        {detectedKey && (
          <div className="grid md:grid-cols-2 gap-6">
            {/* Key and Chords Info */}
            <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 border border-white/20">
              <h3 className="text-xl font-bold mb-4 text-yellow-400">Key Information</h3>
              <div className="space-y-4">
                <div>
                  <label className="text-blue-200 text-sm">Detected Key:</label>
                  <div className="text-2xl font-bold">{detectedKey}</div>
                </div>
                <div>
                  <label className="text-blue-200 text-sm">Chords in this key:</label>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {chords.map((chord, index) => (
                      <span
                        key={chord}
                        className={`px-3 py-1 rounded-full text-sm font-medium ${
                          chord === currentChord
                            ? 'bg-yellow-500 text-black'
                            : 'bg-blue-600 text-white'
                        }`}
                      >
                        {chord}
                      </span>
                    ))}
                  </div>
                </div>
                {currentChord && (
                  <div>
                    <label className="text-blue-200 text-sm">Currently Playing:</label>
                    <div className="text-xl font-bold text-yellow-400">{currentChord}</div>
                  </div>
                )}
              </div>
            </div>

            {/* Guitar Fretboard */}
            <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 border border-white/20">
              <h3 className="text-xl font-bold mb-4 text-yellow-400">Guitar Fingering</h3>
              {currentChord ? (
                renderGuitarFretboard(currentChord)
              ) : (
                <div className="text-center text-blue-300 py-8">
                  <Guitar className="w-16 h-16 mx-auto mb-4 opacity-50" />
                  <p>Chord fingering will appear here when detected</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Status Messages */}
        {!isListening && (
          <div className="text-center mt-8 p-6 bg-blue-900/30 rounded-xl border border-blue-500/30">
            <Music className="w-12 h-12 mx-auto mb-4 text-blue-400" />
            <p className="text-lg text-blue-200">
              Click "Start Listening" to begin analyzing music from your system audio
            </p>
            <p className="text-sm text-blue-300 mt-2">
              Play any song in Spotify, YouTube, or any other app and AlmostJimiH will detect the key and chords!
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default AlmostJimiH;