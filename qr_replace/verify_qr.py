from pathlib import Path
from PIL import Image
import zxingcpp

root=Path(r'C:\Users\temple\Doubao\chats\2026-12-19\new-chat-16\qr_replace')
paths=[
 root/'source4.png',
 root/'output_v1/source_qr_tile.png',
 *[root/f'output_v1/poster{i}_new_qr.jpg' for i in [1,2,3]],
]
for p in paths:
    im=Image.open(p).convert('RGB')
    res=zxingcpp.read_barcodes(im)
    print(p.name, 'count=',len(res))
    for r in res:
        print('  format=',r.format,'text_len=',len(r.text),'prefix=',r.text[:24])
