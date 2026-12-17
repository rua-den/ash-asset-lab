from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import sys,numpy as np
from scipy import ndimage
root=Path(sys.argv[1]);ref=np.array(Image.open(root/'goal/Kane-R3-Head-Side.png').convert('RGB').resize((512,512),Image.Resampling.LANCZOS))
points=[(74,212),(57,143),(76,89),(111,48),(158,20),(238,2),(330,8),(411,31),(462,81),(474,151),(470,244),(459,291),(433,348),(404,366),(371,382),(338,339),(320,309),(333,267),(331,233),(318,213),(296,204),(275,215),(266,236),(258,257),(248,283),(232,286),(220,262),(210,249),(205,268),(196,238),(177,202),(158,187),(143,177),(134,148),(111,155),(97,182),(91,212)]
m=Image.new('L',(512,512));ImageDraw.Draw(m).polygon(points,fill=255);v=ref.astype(float)/255.;r,g,b=v.transpose(2,0,1);grey=v.mean(2);mask=(np.array(m)>0)&(grey<.44)&~((r-g>.076)&(r-b>.107));mask=ndimage.binary_opening(mask,iterations=1)
dist,idx=ndimage.distance_transform_edt(~mask,return_indices=True);back=ref.copy();back[~mask]=ref[idx[0][~mask],idx[1][~mask]];l=back.mean(2)/255;fac=np.minimum(1.,.38/np.maximum(.01,l));hair=np.clip(back*fac[:,:,None],0,255).astype('u1');Image.fromarray(hair).save(root/'work/Owner-Side-HairPigment.png')
# Plain *featureless* cheek/temple skin donor: tile a pore-sized cheek patch, vary value gently over the head.
patch=ref[267:295,150:181].astype(float);med=np.median(patch.reshape(-1,3),0);y,x=np.indices((512,512));d=np.cos(.015*x+.003*y)*1.4+np.cos(.010*y)*2.3;tile=patch[y%patch.shape[0],x%patch.shape[1]];tex=np.clip(med[None,None,:]+.22*(tile-med[None,None,:])+d[:,:,None],0,255).astype('u1')
Image.fromarray(tex).save(root/'work/Owner-Temples-Clean.png')
