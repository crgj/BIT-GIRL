"""Rectify the two microscopy feeds from plate 41 for UVs of the two inspection displays."""
from pathlib import Path
import numpy as np,cv2
root=Path(__file__).resolve().parents[1]
ref=cv2.imdecode(np.fromfile(root/'checks/source-41.png',np.uint8),cv2.IMREAD_COLOR)
for name,corners in [
    ('monitorL',[[278,195],[450,229],[428,365],[251,349]]),
    ('monitorR',[[1363,250],[1462,225],[1482,315],[1383,332]]),
]:
    dst=np.float32([[0,0],[329,0],[329,267],[0,267]])
    H=cv2.getPerspectiveTransform(np.float32(corners),dst)
    sample=cv2.warpPerspective(ref,H,(330,268),flags=cv2.INTER_CUBIC)
    cv2.imencode('.png',sample)[1].tofile(root/'assets'/f'{name}.png')
