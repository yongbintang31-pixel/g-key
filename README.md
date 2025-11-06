# YouTube Content Pipeline Tools

This repository contains Python automation scripts for YouTube content creation and management, including audio processing, transcription, and video generation tools.

## Generate SRT from Audio

A command-line utility to download audio from URLs and generate Chinese SRT subtitles using Whisper speech-to-text models.

### Features

- Downloads audio files from HTTP/HTTPS URLs
- Supports both local Whisper models (faster-whisper/openai-whisper) and OpenAI API
- Generates time-aligned SRT subtitles in Mandarin Chinese
- Works in Google Colab and local Python environments
- Auto-detects GPU/CPU for optimal performance
- Handles various audio formats through ffmpeg conversion

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Install ffmpeg (required for audio conversion):
- **Ubuntu/Debian**: `sudo apt-get install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Windows**: Download from https://ffmpeg.org/download.html
- **Google Colab**: ffmpeg is pre-installed

3. For GPU support, ensure you have CUDA-compatible PyTorch:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Usage

#### Basic Usage (Local Model)
```bash
python tools/generate_srt.py --url "https://example.com/audio.mp3" --out downloads/audio.mp3
```

#### Advanced Usage
```bash
# Use specific model and device
python tools/generate_srt.py \
  --url "https://ting.d.ireader.com/group1/M00/15/F9/wKgKFFkenZ6EcY4mAAAAAJna5Tw076542650.mp3?v=Q8xXQcrH" \
  --out downloads/ireader.mp3 \
  --model small \
  --device cpu

# Use OpenAI API (requires OPENAI_API_KEY environment variable)
python tools/generate_srt.py \
  --url "https://example.com/audio.mp3" \
  --api \
  --language zh
```

### Command Line Options

- `--url`: Audio URL to download (required)
- `--out`: Output MP3 path (default: `downloads/audio.mp3`)
- `--model`: Whisper model size or path (default: `small`)
  - Available models: `tiny`, `base`, `small`, `medium`, `large-v3`
- `--device`: Device to use - `cpu` or `cuda` (auto-detect if not specified)
- `--api`: Use OpenAI API instead of local model
- `--language`: Language code for transcription (default: `zh` for Chinese)

### Output

The script generates two files:
1. **Audio file**: Downloaded MP3 at the specified output path
2. **Subtitle file**: SRT file with Chinese subtitles and timecodes

Example output structure:
```
downloads/
├── ireader.mp3    # Downloaded audio
└── ireader.srt    # Generated Chinese subtitles
```

### SRT Format

The generated SRT files follow the standard format:
```
1
00:00:00,000 --> 00:00:05,000
这是第一个字幕

2
00:00:05,500 --> 00:00:10,200
这是第二个字幕
```

### Model Recommendations

- **tiny**: Fastest, lower accuracy (good for testing)
- **base**: Good balance of speed and accuracy
- **small**: Recommended for most use cases
- **medium**: Better accuracy, slower
- **large-v3**: Best accuracy, requires significant resources

### GPU Support

For faster transcription with local models:
1. Use Google Colab with GPU runtime enabled
2. Install CUDA-compatible PyTorch locally
3. The script will automatically detect and use GPU if available

### Troubleshooting

**Common Issues:**

1. **"ffmpeg not found"**: Install ffmpeg following the installation instructions above
2. **"CUDA out of memory"**: Use a smaller model or switch to CPU with `--device cpu`
3. **"No whisper library found"**: Install dependencies with `pip install -r requirements.txt`
4. **"OpenAI API key not found"**: Set the `OPENAI_API_KEY` environment variable

**Performance Tips:**
- Use `small` or `medium` models for best balance of speed and accuracy
- Enable GPU when available for significant speedup
- For long audio files, consider processing in segments

## Other Scripts

This repository also contains additional automation scripts for YouTube content creation, including:
- Main workflow scripts (`all.py`, `all_save_urls.py`, etc.)
- Video scheduling (`set_videos_schedule.py`)
- Various utility and test scripts

## Requirements

- Python 3.7+
- ffmpeg (for audio processing)
- Internet connection for downloading and API calls
- Optional: GPU with CUDA for faster local transcription