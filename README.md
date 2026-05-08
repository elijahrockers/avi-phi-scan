# avi-phi-scan

EasyOCR-based PHI scanner for AVI echocardiogram video files. Pixel-only scanning (no header/tag layer). Sibling project to [png-phi-scan](https://github.com/elijahrockers/png-phi-scan), [dicom-phi-scan](https://github.com/elijahrockers/dicom-phi-scan), and [nifti-phi-scan](https://github.com/elijahrockers/nifti-phi-scan).

## Quick Start

```bash
pip install -e .
python fixtures/create_test_fixtures.py   # Generate synthetic test videos
avi-phi-scan fixtures/test_phi_text.avi              # CLI scan
avi-phi-scan --dir path/to/videos -o results.jsonl   # Batch scan
pytest                                               # Unit tests
```

## How It Works

Echocardiogram cine loops typically contain a static burned-in PHI overlay (patient name, MRN, study date) that is identical on every frame. The scanner extracts the middle frame (`n_frames // 2`), runs [EasyOCR](https://github.com/JaidedAI/EasyOCR) on it, and flags all detected text as potential PHI. This is ~30–300× cheaper than scanning every frame.

- **AVI** — middle-frame scan (`n_frames // 2`)

Risk is **HIGH** if any text is found, otherwise **LOW**.

## CLI Usage

```
avi-phi-scan VIDEO                             # Scan a single file
avi-phi-scan --dir ./videos -o results.jsonl   # Recursive batch scan
avi-phi-scan --manifest files.txt -o out.jsonl # Scan from file list
avi-phi-scan --dir ./videos -o out.jsonl --resume  # Resume interrupted scan
```

### Options

| Flag | Description |
|------|-------------|
| `--dir DIR` | Recursively scan directory for `.avi` files |
| `--manifest FILE` | File containing one video path per line |
| `-o FILE` | Output file (JSON for single, JSONL for batch) |
| `--cpu` | Force CPU even if GPU is available |
| `--timeout SEC` | Per-file timeout in seconds |
| `--resume` | Skip files already in output JSONL |
| `--limit N` | Max files to scan |
| `--chunk-size N` | Files per chunk (for SLURM array jobs) |
| `--chunk-index N` | Zero-based chunk index |
| `-L` | Follow symbolic links |
| `-v` | Verbose logging |

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | All files clean |
| 1 | PHI detected |
| 2 | Errors occurred |

### Querying JSONL Output

```bash
jq 'select(.risk_level == "high") | .filepath' results.jsonl
```

## Architecture

| Module | Purpose |
|--------|---------|
| `avi_phi_scan/models.py` | Pydantic models: Severity, BoundingBox, PixelPHIFinding, ScanReport, FileError |
| `avi_phi_scan/ocr_reader.py` | Lazy singleton EasyOCR reader with GPU auto-detection |
| `avi_phi_scan/pixel_scanner.py` | `scan_image()` — runs OCR on a PIL Image, returns findings |
| `avi_phi_scan/video_reader.py` | `read_middle_frame()` — extracts middle frame via cv2.VideoCapture |
| `avi_phi_scan/scanner.py` | `scan_file()` — orchestration, middle-frame extraction |
| `avi_phi_scan/cli.py` | argparse CLI with batch, JSONL streaming, resume |

## Development

```bash
pip install -e ".[dev]"
pytest           # Run tests
ruff check .     # Lint
```

All test and fixture data is synthetic — no real patient data is used.
