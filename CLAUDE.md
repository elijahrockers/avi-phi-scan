# CLAUDE.md — avi-phi-scan

## Overview

EasyOCR-based PHI scanner for AVI video files (echocardiograms). Pixel-only scanning (no header/tag layer). Sibling project to `dicom-phi-scan`, `nifti-phi-scan`, and `png-phi-scan`.

## Quick Start

```bash
pip install -e .
python fixtures/create_test_fixtures.py   # Generate synthetic test videos
avi-phi-scan fixtures/test_phi_text.avi              # CLI scan
avi-phi-scan --dir path/to/videos -o results.jsonl   # Batch scan
pytest                                               # Unit tests
ruff check .                                         # Lint
```

## Architecture

- `avi_phi_scan/models.py` — Pydantic models: Severity, BoundingBox, PixelPHIFinding, ScanReport, FileError
- `avi_phi_scan/ocr_reader.py` — Lazy singleton EasyOCR reader with GPU auto-detection
- `avi_phi_scan/pixel_scanner.py` — `scan_image()` runs OCR on a PIL Image and returns findings
- `avi_phi_scan/video_reader.py` — `open_video()`, `get_metadata()`, `read_middle_frame()` via cv2.VideoCapture
- `avi_phi_scan/scanner.py` — `scan_file()` orchestration: opens AVI, reads middle frame, runs OCR
- `avi_phi_scan/cli.py` — argparse CLI with single-file, batch (--dir/--manifest), JSONL streaming, --resume

## Detection Strategy

Middle-frame OCR — echocardiogram cine loops have static burned-in PHI overlays (patient name, MRN, study date), so a single OCR pass on frame `n_frames // 2` is sufficient and ~30–300× cheaper than per-frame scanning.

## Supported Formats

- `.avi` — video, OCRs a single middle frame (`n_frames // 2`)

## Key Differences from png-phi-scan

- No header scanning layer (DICOM→AVI conversion strips identifying metadata)
- Uses `cv2.VideoCapture` instead of PIL `ImageSequence` for frame extraction
- Scans a single middle frame rather than iterating all frames
- `ScanReport` has additional fields: `fps`, `duration_seconds`, `analyzed_frame_index`
- Risk is HIGH if any findings, else LOW (no MEDIUM — no header layer)

## CLI Exit Codes

- 0: all files clean
- 1: PHI detected
- 2: errors occurred

## Conventions

- Python 3.10+, ruff (line-length=100), pytest
- All test/fixture data is synthetic — never use real patient data
