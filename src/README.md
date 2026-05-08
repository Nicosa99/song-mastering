# SoulTune Mastering Pipeline

A professional audio mastering tool built in Python, integrating FFmpeg and Demucs for high-quality, genre-specific mastering.

## Features
- **Stem-based Mastering:** Uses Demucs to separate tracks into vocals, drums, bass, and other stems for targeted processing.
- **Genre-Specific EQ & Processing:** Tailored settings for House, Techno, Goa, Soul, Rap/RnB, and Reggae.
- **Low-End Management:** Automatic mono-summing for low frequencies in club genres.
- **Loudness Normalization:** Professional 2-pass EBU R128 normalization (target -14 LUFS, -1.0 dB TP).
- **Batch Processing:** Easily master entire directories of audio files.
- **Idempotency:** Skips already mastered tracks to avoid redundant processing.
- **Robust Fallback:** Automatically switches to stereo-only mastering if stem separation fails.

## Installation

1. Ensure you have FFmpeg installed on your system.
2. Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Single File
```bash
python src/mastering_pipeline/cli.py --input song_house.wav --output mastered_song.wav
```

### Batch Processing
```bash
python src/mastering_pipeline/cli.py --input ./input_folder --output ./output_folder
```

### Options
- `--genre`: Override automatic genre detection.
- `--no-stems`: Disable stem separation (faster, stereo-only).
- `--config`: Use a custom `genres.yaml` configuration.
- `--debug`: Enable detailed logging and FFmpeg output.

## Configuration
Genre parameters are defined in `src/mastering_pipeline/config/genres.yaml`. You can modify EQ gains, frequencies, and loudness targets here.
