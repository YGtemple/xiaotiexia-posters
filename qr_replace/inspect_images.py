from pathlib import Path
from PIL import Image

p = Path(r'C:\Users\temple\Doubao\chats\2026-12-19\new-chat-16\qr_replace')
for f in sorted(p.glob('source*.img')):
    im = Image.open(f)
    print(f.name, im.format, im.size, im.mode)
    ext = {
        'JPEG': '.jpg',
        'MPO': '.jpg',
        'PNG': '.png',
        'WEBP': '.webp',
    }.get(im.format, '.bin')
    nf = f.with_name(f.stem + ext)
    if not nf.exists():
        f.rename(nf)
        print('renamed ->', nf.name)
