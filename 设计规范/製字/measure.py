"""讀取封面並量測標題。採用左閉右開的全圖像素座標，影像保持不變。"""
from pathlib import Path
import hashlib
import json

import cv2
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
POSTER = BASE / '參考封面.webp'
ROI = (315, 198, 765, 419)
THRESHOLD = 150


def runs(column):
    changes = np.flatnonzero(np.diff(np.r_[0, column, 0]))
    return changes.reshape(-1, 2)


def measure(gray, threshold):
    x0, y0, x1, y1 = ROI
    mask = (gray[y0:y1, x0:x1] >= threshold).astype(np.uint8)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    # 定位這張海報的標題區，取原圖兩字的四個主要連通區。
    pieces = [j for j in range(1, len(stats)) if stats[j, 4] > 1000]
    if len(pieces) != 4:
        raise ValueError(f'標題區連通區數量變成 {len(pieces)}，請核對參考圖')
    regions = sorted(pieces, key=lambda j: stats[j, 0])
    masks = [np.isin(labels, group) for group in (regions[:1], regions[1:])]
    boxes = []
    for part in masks:
        x, y, w, h = cv2.boundingRect(part.astype(np.uint8))
        boxes.append([x+x0, y+y0, w, h])

    # 選擇穿過七橫且避開豎畫的垂直掃描線，取各邊界的中位數。
    columns = []
    for column in masks[0].T:
        edges = runs(column)
        if len(edges) == 7 and np.min(edges[:, 1] - edges[:, 0]) > 8:
            columns.append(edges + y0)
    bars = np.median(columns, axis=0)
    centers = bars.mean(axis=1)
    # 從穿過田部內白的水平掃描線取得中央豎畫寬度。
    middle = []
    for row in masks[0]:
        edges = runs(row)
        if len(edges) == 3:
            middle.append(edges[1, 1] - edges[1, 0])
    return dict(threshold=threshold, boxes_xywh=boxes,
                gap_px=boxes[1][0]-boxes[0][0]-boxes[0][2],
                samples=len(columns), bars_y=bars.tolist(),
                pitch_px=round(float(np.diff(centers).mean()), 3),
                horizontal_px=float(np.median(bars[:, 1]-bars[:, 0])),
                vertical_px=float(np.median(middle)),
                clear_px=float(np.median(bars[1:, 0]-bars[:-1, 1]))), masks


def analyze():
    with Image.open(POSTER) as im:
        gray = np.asarray(im.convert('L'))
    main, masks = measure(gray, THRESHOLD)
    data = dict(sha256=hashlib.sha256(POSTER.read_bytes()).hexdigest(),
                image_wh=list(gray.shape[::-1]), roi_xyxy=ROI,
                primary=main, sensitivity=[measure(gray, t)[0] for t in (135, 165)])
    return data, masks


if __name__ == '__main__':
    print(json.dumps(analyze()[0], indent=2))
