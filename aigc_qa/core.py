"""基础 IO：遍历素材、读图、解视频。"""
from pathlib import Path

import numpy as np
from PIL import Image

IMAGE_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.bmp'}
VIDEO_EXT = {'.mp4', '.mov', '.webm', '.mkv'}


def iter_images(root, recursive=True):
    root = Path(root)
    if root.is_file():
        if root.suffix.lower() in IMAGE_EXT:
            yield root
        return
    it = root.rglob(chr(42)) if recursive else root.glob(chr(42))
    for p in sorted(it):
        if p.is_file() and p.suffix.lower() in IMAGE_EXT:
            yield p


def iter_videos(root, recursive=True):
    root = Path(root)
    if root.is_file():
        if root.suffix.lower() in VIDEO_EXT:
            yield root
        return
    it = root.rglob(chr(42)) if recursive else root.glob(chr(42))
    for p in sorted(it):
        if p.is_file() and p.suffix.lower() in VIDEO_EXT:
            yield p


def load_rgb(path, max_side=1024):
    im = Image.open(path).convert('RGB')
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def load_gray(path, max_side=1024):
    return load_rgb(path, max_side).mean(axis=2)


def decode_video(path, width=192):
    import av
    frames = []
    with av.open(str(path)) as cap:
        stream = cap.streams.video[0]
        for frame in cap.decode(stream):
            h = max(1, int(width * frame.height / frame.width))
            small = frame.reformat(width=width, height=h)
            frames.append(small.to_ndarray())
    return frames
