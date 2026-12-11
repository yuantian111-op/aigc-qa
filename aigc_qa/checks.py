"""四个可量化的验收指标：色带、空画面、身份漂移、接缝。"""
import numpy as np


def banding_score(gray, floor=0.02, k=31):
    """平坦区的竖向梯度残差。分数越高，色带 / 拉丝越明显。"""
    dx = np.abs(np.diff(gray, axis=1))
    flat = dx < floor
    col = np.where(flat, dx, 0.0).sum(axis=0) / np.maximum(flat.sum(axis=0), 1.0)
    if col.size < 64:
        return None
    trend = np.convolve(col, np.ones(k) / k, mode='same')
    return float(np.std(col - trend) * 1000.0)


def flatness(gray):
    """灰度标准差。接近 0 = 空白帧 / 只剩底色。"""
    return float(np.std(gray))


def edge_density(gray):
    """平均边缘强度。低到某个值说明这一帧没有内容。"""
    gx = np.abs(np.diff(gray, axis=1)).mean()
    gy = np.abs(np.diff(gray, axis=0)).mean()
    return float((gx + gy) / 2.0)


def center_crop(a, ratio=0.6):
    h, w = a.shape[:2]
    ch, cw = max(1, int(h * ratio)), max(1, int(w * ratio))
    y0, x0 = (h - ch) // 2, (w - cw) // 2
    return a[y0:y0 + ch, x0:x0 + cw]


def block_signature(rgb, n=12):
    """中心裁切 + 分块均值，得到一个与分辨率无关的指纹。"""
    a = center_crop(rgb)
    h, w = a.shape[:2]
    hs, ws = (h // n) * n, (w // n) * n
    if hs == 0 or ws == 0:
        return a.mean(axis=(0, 1))
    a = a[:hs, :ws]
    blocks = a.reshape(hs // n, n, ws // n, n, 3).mean(axis=(1, 3))
    return blocks.reshape(-1, 3)


def signature_distance(a, b):
    sa, sb = block_signature(a), block_signature(b)
    if sa.shape != sb.shape:
        return None
    return float(np.abs(sa - sb).mean())


def frame_diffs(frames):
    """逐帧平均灰度差。用来找跳变、停滞、冻结。"""
    grays = []
    for f in frames:
        g = f.mean(axis=2) if f.ndim == 3 else f
        grays.append(g.astype(np.float32) / 255.0)
    out = []
    for i in range(1, len(grays)):
        out.append(float(np.abs(grays[i] - grays[i - 1]).mean()))
    return out


def seam_peaks(diffs, ratio=2.5, floor=0.02):
    """相邻帧差异的局部尖峰 = 接缝 / 跳变。返回帧号（1 起）与幅度。"""
    if not diffs:
        return [], 0.0
    med = float(np.median(diffs)) or 1e-9
    peaks = [(i + 1, v) for i, v in enumerate(diffs) if v > med * ratio and v > floor]
    return peaks, med


def freeze_runs(diffs, ratio=0.15, min_len=8):
    """连续静止：差异低于中位数的 15% 且持续多帧。"""
    if not diffs:
        return []
    med = float(np.median(diffs)) or 1e-9
    runs, start = [], None
    for i, v in enumerate(diffs):
        if v < med * ratio:
            if start is None:
                start = i + 1
        else:
            if start is not None and i + 1 - start >= min_len:
                runs.append((start, i + 1))
            start = None
    if start is not None and len(diffs) + 1 - start >= min_len:
        runs.append((start, len(diffs) + 1))
    return runs
