"""Shade the ortho depth buffers from c2_groove_views.py with fixed side-relative lights."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).resolve().parents[1]/'Renders/2026-12-15_codex-groove'
font=ImageFont.truetype('arial.ttf',21)
for side in 'LR':
    for view in ['tight','door']:
        for mode in ['flat','grazing']:
            for i,label in enumerate(['source','v009','new']):
                x=np.load(D/f'{side}_{view}_{label}.npy')
                h,w=x.shape
                if not i:
                    out=Image.new('RGB',(w*3,h+40),'#192531')
                dz,dy=np.gradient(x,17/w if view=='tight' else 88/w)
                norm=np.sqrt(1+dy**2+dz**2)
                if mode=='flat':
                    light=(1+.27*dz-.23*dy)/norm*.81
                else:
                    light=(.23+.23*dz-.96*dy)/norm*2.8
                rgb=(.14+np.clip(light,0,.96))[:,:,None]*np.array([217,229,240])
                rgb[x==0]=[25,37,49]
                out.paste(Image.fromarray(np.clip(rgb,0,255).astype('uint8')),(i*w,40))
                ImageDraw.Draw(out).text((i*w+14,7),f'{side}   /   {label}   /   {mode}',font=font)
            out.save(D/f'{side}_{view}_{mode}.png')
