from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(r'C:\Users\temple\Doubao\chats\2026-12-19\new-chat-16\qr_replace')
regions = {
    1: (880, 1890, 1180, 2170),
    2: (870, 2270, 1242, 2670),
    3: (530, 1730, 750, 1950),
    4: (100, 280, 800, 950),
}
try:
    font = ImageFont.truetype('arial.ttf', 14)
except Exception:
    font = ImageFont.load_default()

for i, box in regions.items():
    im = Image.open(root / f'source{i}.png').convert('RGB')
    crop = im.crop(box)
    scale = 3 if i != 4 else 2
    big = crop.resize((crop.width*scale, crop.height*scale), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(big)
    x0,y0,_,_ = box
    for x in range((x0//10)*10, box[2]+1, 10):
        X=(x-x0)*scale
        color=(255,0,0) if x%50==0 else (255,180,180)
        d.line([(X,0),(X,big.height)], fill=color, width=1)
        if x%20==0:
            d.text((X+1,1), str(x), fill=(255,0,0), font=font)
    for y in range((y0//10)*10, box[3]+1, 10):
        Y=(y-y0)*scale
        color=(255,0,0) if y%50==0 else (255,180,180)
        d.line([(0,Y),(big.width,Y)], fill=color, width=1)
        if y%20==0:
            d.text((1,Y+1), str(y), fill=(255,0,0), font=font)
    out=root/f'grid{i}.png'
    big.save(out)
    print(out, big.size)
