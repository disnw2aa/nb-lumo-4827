"""python3 parts.py FILE.glb ... : the material names (for "dress" in cast.json) and the actions of a model"""
import json,struct,sys
for f in sys.argv[1:]:
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);print(f.split('/')[-1],'| parts:',', '.join(m['name'].removeprefix('x_') for m in j.get('materials',[]) if not any(k in m['name'] for k in('brow','eye','lash'))),'| actions:',', '.join(sorted(a['name'] for a in j.get('animations',[]))))
