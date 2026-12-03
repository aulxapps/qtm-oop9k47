import torch, numpy as np, sys
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(2)
m = ModelLoader().load_from_file(sys.argv[1]).eval()
im = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32)/255
H,W,_ = im.shape; T=160; P=12; S=4
out = np.zeros((H*S,W*S,3),np.float32)
x = torch.from_numpy(im).permute(2,0,1)[None]
with torch.no_grad():
  for y0 in range(0,H,T):
    for x0 in range(0,W,T):
      ya,xa=max(0,y0-P),max(0,x0-P); yb,xb=min(H,y0+T+P),min(W,x0+T+P)
      o = m(x[:,:,ya:yb,xa:xb])[0].permute(1,2,0).clamp(0,1).numpy()
      ty,tx=(y0-ya)*S,(x0-xa)*S; h=min(T,H-y0)*S; w=min(T,W-x0)*S
      out[y0*S:y0*S+h, x0*S:x0*S+w]=o[ty:ty+h,tx:tx+w]
Image.fromarray((out*255).round().astype(np.uint8)).save(sys.argv[3])
print('done', out.shape)
