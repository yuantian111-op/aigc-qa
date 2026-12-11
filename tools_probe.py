
import numpy as np
from aigc_qa import checks

W, H = 1024, 512
for n in (40, 44, 48, 52, 56, 60, 64, 72, 80):
    x = np.round(np.linspace(0.05, 0.95, W) * (n - 1)) / (n - 1)
    img = np.tile(x.astype(np.float32), (H, 1))
    print(n, round(checks.banding_score(img) or 0, 2))
