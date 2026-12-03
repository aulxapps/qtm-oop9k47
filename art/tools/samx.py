# Minimal SAM (vit_b, Apache-2.0) wrapper: box+points -> soft, edge-refined alpha
import sys, json, numpy as np, onnxruntime as ort, cv2
from PIL import Image
D='/root/.rembg/models/sam/sam_vit_b_01ec64.'
o=ort.SessionOptions(); o.intra_op_num_threads=2; o.enable_cpu_mem_arena=False; o.enable_mem_pattern=False
enc=ort.InferenceSession(D+'encoder.onnx',o); dec=ort.InferenceSession(D+'decoder.onnx',o)
def segment(img, box, pts=()):
    """img: PIL RGB crop; box: (x0,y0,x1,y1) in crop px; pts: [(x,y,label)] in crop px"""
    W,H=img.size; CH,CW=684,1024; k=min(CW/W,CH/H); w,h=round(W*k),round(H*k)
    can=Image.new('RGB',(CW,CH)); can.paste(img.resize((w,h),Image.BICUBIC),(0,0))
    emb=enc.run(None,{'input_image':np.asarray(can).astype(np.float32)})[0]
    P=[(box[0],box[1],2),(box[2],box[3],3)]+list(pts)
    c=np.array([[[x*k,y*k] for x,y,_ in P]+[[0,0]]],np.float32)
    l=np.array([[L for *_,L in P]+[-1]],np.float32)
    mi=np.zeros((1,1,256,256),np.float32); hm=np.zeros(1,np.float32)
    for _ in range(2):
        m,iou,low=dec.run(None,{'image_embeddings':emb,'point_coords':c,'point_labels':l,
            'mask_input':mi,'has_mask_input':hm,'orig_im_size':np.array([CH,CW],np.float32)})
        mi=low.astype(np.float32); hm=np.ones(1,np.float32)
    logit=cv2.resize(m[0,0][:h,:w],(W,H),interpolation=cv2.INTER_CUBIC)
    hard=(logit>0).astype(np.uint8)
    # keep largest blobs touching prompts, fill holes
    n,lab,st,_=cv2.connectedComponentsWithStats(hard)
    keep=np.zeros_like(hard)
    for i in range(1,n):
        if st[i,4]>0.02*hard.sum(): keep[lab==i]=1
    inv=(1-keep).astype(np.uint8); n2,lab2,st2,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n2):
        x,y,ww,hh,a=st2[i]
        if x>0 and y>0 and x+ww<W and y+hh<H and a<0.03*W*H: keep[lab2==i]=1
    a=keep.astype(np.float32)
    guide=np.asarray(img).astype(np.float32)/255
    a=cv2.ximgproc.guidedFilter(guide,a,radius=4,eps=1e-3)
    return np.clip(a,0,1), float(iou[0,0])
if __name__=='__main__':
    S=4; src=Image.open('source_x4g.png').convert('RGB'); boxes=json.load(open('boxes.json')); pts=json.load(open('points.json'))
    for n in sys.argv[1:] or boxes:
        x0,y0,x1,y1=boxes[n]; c=src.crop((x0*S,y0*S,x1*S,y1*S)); m=1*S
        a,iou=segment(c,(m,m,c.width-m,c.height-m),[((px-x0)*S,(py-y0)*S,L) for px,py,L in pts.get(n,[])])
        Image.fromarray((a*255).astype(np.uint8)).save(f'cut/{n}.samx.mask.png'); print(n,round(iou,3),flush=True)
