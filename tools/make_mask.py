import sys
from rembg import remove, new_session
from PIL import Image
src,out=sys.argv[1],sys.argv[2]
s=new_session('u2net_human_seg')
im=Image.open(src).convert('RGB')
m=remove(im,session=s,only_mask=True)
m.save(out)
print(m.size)
