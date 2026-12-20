from pathlib import Path
from PIL import Image
import numpy as np

root=Path(r'C:\Users\temple\Doubao\chats\2026-12-19\new-chat-16\qr_replace')
ims={i:np.array(Image.open(root/f'source{i}.png').convert('RGB')) for i in [1,2,3,4]}

def runs(mask, offset=0):
    out=[]; s=None
    for i,v in enumerate(mask):
        if v and s is None: s=i
        if s is not None and ((not v) or i==len(mask)-1):
            e=i-1 if not v else i
            if e-s>=2: out.append((offset+s,offset+e,e-s+1))
            s=None
    return out

def hscan(idx,y,x0,x1,thr=180):
    a=ims[idx][y,x0:x1]
    mask=a.min(axis=1)>thr
    print(f'img{idx} H y={y} x{x0}-{x1} thr{thr}:', runs(mask,x0))
    # print sampled transitions around boundaries
    for x in range(x0,x1):
        if x==x0 or mask[x-x0]!=mask[x-x0-1]:
            print(' transition x',x,'rgb',a[x-x0].tolist())

def vscan(idx,x,y0,y1,thr=180):
    a=ims[idx][y0:y1,x]
    mask=a.min(axis=1)>thr
    print(f'img{idx} V x={x} y{y0}-{y1} thr{thr}:', runs(mask,y0))
    for y in range(y0,y1):
        if y==y0 or mask[y-y0]!=mask[y-y0-1]:
            print(' transition y',y,'rgb',a[y-y0].tolist())

hscan(1,2035,890,1170)
vscan(1,1035,1900,2170)
hscan(2,2450,880,1220)
vscan(2,1045,2280,2630)
hscan(3,1835,535,735,170)
vscan(3,635,1745,1930,170)
# source4 QR matrix approximate dark/light boundary using non-white at central horizontal y=620
hscan(4,620,120,770,240)
vscan(4,450,300,935,240)
