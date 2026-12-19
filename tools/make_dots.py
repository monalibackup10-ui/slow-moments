import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src,msk,out,prev=sys.argv[1:5]
N=66000
rng=np.random.default_rng(7)
rgb=np.asarray(Image.open(src).convert('RGB'),dtype=np.float32)/255
H,W=rgb.shape[:2]
lum=(0.2126*rgb[...,0]+0.7152*rgb[...,1]+0.0722*rgb[...,2])
m=np.asarray(Image.open(msk).convert('L'),dtype=np.float32)/255
mb=m>0.5
mb=nd.binary_closing(mb,structure=np.ones((9,9)),iterations=2)
mb=nd.binary_fill_holes(mb)
# lum normalised within subject
lo,hi=np.percentile(lum[mb],[2,99.5]); L0=np.clip((lum-lo)/(hi-lo),0,1)
# local contrast so features survive as dots
yy0,xx0=np.mgrid[0:lum.shape[0],0:lum.shape[1]]
B=nd.gaussian_filter(L0,22.0)
L=np.clip(0.5+(L0-B)*2.1+(B-0.5)*0.55,0,1)
head=np.where(yy0<640,1.0,np.clip(1-(yy0-640)/180.0,0.0,1.0))
# keep the face itself a touch brighter than the shirt
L=np.clip(L*(0.82+0.3*head),0,1)
L=np.where(yy0<305,np.minimum(L,0.3),L)   # shelf edge above the hair
# depth from silhouette: rounded edges, flat-ish interior, extra bulge on head/face
D=nd.distance_transform_edt(mb)
z=0.26*(1-np.exp(-D/70.0))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
xf,yf=262,410   # face centre (px)
z+=0.16*np.exp(-(((xx-xf)/95)**2+((yy-yf)/140)**2)/2)*mb
Lb=nd.gaussian_filter(L,2.0)
z+=0.025*(Lb-0.5)*mb
zs=nd.gaussian_filter(z,3.0)
S=4.5/960.0          # world units per px
X0,Y0=318,240        # px mapped to world x=0 and to y=2.0
gy,gx=np.gradient(zs)          # per px
nx=-gx/S; ny=gy/S; nz=np.ones_like(zs)   # y axis flips
nn=np.sqrt(nx**2+ny**2+nz**2); nx/=nn; ny/=nn; nz/=nn
# ridge: local contrast; thin: near silhouette
ridge=L-nd.gaussian_filter(L,5.0)
r90=np.percentile(np.abs(ridge[mb]),90); ridge=np.clip(ridge/r90,-1,1)
thin=np.clip(1-D/22.0,0,1)*0.8
# soft fade at the photo's own edges so the crop doesn't show
edge=np.minimum.reduce([xx,W-1-xx,H-1-yy])
fade=np.clip(edge/70.0,0,1)**1.3
# sampling density: stipple (brighter = denser) but never empty
dens=mb*(0.10+0.90*Lb**1.5)*(0.25+0.75*fade)*(0.55+1.45*head)
p=dens.ravel()/dens.sum()
idx=rng.choice(H*W,size=N,p=p)
py,px=np.divmod(idx,W)
jx=px+rng.random(N); jy=py+rng.random(N)
g=lambda a: a[py,px]
wx=(jx-X0)*S; wy=(Y0-jy)*S+2.0; wz=g(zs)+rng.normal(0,0.004,N)
part=np.zeros(N,np.uint8)
# glint dots: crisp highlights on the head and neck (eyes, chain, strands)
hl=(g(ridge)>0.85)&(g(L)>0.72)&(jy<820)&(jy>320)
part[hl]=1
print('glint dots',hl.sum(),'z range',wz.min(),wz.max(),'x',wx.min(),wx.max(),'y',wy.min(),wy.max())
rand=rng.random(N)
rec=np.zeros(N,dtype=[('x','<i2'),('y','<i2'),('z','<i2'),('r','<u2'),('nx','i1'),('ny','i1'),('nz','i1'),('rd','i1'),('th','u1'),('lu','u1'),('pt','u1'),('fd','u1')])
rec['x']=np.round(wx*8000);rec['y']=np.round(wy*8000);rec['z']=np.round(wz*8000)
rec['r']=np.round(rand*65535)
rec['nx']=np.round(g(nx)*127);rec['ny']=np.round(g(ny)*127);rec['nz']=np.round(g(nz)*127)
rec['rd']=np.round(g(ridge)*127);rec['th']=np.round(g(thin)*255)
rec['lu']=np.round(np.clip(g(L),0,1)*255);rec['pt']=part;rec['fd']=np.round(g(fade)*255)
hdr=np.array([0x53414E43,N,16,0],dtype='<u4')   # 'SANC', count, stride
with open(out,'wb') as f: f.write(hdr.tobytes()); f.write(rec.tobytes())
print('bytes',16+rec.nbytes)
# preview: ortho stipple render
P=np.zeros((900,700),np.float32)
cx=((wx/S)+350).astype(int); cy=((2.0-wy)/S*0.9375).astype(int)
ok=(cx>=0)&(cx<700)&(cy>=0)&(cy<900)
np.add.at(P,(cy[ok],cx[ok]),(0.25+1.0*g(L)[ok])*g(fade)[ok])
P=nd.gaussian_filter(P,0.7); P=np.clip(P/np.percentile(P[P>0],99)*255,0,255).astype(np.uint8)
Image.fromarray(P).save(prev)
