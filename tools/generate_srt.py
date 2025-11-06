#!/usr/bin/env python3
"""
Download audio from URL and generate Chinese SRT subtitles using Whisper.

This script downloads an audio file from a provided URL, saves it as MP3,
and generates time-aligned SRT subtitles in Chinese using speech-to-text.
"""

import argparse
import os
import sys
import subprocess
import requests
from urllib.parse import urlparse
from pathlib import Path


def check_dependencies():
    """Check if required dependencies are available."""
    try:
        import faster_whisper
        return True, "faster_whisper"
    except ImportError:
        pass
    
    try:
        import whisper
        return True, "whisper"
    except ImportError:
        pass
    
    return False, None


def detect_device():
    """Auto-detect the best available device (cuda/cpu)."""
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
    except ImportError:
        pass
    return "cpu"


def download_audio(url, output_path):
    """Download audio from URL and save as MP3."""
    print(f"Downloading audio from: {url}")
    
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        content_type = response.headers.get('content-type', '').lower()
        print(f"Content-Type: {content_type}")
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Download and save file
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        print(f"Audio saved to: {output_path}")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"Error downloading audio: {e}")
        return False


def convert_to_wav(mp3_path, wav_path):
    """Convert MP3 to WAV for transcription using ffmpeg."""
    print(f"Converting {mp3_path} to WAV format...")
    
    try:
        cmd = [
            'ffmpeg', '-i', mp3_path,
            '-ar', '16000',  # 16kHz sample rate
            '-ac', '1',      # mono
            '-y',           # overwrite output
            wav_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"FFmpeg conversion error: {result.stderr}")
            return False
        
        print(f"Converted to: {wav_path}")
        return True
        
    except FileNotFoundError:
        print("Error: ffmpeg not found. Please install ffmpeg.")
        return False
    except Exception as e:
        print(f"Error converting audio: {e}")
        return False


def transcribe_with_faster_whisper(audio_path, model_size="small", device="cpu", language="zh"):
    """Transcribe audio using faster-whisper."""
    try:
        from faster_whisper import WhisperModel
        
        print(f"Loading faster-whisper model: {model_size}")
        model = WhisperModel(model_size, device=device, compute_type="auto")
        
        print(f"Transcribing {audio_path}...")
        segments, info = model.transcribe(
            audio_path,
            language=language,
            beam_size=5,
            vad_filter=True,
            word_timestamps=True
        )
        
        print(f"Detected language: {info.language} (probability: {info.language_probability:.2f})")
        
        return list(segments)
        
    except Exception as e:
        print(f"Error with faster-whisper: {e}")
        return None


def transcribe_with_whisper(audio_path, model_size="small", device="cpu", language="zh"):
    """Transcribe audio using openai-whisper."""
    try:
        import whisper
        
        print(f"Loading whisper model: {model_size}")
        model = whisper.load_model(model_size, device=device)
        
        print(f"Transcribing {audio_path}...")
        result = model.transcribe(
            audio_path,
            language=language,
            word_timestamps=True
        )
        
        # Convert to segment format
        segments = []
        for segment in result['segments']:
            segments.append({
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'].strip()
            })
        
        return segments
        
    except Exception as e:
        print(f"Error with whisper: {e}")
        return None


def transcribe_with_openai_api(audio_path, api_key=None, language="zh"):
    """Transcribe audio using OpenAI API."""
    try:
        import openai
        
        if not api_key:
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                print("Error: OpenAI API key not found. Set OPENAI_API_KEY environment variable.")
                return None
        
        client = openai.OpenAI(api_key=api_key)
        
        print(f"Transcribing {audio_path} using OpenAI API...")
        
        with open(audio_path, 'rb') as f:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                language=language,
                response_format="verbose_json"
            )
        
        # Convert to segment format
        segments = []
        for segment in transcript.segments:
            segments.append({
                'start': segment.start,
                'end': segment.end,
                'text': segment.text.strip()
            })
        
        return segments
        
    except Exception as e:
        print(f"Error with OpenAI API: {e}")
        return None


def format_srt_time(seconds):
    """Convert seconds to SRT time format (HH:MM:SS,mmm)."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds % 1) * 1000)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def write_srt(segments, output_path):
    """Write segments to SRT file."""
    print(f"Writing SRT to: {output_path}")
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, 1):
                start_time = format_srt_time(segment['start'])
                end_time = format_srt_time(segment['end'])
                text = segment['text']
                
                f.write(f"{i}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{text}\n\n")
        
        print(f"SRT file created successfully with {len(segments)} segments")
        return True
        
    except Exception as e:
        print(f"Error writing SRT file: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Download audio and generate Chinese SRT subtitles",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with faster-whisper
  python tools/generate_srt.py --url "https://example.com/audio.mp3" --out downloads/audio.mp3

  # Use specific model and device
  python tools/generate_srt.py --url "https://example.com/audio.mp3" --model small --device cpu

  # Use OpenAI API
  python tools/generate_srt.py --url "https://example.com/audio.mp3" --api
        """
    )
    
    parser.add_argument('--url', required=True, help='Audio URL to download')
    parser.add_argument('--out', default='downloads/audio.mp3', help='Output MP3 path (default: downloads/audio.mp3)')
    parser.add_argument('--model', default='small', help='Whisper model size or path (default: small)')
    parser.add_argument('--device', choices=['cpu', 'cuda'], help='Device to use (auto-detect if not specified)')
    parser.add_argument('--api', action='store_true', help='Use OpenAI API instead of local model')
    parser.add_argument('--language', default='zh', help='Language code (default: zh)')
    
    args = parser.parse_args()
    
    # Auto-detect device if not specified
    if not args.device:
        args.device = detect_device()
    print(f"Using device: {args.device}")
    
    # Check dependencies
    deps_available, dep_type = check_dependencies()
    if not deps_available and not args.api:
        print("Error: No whisper library found. Install faster-whisper or openai-whisper:")
        print("pip install faster-whisper")
        print("or")
        print("pip install openai-whisper")
        sys.exit(1)
    
    # Ensure output path has .mp3 extension
    if not args.out.lower().endswith('.mp3'):
        args.out += '.mp3'
    
    # Download audio
    if not download_audio(args.url, args.out):
        sys.exit(1)
    
    # Convert to WAV for transcription
    wav_path = args.out.replace('.mp3', '.wav')
    if not convert_to_wav(args.out, wav_path):
        sys.exit(1)
    
    # Transcribe audio
    if args.api:
        segments = transcribe_with_openai_api(wav_path, language=args.language)
    elif dep_type == "faster_whisper":
        segments = transcribe_with_faster_whisper(wav_path, args.model, args.device, args.language)
    else:
        segments = transcribe_with_whisper(wav_path, args.model, args.device, args.language)
    
    if not segments:
        print("Transcription failed")
        sys.exit(1)
    
    # Generate SRT output path
    srt_path = args.out.replace('.mp3', '.srt')
    
    # Write SRT file
    if not write_srt(segments, srt_path):
        sys.exit(1)
    
    # Clean up temporary WAV file
    try:
        os.remove(wav_path)
    except:
        pass
    
    print(f"\nSuccess! Generated files:")
    print(f"  Audio: {args.out}")
    print(f"  Subtitles: {srt_path}")


if __name__ == "__main__":
    main()