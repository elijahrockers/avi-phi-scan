"""AVI PHI scanning pipeline.

Pixel-only scan: extracts the middle frame and runs OCR to detect burned-in text.
Echocardiogram PHI overlays are static across the cine loop, so one frame suffices.
"""

import logging
import time

from .models import Severity, ScanReport
from .pixel_scanner import scan_image
from .video_reader import get_metadata, open_video, read_middle_frame

logger = logging.getLogger(__name__)


def scan_file(filepath: str, batch_size: int = 16) -> ScanReport:
    """Scan an AVI file for PHI in pixel data.

    Args:
        filepath: Path to .avi file.
        batch_size: EasyOCR recognition batch size (higher = faster on GPU).

    Returns:
        ScanReport with all findings and recommendations.
    """
    t_start = time.monotonic()
    logger.debug("scan_file: start %s", filepath)

    cap = open_video(filepath)
    try:
        meta = get_metadata(cap)
        n_frames = meta["n_frames"]
        fps = meta["fps"]
        width = meta["width"]
        height = meta["height"]
        duration_seconds = meta["duration_seconds"]

        pil_frame, analyzed_frame_index = read_middle_frame(cap, n_frames)
    finally:
        cap.release()

    pixel_findings = scan_image(pil_frame, frame_index=analyzed_frame_index, batch_size=batch_size)

    logger.debug("scan_file: done %s in %.2fs", filepath, time.monotonic() - t_start)

    total = len(pixel_findings)

    recommendations = []
    if pixel_findings:
        recommendations.append(
            "Redact burned-in PHI text from video before sharing"
        )
    else:
        recommendations.append("No PHI detected — file appears safe for sharing")

    risk_level = Severity.HIGH if total > 0 else Severity.LOW

    return ScanReport(
        filepath=filepath,
        image_width=width,
        image_height=height,
        n_frames=n_frames,
        fps=round(fps, 4),
        duration_seconds=round(duration_seconds, 4),
        analyzed_frame_index=analyzed_frame_index,
        pixel_findings=pixel_findings,
        total_phi_count=total,
        risk_level=risk_level,
        recommendations=recommendations,
    )
