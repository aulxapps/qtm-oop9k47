"""Center the rendered body and snap its visible bottom to the specified 24px anchor."""
from PIL import Image, ImageFilter
from pathlib import Path
import sys
p=Path(sys.argv[1])
im=Image.open(p).convert("RGBA")
W,H=im.size
a=im.getchannel('A')
box=a.point(lambda x: 255 if x>8 else 0).getbbox()
dx=W//2-(box[0]+box[2])//2
dy=H-24-box[3]
# Gently smooth sampling noise in the fully opaque interior, leaving edge alpha intact.
rgb=im.convert('RGB')
blur=rgb.filter(ImageFilter.GaussianBlur(1.8))
opaque=a.point(lambda v: 255 if v>=250 else 0).filter(ImageFilter.MinFilter(5))
rgb=Image.composite(blur,rgb,opaque)
# Quantize only RGB, keep full alpha for anti-aliased edges. No true color loss at the boundary.
q=rgb.quantize(colors=96,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert('RGB')
q.putalpha(a)
out=Image.new('RGBA',(W,H))
out.paste(q,(dx,dy))
out.save(p,optimize=True)
print('alpha bounds',out.getchannel('A').point(lambda x:255 if x>8 else 0).getbbox(),'bytes',p.stat().st_size)
