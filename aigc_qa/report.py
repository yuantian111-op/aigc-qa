"""报告：控制台表 + JSON + Markdown。"""
import json
from pathlib import Path

LEVEL_ZH = {'pass': 'pass', 'warn': 'warn', 'fail': 'FAIL'}
LEVEL_RANK = {'pass': 0, 'warn': 1, 'fail': 2}


def level_for_banding(v, warn=4.0, fail=8.0):
    if v is None:
        return 'pass'
    return 'fail' if v >= fail else ('warn' if v >= warn else 'pass')


def level_for_flatness(v, warn=0.04, fail=0.015):
    return 'fail' if v < fail else ('warn' if v < warn else 'pass')


def level_for_edge(v, warn=0.006, fail=0.003):
    return 'fail' if v < fail else ('warn' if v < warn else 'pass')


def worst(*levels):
    return max(levels, key=lambda x: LEVEL_RANK[x])


def summarize(items):
    fails = [i for i in items if i.get('level') == 'fail']
    warns = [i for i in items if i.get('level') == 'warn']
    return {'total': len(items), 'fail': len(fails), 'warn': len(warns)}


def print_images(items, top=15):
    print()
    print('  %-46s %8s %7s %7s  %s' % ('file', 'banding', 'flat', 'edge', 'verdict'))
    print('  ' + '-' * 82)
    shown = sorted(items, key=lambda x: (x.get('banding') or 0), reverse=True)[:top]
    for it in shown:
        b = it.get('banding')
        b_s = '-' if b is None else ('%.1f' % b)
        name = it['file'][:46]
        print('  %-46s %8s %7.3f %7.4f  %s' % (name, b_s, it['flat'], it['edge'], LEVEL_ZH[it['level']]))
    s = summarize(items)
    print()
    print('  合计 %d 张：pass %d / warn %d / fail %d' % (s['total'], s['total'] - s['fail'] - s['warn'], s['warn'], s['fail']))


def print_video(res):
    print()
    print('  视频 %s' % res['file'])
    print('  帧数 %d   平均帧差 %.4f   中位帧差 %.4f' % (res['frames'], res['mean_diff'], res['median_diff']))
    if res['seams']:
        head = ', '.join('#%d(%.3f)' % (f, v) for f, v in res['seams'][:8])
        print('  接缝 / 跳变 %d 处：%s' % (len(res['seams']), head))
    else:
        print('  接缝 / 跳变：无')
    if res['freezes']:
        head = ', '.join('%d-%d' % (a, b) for a, b in res['freezes'][:6])
        print('  冻结段 %d 处：%s' % (len(res['freezes']), head))
    else:
        print('  冻结段：无')
    print('  抽样帧 banding 最大 %.1f（%s）' % (res['banding_max'], res['banding_worst']))
    print()


def write_json(path, payload):
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')


def write_md(path, title, rows, header):
    lines = ['# ' + title, '', '| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    for r in rows:
        lines.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    lines.append('')
    Path(path).write_text(chr(10).join(lines), encoding='utf-8')
