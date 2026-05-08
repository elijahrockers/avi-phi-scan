"""Create synthetic AVI test fixtures with intentionally planted fake PHI.

All data is entirely synthetic — no real patient information is used.

Usage:
    python fixtures/create_test_fixtures.py
"""

import os

import cv2
import numpy as np

FIXTURES_DIR = os.path.dirname(os.path.abspath(__file__))

FOURCC = cv2.VideoWriter_fourcc(*"MJPG")
FPS = 10.0
N_FRAMES = 30


def create_clean_avi():
    """Create a clean AVI with no text — moving geometric shapes."""
    filepath = os.path.join(FIXTURES_DIR, "test_clean.avi")
    out = cv2.VideoWriter(filepath, FOURCC, FPS, (256, 256))
    for i in range(N_FRAMES):
        frame = np.full((256, 256, 3), (30, 30, 60), dtype=np.uint8)
        # Moving circle — no text
        cx = 80 + i * 3
        cy = 128
        cv2.circle(frame, (cx, cy), 40, (80, 80, 120), -1)
        cv2.rectangle(frame, (100, 100), (156, 156), (50, 50, 90), -1)
        out.write(frame)
    out.release()
    print(f"Created: {filepath}")


def create_phi_text_avi():
    """Create an AVI with fake PHI burned into every frame as a static overlay."""
    filepath = os.path.join(FIXTURES_DIR, "test_phi_text.avi")
    out = cv2.VideoWriter(filepath, FOURCC, FPS, (400, 300))

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.7
    thickness = 2
    white = (255, 255, 255)
    gray = (200, 200, 200)

    for i in range(N_FRAMES):
        frame = np.zeros((300, 400, 3), dtype=np.uint8)
        # Moving ultrasound-like content in the center (to simulate echo)
        r = 80 + (i % 10)
        cv2.circle(frame, (200, 160), r, (40, 40, 80), -1)

        # Static PHI overlay — identical on every frame
        cv2.putText(frame, "SMITH, JOHN A",    (10, 30),  font, font_scale, white,   thickness)
        cv2.putText(frame, "MRN: 9876543",      (10, 60),  font, font_scale, white,   thickness)
        cv2.putText(frame, "DOB: 1985-03-15",   (10, 90),  font, font_scale, gray,    thickness)
        cv2.putText(frame, "Houston Methodist", (10, 120), font, font_scale, gray,    thickness)

        out.write(frame)
    out.release()
    print(f"Created: {filepath}")


if __name__ == "__main__":
    create_clean_avi()
    create_phi_text_avi()
    print("All fixtures created.")
