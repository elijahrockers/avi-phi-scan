"""cv2.VideoCapture wrapper for AVI frame extraction."""

import cv2
from PIL import Image


def open_video(filepath: str) -> cv2.VideoCapture:
    """Open an AVI file, raising ValueError if it cannot be read."""
    cap = cv2.VideoCapture(filepath)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {filepath}")
    return cap


def get_metadata(cap: cv2.VideoCapture) -> dict:
    """Return basic video metadata from an open VideoCapture."""
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = n_frames / fps if fps > 0 else 0.0
    return {
        "n_frames": n_frames,
        "fps": fps,
        "width": width,
        "height": height,
        "duration_seconds": duration,
    }


def read_middle_frame(cap: cv2.VideoCapture, n_frames: int) -> tuple[Image.Image, int]:
    """Seek to the middle frame and return it as a PIL RGB Image.

    Returns:
        (pil_image, frame_index) where frame_index = n_frames // 2.

    Raises:
        ValueError if the frame cannot be read.
    """
    middle_idx = n_frames // 2
    cap.set(cv2.CAP_PROP_POS_FRAMES, middle_idx)
    ret, frame = cap.read()
    if not ret or frame is None:
        raise ValueError(f"Failed to read frame {middle_idx} (n_frames={n_frames})")
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb), middle_idx
