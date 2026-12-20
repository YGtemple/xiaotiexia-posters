from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

root = Path(r'C:\Users\temple\Doubao\chats\2026-12-19\new-chat-16\qr_replace')
detector = cv2.QRCodeDetector()

for i in range(1, 5):
    src = root / f'source{i}.img'
    im = Image.open(src).convert('RGB')
    w, h = im.size
    png_path = root / f'source{i}.png'
    im.save(png_path)

    thumb = im.copy()
    thumb.thumbnail((700, 1400), Image.LANCZOS)
    thumb.save(root / f'source{i}_thumb.jpg', quality=88)

    arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    variants = [('orig', arr)]
    if max(w, h) < 2500:
        scale = 2.0
        variants.append(('up2', cv2.resize(arr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)))

    found = []
    for vname, var in variants:
        ok, points = detector.detect(var)
        if ok and points is not None:
            pts = points.reshape(-1, 2)
            if vname == 'up2':
                pts /= 2.0
            found.append((vname, pts))
        okm, decoded, pointsm, _ = detector.detectAndDecodeMulti(var)
        if okm and pointsm is not None:
            ptsm = pointsm.reshape(-1, 4, 2)
            if vname == 'up2':
                ptsm /= 2.0
            for j, pts in enumerate(ptsm):
                found.append((f'{vname}-multi{j}', pts))

    # de-duplicate approximate boxes
    uniq = []
    for name, pts in found:
        box = np.array(pts, dtype=float)
        if not any(np.allclose(box, b, atol=3) for _, b in uniq):
            uniq.append((name, box))

    print(f'image{i}: {w}x{h}, detections={len(uniq)}')
    marked = im.copy()
    draw = ImageDraw.Draw(marked)
    for name, pts in uniq:
        x0, y0 = pts.min(axis=0)
        x1, y1 = pts.max(axis=0)
        print(' ', name, 'bbox=', [round(x0,1), round(y0,1), round(x1,1), round(y1,1)], 'size=', [round(x1-x0,1), round(y1-y0,1)])
        draw.polygon([tuple(p) for p in pts], outline=(255,0,0), width=max(4, w//250))
        pad = int(max(x1-x0, y1-y0) * 0.18)
        crop = im.crop((max(0,int(x0-pad)), max(0,int(y0-pad)), min(w,int(x1+pad)), min(h,int(y1+pad))))
        crop.save(root / f'qr{i}_{int(x0)}_{int(y0)}.png')
    marked.thumbnail((700, 1400), Image.LANCZOS)
    marked.save(root / f'source{i}_detected.jpg', quality=88)
