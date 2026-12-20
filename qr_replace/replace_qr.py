from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

root = Path(r'C:\Users\temple\Doubao\chats\2026-12-19\new-chat-16\qr_replace')
outdir = root / 'output_v1'
outdir.mkdir(exist_ok=True)

# 从第四张截图中只裁二维码区域（不含头像、昵称和底部提示语）
src = Image.open(root / 'source4.png').convert('RGB')
qr_crop = src.crop((126, 296, 766, 936))  # 640x640
gray = qr_crop.convert('L')
# 统一成纯黑白，避免截图灰底/压缩噪点；缩放后再二值化，保证小尺寸边缘清晰
qr_big = gray.resize((640, 640), Image.Resampling.LANCZOS)
qr_bw = qr_big.point(lambda p: 0 if p < 165 else 255).convert('RGB')
qr_bw.save(outdir / 'source_qr_tile.png')

# 坐标依据原图像素扫描得到：先铺白盖住旧码，再按正方形贴入新码
configs = {
    1: {
        'fill': (924, 1927, 1143, 2151),
        'side': 216,
        'paste': (925, 1928),
        'crop': (880, 1885, 1180, 2175),
    },
    2: {
        'fill': (901, 2305, 1191, 2604),
        'side': 288,
        'paste': (902, 2306),
        'crop': (860, 2265, 1225, 2640),
    },
    3: {
        'fill': (567, 1766, 706, 1908),
        'side': 137,
        'paste': (568, 1767),
        'crop': (535, 1735, 735, 1930),
    },
}

detector = cv2.QRCodeDetector()
source_cv = cv2.cvtColor(np.array(qr_bw), cv2.COLOR_RGB2BGR)
ok_s, decoded_s, pts_s, _ = detector.detectAndDecodeMulti(source_cv)
source_payloads = decoded_s if ok_s else []
print('source decode:', ok_s, [len(x) for x in source_payloads])

for idx, cfg in configs.items():
    im = Image.open(root / f'source{idx}.png').convert('RGB')
    d = ImageDraw.Draw(im)
    d.rectangle(cfg['fill'], fill=(255,255,255))
    tile = qr_bw.resize((cfg['side'], cfg['side']), Image.Resampling.LANCZOS)
    # 缩放后再做一次轻量二值化，避免灰边
    tile_g = tile.convert('L').point(lambda p: 0 if p < 170 else 255)
    tile = tile_g.convert('RGB')
    im.paste(tile, cfg['paste'])

    out_path = outdir / f'poster{idx}_new_qr.jpg'
    im.save(out_path, quality=96, subsampling=0)

    # 局部预览
    preview = im.crop(cfg['crop'])
    scale = 3 if idx != 2 else 2
    preview = preview.resize((preview.width*scale, preview.height*scale), Image.Resampling.NEAREST)
    preview.save(outdir / f'poster{idx}_qr_preview.jpg', quality=95)

    arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    ok, decoded, points, _ = detector.detectAndDecodeMulti(arr)
    matches = False
    if ok and decoded:
        matches = any(x in source_payloads for x in decoded if x)
    print(f'poster{idx}: saved {out_path.name}, qr_detected={ok}, decoded_count={len(decoded) if decoded else 0}, payload_match={matches}')
