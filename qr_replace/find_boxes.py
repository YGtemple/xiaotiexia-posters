from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

root = Path(r'C:\Users\temple\Doubao\chats\2026-12-19\new-chat-16\qr_replace')
det = cv2.QRCodeDetector()

# broad bottom-right ROIs for target posters
rois = {
    1: (850, 1880, 1180, 2180),
    2: (850, 2260, 1242, 2688),
    3: (520, 1720, 760, 1940),
}

for idx, (x0,y0,x1,y1) in rois.items():
    im_pil = Image.open(root/f'source{idx}.png').convert('RGB')
    im = cv2.cvtColor(np.array(im_pil), cv2.COLOR_RGB2BGR)
    roi = im[y0:y1, x0:x1]
    rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
    # white-ish QR card/interior
    mask = ((rgb[:,:,0]>220)&(rgb[:,:,1]>220)&(rgb[:,:,2]>220)).astype(np.uint8)*255
    # close QR modules into one card
    k = max(9, min(roi.shape[:2])//25)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (k,k))
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=3)
    contours,_ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    print(f'\nIMAGE {idx} ROI {(x0,y0,x1,y1)} kernel {k}')
    boxes=[]
    for c in sorted(contours, key=cv2.contourArea, reverse=True)[:5]:
        x,y,w,h = cv2.boundingRect(c)
        area=cv2.contourArea(c)
        boxes.append((x0+x,y0+y,w,h,area))
        print(' contour bbox=', (x0+x,y0+y,x0+x+w,y0+y+h), 'wh=',(w,h),'area=',round(area))
    # projection ranges: columns/rows with substantial white pixels
    col = (mask>0).sum(axis=0)
    row = (mask>0).sum(axis=1)
    print(' col max', col.max(), 'runs > max*0.25:', end=' ')
    th=col.max()*0.25
    runs=[]; inrun=False
    for j,v in enumerate(col):
        if v>th and not inrun: s=j; inrun=True
        if (v<=th or j==len(col)-1) and inrun:
            e=j-1 if v<=th else j; runs.append((x0+s,x0+e)); inrun=False
    print(runs)
    print(' row max', row.max(), 'runs > max*0.25:', end=' ')
    th=row.max()*0.25
    runs=[]; inrun=False
    for j,v in enumerate(row):
        if v>th and not inrun: s=j; inrun=True
        if (v<=th or j==len(row)-1) and inrun:
            e=j-1 if v<=th else j; runs.append((y0+s,y0+e)); inrun=False
    print(runs)
    # QR points
    ok, pts = det.detect(im)
    if ok:
        print(' QR detect points=', np.round(pts.reshape(4,2),1).tolist())
    okm, decoded, ptsm, straight = det.detectAndDecodeMulti(im)
    if okm:
        for j,p in enumerate(ptsm):
            print(' QR multi points', j, np.round(p.reshape(4,2),1).tolist(), 'decoded_len', len(decoded[j]) if decoded is not None else None)
    # save mask and overlay
    vis = im_pil.crop((x0,y0,x1,y1)).resize(((x1-x0)*3,(y1-y0)*3), Image.Resampling.NEAREST)
    d=ImageDraw.Draw(vis)
    for x,y,w,h,a in boxes[:3]:
        X=(x-x0)*3;Y=(y-y0)*3;W=w*3;H=h*3
        d.rectangle([X,Y,X+W,Y+H], outline=(255,0,0), width=3)
    if ok:
        q=pts.reshape(4,2)
        d.line([((p[0]-x0)*3,(p[1]-y0)*3) for p in q]+[((q[0][0]-x0)*3,(q[0][1]-y0)*3)], fill=(0,255,0), width=3)
    vis.save(root/f'analysis{idx}.jpg', quality=92)
    Image.fromarray(closed).save(root/f'mask{idx}.png')

# Source 4 dark-pixel projection within QR vertical band
im4 = Image.open(root/'source4.png').convert('RGB')
a4=np.array(im4)
# QR only y 300:940
band=a4[300:940,:,:]
dark=(band.mean(axis=2)<100).astype(np.uint8)
col=dark.sum(axis=0); row=dark.sum(axis=1)
print('\nSOURCE4 dark projections')
print('col max',col.max())
for th_frac in [0.05,0.1,0.2]:
    th=col.max()*th_frac
    runs=[];inrun=False
    for j,v in enumerate(col):
        if v>th and not inrun: s=j;inrun=True
        if (v<=th or j==len(col)-1) and inrun:
            e=j-1 if v<=th else j; runs.append((s,e));inrun=False
    print(' col th',th_frac,runs[:5])
print('row max',row.max())
for th_frac in [0.05,0.1,0.2]:
    th=row.max()*th_frac
    runs=[];inrun=False
    for j,v in enumerate(row):
        if v>th and not inrun: s=j;inrun=True
        if (v<=th or j==len(row)-1) and inrun:
            e=j-1 if v<=th else j; runs.append((300+s,300+e));inrun=False
    print(' row th',th_frac,runs[:5])
ok,pts=det.detect(cv2.cvtColor(a4,cv2.COLOR_RGB2BGR))
print('QR points', np.round(pts.reshape(4,2),1).tolist() if ok else None)
