import os
# extra_worlds.js / tale.js: optional, see README (worlds_weaver.js, tale_drawn.js)
P=[open(f).read() for f in('head.js','worlds.js','tale.js','extra_worlds.js','s1.js','s2.js') if os.path.exists(f)]
open('reel_shots.js','w').write('\n'.join(P))
