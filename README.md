# Audio Mixer

A simple GUI application for mixing text-to-speech audio with background music.

## Quick Start

### Option 1: Using Conda (Recommended)
```bash
conda env create -f environment.yml
conda activate audio-mixer
python src/audio_mixer.py
```

### Option 2: Using pip
```bash
pip install -r requirements.txt
python src/audio_mixer.py
```

## How to Use

1. **Load Files**: Browse and select your TTS audio and background music files (MP3/WAV)
2. **Adjust Volume**: Use the slider to control background music volume (0-100%)
3. **Mix**: Click "🎵 Mix Audio" to combine the files
4. **Export**: Save the mixed audio as WAV or MP3

## Features

- Mix TTS audio with background music
- Volume control for background music
- Preview individual tracks and mixed audio
- Export to WAV or MP3 formats
- Automatic music looping to match TTS length

## Requirements

- Python 3.7+
- FFmpeg (for MP3 support)
- pygame, pydub, numpy

## Troubleshooting

- **MP3 files not working**: Install FFmpeg
- **No audio output**: Check system audio settings
- **Export failed**: Check file permissions and disk space
