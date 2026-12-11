"""命令行入口。"""
import argparse
import sys
from pathlib import Path

import numpy as np

from . import checks, core, report


def scan_images(root):
    items = []
    for p in core.iter_images(root):
        try:
            gray = core.load_gray(p)
        except Exception as exc:
            items.append({'file': p.name, 'path': str(p), 'error': str(exc)[:80],
                          'banding': None, 'flat': 0.0, 'edge': 0.0, 'level': 'warn'})
            continue
        b = checks.banding_score(gray)
        f = checks.flatness(gray)
        e = checks.edge_density(gray)
        level = report.worst(report.level_for_banding(b), report.level_for_flatness(f), report.level_for_edge(e))
        items.append({'file': p.name, 'path': str(p), 'banding': b, 'flat': f, 'edge': e, 'level': level})
    return items


def scan_video(path, sample=12):
    frames = core.decode_video(path)
    diffs = checks.frame_diffs(frames)
    seams, med = checks.seam_peaks(diffs)
    freezes = checks.freeze_runs(diffs)
    step = max(1, len(frames) // max(1, sample))
    worst_name, worst_val = None, 0.0
    for i in range(0, len(frames), step):
        arr = frames[i]
        g = arr.mean(axis=2) if arr.ndim == 3 else arr
        g = g.astype(np.float32) / 255.0
        b = checks.banding_score(g)
        if b is not None and b > worst_val:
            worst_val, worst_name = b, 'frame %d' % i
    return {
        'file': path.name,
        'path': str(path),
        'frames': len(frames),
        'mean_diff': float(np.mean(diffs)) if diffs else 0.0,
        'median_diff': med,
        'seams': seams,
        'freezes': freezes,
        'banding_max': worst_val,
        'banding_worst': worst_name,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(prog='aigc-qa', description='本地 AIGC 产线的验收层：色带 / 空画面 / 接缝 / 冻结')
    sub = ap.add_subparsers(dest='cmd', required=True)
    pi = sub.add_parser('images', help='检查一个目录下的图片')
    pi.add_argument('path')
    pv = sub.add_parser('video', help='检查一个视频文件')
    pv.add_argument('path')
    pb = sub.add_parser('batch', help='目录下图片 + 视频一起检')
    pb.add_argument('path')
    for p in (pi, pv, pb):
        p.add_argument('--json', dest='json_out')
        p.add_argument('--md', dest='md_out')
        p.add_argument('--top', type=int, default=15)
    args = ap.parse_args(argv)

    if args.cmd in ('images', 'batch'):
        items = scan_images(args.path)
        report.print_images(items, top=args.top)
        s = report.summarize(items)
        if args.json_out:
            report.write_json(args.json_out, {'kind': 'images', 'summary': s, 'items': items})
        if args.md_out:
            rows = []
            for i in items:
                b = 'n/a' if i['banding'] is None else ('%.1f' % i['banding'])
                rows.append((i['file'], b, '%.3f' % i['flat'], '%.4f' % i['edge'], i['level']))
            report.write_md(args.md_out, '图片验收报告', rows, ['file', 'banding', 'flat', 'edge', 'verdict'])
        return 1 if s['fail'] else 0

    if args.cmd == 'video':
        res = scan_video(Path(args.path))
        report.print_video(res)
        if args.json_out:
            report.write_json(args.json_out, {'kind': 'video', 'result': res})
        bad = bool(res['freezes']) or bool(res['seams'])
        return 1 if bad else 0

    if args.cmd == 'batch':
        print()
        for v in core.iter_videos(args.path):
            res = scan_video(v)
            report.print_video(res)
        return 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
