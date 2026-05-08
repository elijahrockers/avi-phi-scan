"""Tests for AVI PHI scanner.

Requires fixtures to be generated first:
    python fixtures/create_test_fixtures.py
"""

import os

import pytest

from avi_phi_scan.scanner import scan_file

FIXTURES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "fixtures")


def _fixture(name: str) -> str:
    path = os.path.join(FIXTURES_DIR, name)
    if not os.path.exists(path):
        pytest.skip(f"Fixture not found: {name} (run fixtures/create_test_fixtures.py)")
    return path


def test_clean_avi_no_findings():
    report = scan_file(_fixture("test_clean.avi"))
    assert report.total_phi_count == 0
    assert report.has_phi is False
    assert report.risk_level.value == "low"
    assert report.n_frames == 30
    assert report.analyzed_frame_index == 15


def test_phi_text_avi_has_findings():
    report = scan_file(_fixture("test_phi_text.avi"))
    assert report.total_phi_count > 0
    assert report.has_phi is True
    assert report.risk_level.value == "high"
    texts = [f.text for f in report.pixel_findings]
    assert any("SMITH" in t.upper() for t in texts)


def test_analyzed_frame_is_middle():
    report = scan_file(_fixture("test_phi_text.avi"))
    assert report.analyzed_frame_index == report.n_frames // 2


def test_video_metadata_fields():
    report = scan_file(_fixture("test_clean.avi"))
    assert report.fps > 0
    assert report.duration_seconds > 0
    assert report.image_width > 0
    assert report.image_height > 0


def test_batch_size_passthrough():
    """batch_size parameter threads through to scan_image without error."""
    report = scan_file(_fixture("test_phi_text.avi"), batch_size=4)
    assert report.total_phi_count > 0
    assert report.has_phi is True
