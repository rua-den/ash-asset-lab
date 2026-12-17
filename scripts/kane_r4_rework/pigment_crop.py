"""Derive a protected pigment sheet from owner Body-Back, never from the speculative close-up."""
from pathlib import Path
from PIL import Image,ImageFilter
from scipy import ndimage
import numpy as np,sys
root=Path(sys.argv[1]);f=Image.open(root/'goal/Kane-R3-Body-Back.png').convert('RGB');s=np.asarray(f);yy=np.clip(np.arange(10,238),0,s.shape[0]-1);crop=s[yy,396:624,:];Image.fromarray(crop).save(root/'work/Owner-BodyBack-HeadCrop.png')
v=crop.astype(float)/255;y,x=np.indices(v.shape[:2]);grey=v.mean(2)
# Back-head silhouette, conservative: exclude background, oxblood scarf and neck skin.
valid=(y<190)&(y>8)&(grey<.52)&~((v[:,:,0]-v[:,:,1]>.086)&(v[:,:,0]-v[:,:,2]>.087))&(((x-115)/98)**2+((y-94)/108)**2<1.13)
valid=ndimage.binary_opening(valid,iterations=1);dist,near=ndimage.distance_transform_edt(~valid,return_indices=True)
ext=crop.copy();ext[~valid]=crop[near[0][~valid],near[1][~valid]]
# Prevent broad pale contour fringes. Preserve the owner's warm graphite, never substitute white paper.
lum=ext.mean(2)/255;factor=np.minimum(1.,.37/np.maximum(lum,.01));ext=np.uint8(np.clip(ext*factor[:,:,None],0,255));Image.fromarray(ext).save(root/'work/Owner-Back-Pigment.png')
