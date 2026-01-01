import os
import shutil
from pathlib import Path
from typing import Optional
import hashlib
from datetime import datetime


def get_upload_path(filename: str, base_dir: Optional[str] = None) -> Path:
    """
    Generate a unique upload path for a file

    Args:
        filename: Original filename
        base_dir: Base directory for uploads

    Returns:
        Path object for the upload location
    """
    if base_dir is None:
        base_dir = os.getenv("UPLOAD_DIR", "./uploads")

    base_path = Path(base_dir)
    base_path.mkdir(parents=True, exist_ok=True)

    # Create subdirectory based on date
    today = datetime.now().strftime("%Y-%m-%d")
    upload_dir = base_path / today
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename
    timestamp = datetime.now().strftime("%H%M%S")
    name_parts = filename.rsplit(".", 1)
    if len(name_parts) == 2:
        name, ext = name_parts
        unique_filename = f"{name}_{timestamp}.{ext}"
    else:
        unique_filename = f"{filename}_{timestamp}"

    return upload_dir / unique_filename


def get_file_hash(file_path: str) -> str:
    """Calculate SHA256 hash of a file"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def is_audio_file(filename: str) -> bool:
    """Check if file is an audio file based on extension"""
    audio_extensions = {
        ".mp3", ".wav", ".m4a", ".flac", ".aac",
        ".ogg", ".wma", ".mp4", ".avi", ".mov"
    }
    return Path(filename).suffix.lower() in audio_extensions


def get_file_size(file_path: str) -> int:
    """Get file size in bytes"""
    return os.path.getsize(file_path)


def delete_file(file_path: str) -> bool:
    """Safely delete a file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception as e:
        print(f"Error deleting file {file_path}: {e}")
        return False
