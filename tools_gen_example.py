
import numpy as np
from pathlib import Path
from PIL import Image

W, H, n = 1024, 512, 52
x = np.round(np.linspace(0.05, 0.95, W) * (n - 1)) / (n - 1)
g = np.tile(x.astype(np.float32), (H, 1))
rgb = np.stack([g, g, g], axis=2)
Path('examples').mkdir(exist_ok=True)
Image.fromarray((rgb * 255).astype(np.uint8)).save('examples/banded-sample.png')
print('ok')
