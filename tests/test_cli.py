"""Tests for CLI file collection utilities (no OCR needed)."""

import json
import os

import pytest

from avi_phi_scan.cli import _collect_files, _is_video_ext, _load_done_paths, _walk_videos


@pytest.fixture
def video_tree(tmp_path):
    """Create a directory tree with video and non-video files."""
    # root/a.avi, root/b.avi, root/c.txt
    (tmp_path / "a.avi").write_bytes(b"fake avi")
    (tmp_path / "b.avi").write_bytes(b"fake avi")
    (tmp_path / "c.txt").write_text("not a video")
    # root/sub/d.AVI (uppercase extension)
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "d.AVI").write_bytes(b"fake avi")
    (sub / "e.mp4").write_bytes(b"fake mp4")
    return tmp_path


class TestIsVideoExt:
    def test_avi_lowercase(self):
        assert _is_video_ext("echo.avi") is True

    def test_avi_uppercase(self):
        assert _is_video_ext("ECHO.AVI") is True

    def test_non_video(self):
        assert _is_video_ext("file.txt") is False
        assert _is_video_ext("video.mp4") is False
        assert _is_video_ext("image.dcm") is False

    def test_no_extension(self):
        assert _is_video_ext("noext") is False


class TestWalkVideos:
    def test_finds_videos_recursively(self, video_tree):
        results = sorted(_walk_videos(str(video_tree)))
        names = [os.path.basename(p) for p in results]
        assert "a.avi" in names
        assert "b.avi" in names
        assert "d.AVI" in names
        assert "c.txt" not in names
        assert "e.mp4" not in names

    def test_returns_full_paths(self, video_tree):
        results = list(_walk_videos(str(video_tree)))
        for p in results:
            assert os.path.isabs(p)
            assert os.path.exists(p)

    def test_skips_symlinks_by_default(self, video_tree):
        link = video_tree / "link.avi"
        link.symlink_to(video_tree / "a.avi")
        results = list(_walk_videos(str(video_tree), follow_symlinks=False))
        names = [os.path.basename(p) for p in results]
        assert "link.avi" not in names

    def test_follows_symlinks_when_requested(self, video_tree):
        link = video_tree / "link.avi"
        link.symlink_to(video_tree / "a.avi")
        results = list(_walk_videos(str(video_tree), follow_symlinks=True))
        names = [os.path.basename(p) for p in results]
        assert "link.avi" in names

    def test_permission_denied(self, video_tree):
        restricted = video_tree / "noaccess"
        restricted.mkdir()
        (restricted / "secret.avi").write_bytes(b"data")
        restricted.chmod(0o000)
        try:
            results = list(_walk_videos(str(video_tree)))
            names = [os.path.basename(p) for p in results]
            assert "secret.avi" not in names
            assert "a.avi" in names
        finally:
            restricted.chmod(0o755)

    def test_empty_directory(self, tmp_path):
        assert list(_walk_videos(str(tmp_path))) == []


class TestCollectFiles:
    def test_sorted_by_default(self, video_tree):
        files = _collect_files(str(video_tree))
        assert files == sorted(files)
        assert len(files) == 3  # a.avi, b.avi, sub/d.AVI

    def test_limit(self, video_tree):
        files = _collect_files(str(video_tree), limit=2)
        assert len(files) == 2

    def test_done_paths_filtering(self, video_tree):
        all_files = _collect_files(str(video_tree))
        done = {all_files[0]}
        remaining = _collect_files(str(video_tree), done_paths=done)
        assert len(remaining) == len(all_files) - 1
        assert all_files[0] not in remaining

    def test_done_paths_with_limit(self, video_tree):
        all_files = _collect_files(str(video_tree))
        done = {all_files[0]}
        remaining = _collect_files(str(video_tree), done_paths=done, limit=1)
        assert len(remaining) == 1
        assert remaining[0] != all_files[0]

    def test_empty_done_paths_returns_all(self, video_tree):
        files_no_done = _collect_files(str(video_tree))
        files_empty_done = _collect_files(str(video_tree), done_paths=set())
        assert sorted(files_no_done) == sorted(files_empty_done)


class TestLoadDonePaths:
    def test_nonexistent_file(self, tmp_path):
        result = _load_done_paths(str(tmp_path / "nope.jsonl"))
        assert result == set()

    def test_reads_filepaths(self, tmp_path):
        jsonl = tmp_path / "done.jsonl"
        records = [
            {"filepath": "/data/echo1.avi", "risk_level": "low"},
            {"filepath": "/data/echo2.avi", "risk_level": "high"},
        ]
        jsonl.write_text("\n".join(json.dumps(r) for r in records) + "\n")
        result = _load_done_paths(str(jsonl))
        assert result == {"/data/echo1.avi", "/data/echo2.avi"}

    def test_skips_corrupted_lines(self, tmp_path):
        jsonl = tmp_path / "done.jsonl"
        jsonl.write_text(
            '{"filepath": "/data/ok.avi"}\n'
            'not valid json\n'
            '{"filepath": "/data/ok2.avi"}\n'
        )
        result = _load_done_paths(str(jsonl))
        assert result == {"/data/ok.avi", "/data/ok2.avi"}

    def test_no_realpath_called(self, tmp_path):
        """Verify paths are stored verbatim without realpath resolution."""
        jsonl = tmp_path / "done.jsonl"
        jsonl.write_text('{"filepath": "/some/path/./file.avi"}\n')
        result = _load_done_paths(str(jsonl))
        assert "/some/path/./file.avi" in result
