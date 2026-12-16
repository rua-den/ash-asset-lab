"""Sleeve-direction-dependent shoulder clearance, only during new actions."""
from math import exp
import bpy

KEYS=('KGR_ShoulderLift_L','KGR_ShoulderLift_R')
SLEEVE=('KGR_SleeveTuck_L','KGR_SleeveTuck_R')

def smooth(a,b,v):
    z=max(0.,min(1.,(v-a)/(b-a)))
    return z*z*(3-2*z)

def install():
    coat=bpy.data.objects['K_Mantle']
    assert not coat.data.shape_keys
    neutral=coat.shape_key_add(name='Basis',from_mix=False)
    for side,name in ((1,KEYS[0]),(-1,KEYS[1])):
        key=coat.shape_key_add(name=name,from_mix=False)
        for v,k in zip(neutral.data,key.data):
            x,y,z=v.co
            edge=smooth(.100,.226,side*x)
            front=smooth(.20,-.044,y)
            drop=smooth(1.505,1.355,z)
            factor=edge*(.52+.48*front)*(.35+.65*drop)
            k.co.x+=side*.049*factor
            k.co.z+=.112*factor
            k.co.y-=.015*front*factor
        key.value=0.
    outfit=bpy.data.objects['K_Outfit']
    assert not outfit.data.shape_keys
    base=outfit.shape_key_add(name='Basis',from_mix=False)
    for side,name in ((1,SLEEVE[0]),(-1,SLEEVE[1])):
        key=outfit.shape_key_add(name=name,from_mix=False)
        for v,k in zip(base.data,key.data):
            x,y,z=v.co
            # Compress only the upper sleeve's filled bicep section locally
            # beneath the shoulder drape. This never thins the lower wrap.
            mask=smooth(.127,.180,side*x)*smooth(.333,.254,side*x)*smooth(1.288,1.354,z)
            strength=.43*mask
            k.co.y+=(.056-y)*strength
            k.co.z+=(1.418-z)*strength
        key.value=0.
    return coat.data.shape_keys,outfit.data.shape_keys

def at_pose(arm):
    p=arm.pose.bones
    result={}
    for side,key in zip(('l','r'),KEYS):
        a=p['upperarm_'+side].head
        elbow=p['lowerarm_'+side].head
        dy=a.y-elbow.y
        dz=elbow.z-a.z
        shoulder_clear=smooth(-.228,-.065,dz)
        # Forward reach also needs cloth lift even if the elbow dips.
        reach=smooth(.045,.190,dy)
        result[key]=max(shoulder_clear,.89*reach)
    return result
