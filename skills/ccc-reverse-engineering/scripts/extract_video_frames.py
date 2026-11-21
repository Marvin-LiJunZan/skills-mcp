"""Video Frame Extractor for Reverse Engineering UI.

This script extracts keyframes or periodic frames from a video recording
so that an AI Agent or engineer can inspect them and reconstruct the UI.

Usage:
    python extract_video_frames.py --video input.mp4 --interval 2.0 --output ./frames
"""

import argparse
import os
import subprocess
import sys


def extract_with_ffmpeg(video_path: str, output_dir: str, interval: float) -> bool:
    """Extract frames using ffmpeg CLI if available."""
    try:
        # Check if ffmpeg is in path
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    except Exception:
        return False

    os.makedirs(output_dir, exist_ok=True)
    pattern = os.path.join(output_dir, "frame_%04d.jpg")
    fps = 1.0 / interval
    cmd = [
        "ffmpeg",
        "-i", video_path,
        "-vf", f"fps={fps}",
        "-q:v", "2",
        pattern
    ]
    print(f"[*] Running ffmpeg frame extraction: {' '.join(cmd)}")
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode == 0:
        print(f"[+] Frames extracted successfully to: {output_dir}")
        return True
    return False


def extract_with_opencv(video_path: str, output_dir: str, interval: float) -> bool:
    """Extract frames using OpenCV python package."""
    try:
        import cv2
    except ImportError:
        return False

    os.makedirs(output_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[-] Error: Could not open video file {video_path}")
        return False

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frame_interval = int(fps * interval)
    if frame_interval <= 0:
        frame_interval = 1

    count = 0
    saved_index = 0
    print(f"[*] Processing video with OpenCV (FPS: {fps:.2f}, interval: {frame_interval} frames)...")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if count % frame_interval == 0:
            out_name = os.path.join(output_dir, f"frame_{saved_index:04d}.jpg")
            cv2.imwrite(out_name, frame)
            saved_index += 1
        count += 1

    cap.release()
    print(f"[+] Extracted {saved_index} frames to {output_dir}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Extract frames from video for UI reverse engineering.")
    parser.add_argument("--video", "-v", required=True, help="Path to input video file (e.g. demo.mp4)")
    parser.add_argument("--output", "-o", default="./extracted_frames", help="Output directory for saved frames")
    parser.add_argument("--interval", "-i", type=float, default=2.0, help="Interval in seconds between frames (default: 2.0)")

    args = parser.parse_args()

    if not os.path.exists(args.video):
        print(f"[-] Video file not found: {args.video}")
        sys.exit(1)

    print(f"[*] Extracting frames from '{args.video}' every {args.interval}s...")
    if extract_with_ffmpeg(args.video, args.output, args.interval):
        return
    if extract_with_opencv(args.video, args.output, args.interval):
        return

    print("[-] Neither 'ffmpeg' command nor 'cv2' (opencv-python) was found.")
    print("    Please install opencv-python ('pip install opencv-python') or install ffmpeg in PATH.")
    sys.exit(1)


if __name__ == "__main__":
    main()
