"""Utility functions for Qwen-Omni MCP Server."""

import base64
import os
import tempfile
from typing import Optional, Union
import sys
from pathlib import Path

try:
    import soundfile as sf
    import numpy as np
except ImportError:
    # 如果音频库没有安装，我们仍然可以提供其他工具函数
    sf = None
    np = None


def encode_file_to_base64(file_path: str) -> str:
    """Encode a file to base64 string."""
    with open(file_path, "rb") as file:
        return base64.b64encode(file.read()).decode("utf-8")


def decode_base64_to_file(base64_string: str, file_path: str) -> None:
    """Decode base64 string to file."""
    with open(file_path, "wb") as file:
        file.write(base64.b64decode(base64_string))


def save_audio_from_base64(audio_base64: str, output_path: Optional[str] = None) -> str:
    """
    Save audio from base64 string to WAV file.
    
    Args:
        audio_base64: Base64 encoded audio data
        output_path: Output file path. If None, creates a temporary file.
        
    Returns:
        Path to the saved audio file
    """
    if sf is None or np is None:
        raise ImportError("音频处理库未安装。请安装: pip install soundfile numpy")
        
    if output_path is None:
        output_path = tempfile.mktemp(suffix=".wav")
    
    # Decode base64 to bytes
    wav_bytes = base64.b64decode(audio_base64)
    
    # Convert to numpy array (assuming 16-bit PCM)
    audio_np = np.frombuffer(wav_bytes, dtype=np.int16)
    
    # Save as WAV file
    sf.write(output_path, audio_np, samplerate=24000)
    
    return output_path


def is_url(text: str) -> bool:
    """Check if text is a URL."""
    return text.startswith(("http://", "https://"))


def is_base64(text: str) -> bool:
    """Check if text is base64 encoded."""
    try:
        # Remove data URL prefix if present
        if text.startswith("data:"):
            text = text.split(",", 1)[1]
        
        # Try to decode
        base64.b64decode(text)
        return True
    except Exception:
        return False


def get_file_mime_type(file_path: str) -> str:
    """Get MIME type of a file based on extension."""
    ext = os.path.splitext(file_path)[1].lower()
    
    image_types = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
        ".gif": "image/gif", ".bmp": "image/bmp", ".webp": "image/webp"
    }
    
    audio_types = {
        ".wav": "audio/wav", ".mp3": "audio/mpeg", ".m4a": "audio/mp4",
        ".flac": "audio/flac", ".aac": "audio/aac"
    }
    
    video_types = {
        ".mp4": "video/mp4", ".avi": "video/avi", ".mov": "video/quicktime",
        ".webm": "video/webm", ".mkv": "video/x-matroska"
    }
    
    if ext in image_types:
        return image_types[ext]
    elif ext in audio_types:
        return audio_types[ext]
    elif ext in video_types:
        return video_types[ext]
    else:
        return "application/octet-stream"


def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format."""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def validate_audio_file(file_path: str) -> bool:
    """Validate if audio file meets Qwen-Omni requirements."""
    try:
        # Check file size (max 100MB for Qwen3-Omni-Flash)
        file_size = os.path.getsize(file_path)
        if file_size > 100 * 1024 * 1024:  # 100MB
            return False
        
        # Check audio duration (max 20 minutes for Qwen3-Omni-Flash)
        if sf is not None:
            data, samplerate = sf.read(file_path)
            duration = len(data) / samplerate
            if duration > 20 * 60:  # 20 minutes
                return False
        
        return True
    except Exception:
        return False


def validate_video_file(file_path: str) -> bool:
    """Validate if video file meets Qwen-Omni requirements."""
    try:
        # Check file size (max 256MB for Qwen3-Omni-Flash)
        file_size = os.path.getsize(file_path)
        if file_size > 256 * 1024 * 1024:  # 256MB
            return False
        
        # Note: For proper video validation, you might want to use ffmpeg-python
        # to check duration (max 150s for Qwen3-Omni-Flash)
        
        return True
    except Exception:
        return False


def validate_image_file(file_path: str) -> bool:
    """Validate if image file meets Qwen-Omni requirements."""
    try:
        # Check file size (max 10MB)
        file_size = os.path.getsize(file_path)
        if file_size > 10 * 1024 * 1024:  # 10MB
            return False
        
        return True
    except Exception:
        return False