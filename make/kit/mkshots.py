import os
P=[open(f).read() for f in('head.js','worlds.js','s1.js','s2.js') if os.path.exists(f)]
open('reel_shots.js','w').write('\n'.join(P))
