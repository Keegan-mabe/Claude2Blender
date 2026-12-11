import sys
from PIL import Image
o,W,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; i0=Image.open(f[0]); h=w*i0.height//i0.width
im=Image.new('RGB',(W*w,h*((len(f)+W-1)//W)))
for i,p in enumerate(f): im.paste(Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS),((i%W)*w,i//W*h))
im.save(o)
