
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
data = json.loads((root / 'reports' / 'images.json').read_text(encoding='utf-8'))
items = [i for i in data['items'] if i.get('banding') is not None]
items.sort(key=lambda i: i['banding'], reverse=True)

AXIS_MAX = 10.0          # 固定坐标轴，阈值才有意义
WARN, FAIL = 4.0, 8.0
W, H = 1040, 560
img = Image.new('RGB', (W, H), (18, 18, 22))
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 16)
    small = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 13)
except Exception:
    font = ImageFont.load_default()
    small = font

X0, X1 = 360, W - 70
def px(v):
    return X0 + int((X1 - X0) * min(v, AXIS_MAX) / AXIS_MAX)

d.text((24, 18), 'aigc-qa  banding score   (0-10 scale, higher = more banding)', fill=(230, 230, 235), font=font)

# 阈值线
for val, label, color in ((WARN, 'warn 4.0', (230, 190, 90)), (FAIL, 'fail 8.0', (220, 100, 100))):
    d.line([px(val), 48, px(val), H - 42], fill=color, width=1)
    d.text((px(val) + 4, 50), label, fill=color, font=small)

top = 72
row = 46
for it in items[:9]:
    name = it['file'][:36]
    d.text((24, top + 9), name, fill=(170, 175, 185), font=small)
    v = it['banding']
    color = (120, 200, 140) if v < WARN else ((230, 190, 90) if v < FAIL else (220, 100, 100))
    d.rectangle([X0, top + 8, px(v), top + 26], fill=color)
    d.text((px(v) + 8, top + 9), ('%.1f' % v), fill=(205, 210, 220), font=small)
    top += row

d.line([X0, H - 44, X1, H - 44], fill=(70, 70, 80), width=1)
for t in range(0, 11, 2):
    d.text((px(t) - 6, H - 38), str(t), fill=(120, 125, 135), font=small)

d.text((24, H - 22), 'n=%d  |  all samples below warn threshold  |  source: reports/images.json' % len(items), fill=(120, 125, 135), font=small)
out = root / 'docs' / 'banding.png'
img.save(out)
print('saved', out, out.stat().st_size)
