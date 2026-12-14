import collections,hashlib,json,struct,sys
from pathlib import Path
def motion(p):
 raw=Path(p).read_bytes()
 assert raw[:4]==b'glTF'
 n=struct.unpack_from('<I',raw,12)[0]
 d=json.loads(raw[20:20+n])
 b=raw[28+n:]
 def data(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
  assert a['componentType']==5126 and 'sparse' not in a
  size=4*{'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
  off=v.get('byteOffset',0)+a.get('byteOffset',0)
  stride=v.get('byteStride',size)
  return (a['count'],a['type'],b''.join(b[off+x*stride:off+x*stride+size] for x in range(a['count'])))
 samples={}
 for anim in d['animations']:
  for ch in anim['channels']:
   node=d['nodes'][ch['target']['node']]['name']; path=ch['target']['path']
   k=(anim['name'].split('_Armature')[0], node, path)
   assert k not in samples,k
   s=anim['samplers'][ch['sampler']]
   samples[k]=(s.get('interpolation','LINEAR'), data(s['input']),data(s['output']))
 return raw,d,samples
a,x,l=motion(sys.argv[1]); b,y,r=motion(sys.argv[2]); common=l.keys()&r.keys()
diff=collections.Counter(k[0] for k in common if l[k]!=r[k]); maxima=collections.Counter()
for k in common:
 if l[k]==r[k]:continue
 for tag,i in [('time',1),('sample',2)]:
  xpl=l[k][i][-1];xpr=r[k][i][-1]
  if len(xpl)==len(xpr):
   m=max((abs(s[0]-t[0]) for s,t in zip(struct.iter_unpack('<f',xpl),struct.iter_unpack('<f',xpr))),default=0)
   maxima[tag]=max(maxima[tag],m)
out={'baseline_sha256':hashlib.sha256(a).hexdigest(),'v2_rebuild_sha256':hashlib.sha256(b).hexdigest(),'baseline_clips':len(x['animations']),'v2_clips':len(y['animations']),'baseline_channels':len(l),'v2_channels':len(r),'missing_channels':len(l.keys()-r.keys()),'added_channels':len(r.keys()-l.keys()),'changed_channels':sum(diff.values()),'changed_channels_by_clip':dict(sorted(diff.items())),'max_deltas_for_equal_length_channels':dict(maxima)}
print(json.dumps(out,indent=2))
