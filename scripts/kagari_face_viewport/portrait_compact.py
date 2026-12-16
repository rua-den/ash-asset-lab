"""Resize only new rough fabric maps and dye the exposed crown seam."""
import bpy
from pathlib import Path
asset_dir=Path(bpy.data.filepath).parent
for name in ('Kagari_R5_HoodDye','Kagari_R5_LapelDye'):
    im=bpy.data.images[name]
    w,h=im.size
    assert w==h and w in (1024,2048)
    if w>1024: im.scale(1024,1024)
    im.filepath_raw=str(asset_dir/(im.name+'.png'));im.file_format='PNG'
    im.save();im.pack()
    print(name,im.size[:],im.packed_file.size)
o=bpy.data.objects['K_Hood']
old=o.data.materials[1]
m=bpy.data.materials.get('KGR_R5_HoodLining') or old.copy()
m.name='KGR_R5_HoodLining'
p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for field in ('Base Color','Metallic','Roughness','Normal','Occlusion'):
    if field in p.inputs:
        for link in list(p.inputs[field].links):m.node_tree.links.remove(link)
p.inputs['Base Color'].default_value=(.035,.014,.015,1.)
p.inputs['Metallic'].default_value=0.
p.inputs['Roughness'].default_value=.91
o.data.materials[1]=m
bpy.context.view_layer.update()
print('Crown seam and inside use isolated dark wine fabric, not original specular olive sheen.')
