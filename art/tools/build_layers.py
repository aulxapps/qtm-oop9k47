import json, numpy as np, cv2, torch
from PIL import Image
from pymatting import estimate_foreground_ml
torch.set_num_threads(2)
S=4; CX=32*S                      # drop screenshot strip
src=np.asarray(Image.open('source_x4g.png').convert('RGB'))
H,W=src.shape[:2]; canvas=src[:,CX:].copy(); CW=canvas.shape[1]
boxes=json.load(open('boxes.json'))
union=np.zeros(canvas.shape[:2],np.float32); meta={'canvas':[CW,H],'source_scale':S,'sprites':{}}
def save_sprite(name,rgb,a,ox,oy):
    ys,xs=np.where(a>0.02); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgb=rgb[y0:y1,x0:x1].astype(np.float64)/255; a=a[y0:y1,x0:x1].astype(np.float64)
    fg=estimate_foreground_ml(rgb,a)       # removes background colour fringe
    out=np.dstack([np.clip(fg,0,1)*255,a*255]).astype(np.uint8)
    Image.fromarray(out,'RGBA').save(f'layers/{name}.png')
    meta['sprites'][name]={'x':int(ox+x0),'y':int(oy+y0),'w':int(x1-x0),'h':int(y1-y0)}
for n,(bx0,by0,bx1,by1) in boxes.items():
    a=np.asarray(Image.open(f'cut/{n}.samx.mask.png')).astype(np.float32)/255
    X0,Y0=bx0*S-CX,by0*S; rgb=canvas[Y0:Y0+a.shape[0],X0:X0+a.shape[1]]
    a=a[:rgb.shape[0],:rgb.shape[1]]
    if n=='balloon':                       # split envelope and basket so they can swing separately
        k,lab=cv2.connectedComponents((a>0.5).astype(np.uint8))
        comps=sorted(range(1,k),key=lambda i:-(lab==i).sum())[:2]
        comps=sorted(comps,key=lambda i:np.where(lab==i)[0].mean())
        for part,ci in zip(['balloon','basket'],comps):
            region=cv2.dilate((lab==ci).astype(np.uint8),np.ones((15,15)))
            save_sprite(part,rgb,a*region,X0,Y0)
    else: save_sprite(n,rgb,a,X0,Y0)
    sl=union[Y0:Y0+a.shape[0],X0:X0+a.shape[1]]; np.maximum(sl,a,out=sl)
# extra holes for thin bits the cutouts drop (drumstick tips)
for (a0,b0,a1,b1) in [(434,694,464,750),(512,718,544,776),(452,796,536,820),(394,698,414,742)]:
    union[b0*S:b1*S,a0*S-CX:a1*S-CX]=1
# clean plate with LaMa
lama=torch.jit.load('/home/claude/art/models/big-lama.pt',map_location='cpu').eval()
hole=cv2.dilate((union>0.03).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
plate=canvas.copy(); k,lab,st,_=cv2.connectedComponentsWithStats(hole)
for i in range(1,k):
    x,y,w,h,_=st[i]; m=int(0.35*max(w,h))
    x0,y0=max(0,x-m),max(0,y-m); x1,y1=min(CW,x+w+m),min(H,y+h+m)
    reg=plate[y0:y1,x0:x1]; msk=(lab[y0:y1,x0:x1]==i).astype(np.uint8)
    sc=min(1.0,900/max(reg.shape[:2])); rw,rh=int(reg.shape[1]*sc)//8*8,int(reg.shape[0]*sc)//8*8
    ri=cv2.resize(reg,(rw,rh),interpolation=cv2.INTER_AREA); rm=cv2.resize(msk,(rw,rh),interpolation=cv2.INTER_NEAREST)
    t=torch.from_numpy(ri).permute(2,0,1)[None].float()/255; tm=torch.from_numpy(rm)[None,None].float()
    with torch.inference_mode(): o=lama(t,tm)[0].permute(1,2,0).clamp(0,1).numpy()*255
    o=cv2.resize(o.astype(np.float32),(reg.shape[1],reg.shape[0]),interpolation=cv2.INTER_CUBIC)
    soft=cv2.GaussianBlur(msk.astype(np.float32),(0,0),6)[...,None]; soft=np.maximum(soft,msk[...,None])
    plate[y0:y1,x0:x1]=(reg*(1-soft)+o*soft).clip(0,255).astype(np.uint8); print('filled',i,w,h,flush=True)
Image.fromarray(plate).save('layers/plate.png'); Image.fromarray(canvas).save('layers/original.png')
json.dump(meta,open('layers/layout.json','w'),indent=1); print(meta)
