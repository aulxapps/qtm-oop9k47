# Extend the clean plate upward/downward for tall phones (LaMa outpainting, low-res then upscale)
import numpy as np, cv2, torch, sys
from PIL import Image
torch.set_num_threads(2)
lama=torch.jit.load('/home/claude/art/models/big-lama.pt',map_location='cpu').eval()
P=np.asarray(Image.open('layers/plate.png').convert('RGB')); H,W=P.shape[:2]
ext_top,ext_bot=int(H*0.11),int(H*0.11)
def lama_fill(img,mask,maxdim=1024):
    sc=min(1,maxdim/max(img.shape[:2])); w,h=int(img.shape[1]*sc)//8*8,int(img.shape[0]*sc)//8*8
    t=torch.from_numpy(cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)).permute(2,0,1)[None].float()/255
    m=torch.from_numpy(cv2.resize(mask,(w,h),interpolation=cv2.INTER_NEAREST))[None,None].float()
    with torch.inference_mode(): o=lama(t,m)[0].permute(1,2,0).clamp(0,1).numpy()*255
    return cv2.resize(o,(img.shape[1],img.shape[0]),interpolation=cv2.INTER_CUBIC)
out=np.zeros((H+ext_top+ext_bot,W,3),np.uint8); out[ext_top:ext_top+H]=P
# grow in steps so each pass has context
for side in ['top','bot']:
    step=ext_top//2
    for i in range(2):
        if side=='top': y0=ext_top-(i+1)*step; band=out[y0:y0+step*4].copy(); msk=np.zeros(band.shape[:2],np.uint8); msk[:step]=1
        else: y0=ext_top+H-step*3+i*step; band=out[y0:y0+step*4].copy(); msk=np.zeros(band.shape[:2],np.uint8); msk[-step:]=1
        f=lama_fill(band,msk)
        out[y0:y0+step*4][msk==1]=f[msk==1].astype(np.uint8)
Image.fromarray(out).save('layers/plate_tall.png'); print(out.shape, ext_top)
