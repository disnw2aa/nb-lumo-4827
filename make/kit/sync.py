import re,json
E=json.load(open('meta.json'))['end']
R=open('reel_shots.js').read()
s=open('src/shots.js').read();s=s[:s.index('//SHOTS')]+'//SHOTS\n'+R.replace("const S2=SH0;",open('camfix.js').read()+"const S2=(t,f)=>SH0(t,(a,b)=>{const o=f(a,b);if(CAMFIX[t])o.cam=CAMFIX[t];return o;});");open('src/shots.js','w').write(s)
T=[float(x) for x in re.findall(r'^S2\(([\d.]+),',R,re.M)];json.dump(T,open('times.json','w'))
iv=sorted((float(a),float(b)) for a,b in re.findall(r'\["(?:b|p|x|v|m)","[^"]*",([\d.]+),([\d.]+)',R));c=e=0;gaps=[]
for a,b in iv:
    if a>e+6:gaps.append((e,a))
    c+=max(0,b-max(a,e));e=max(e,b)
h=[x for x in T if x>=10.8];print(len(T),'shots, avg',round((E-10.9)/max(1,len(h)),2),'coverage',round(c/(E-5),3),'gaps',gaps)
open('t1','w').write(' '.join(f'{a+(b-a)*.72:.2f}' for a,b in zip(T,T[1:]+[E])))
# plants stand still unless the shot asks for it: each shot named here needs a reason that is seen or said
B=re.split(r'^S2\(',R,flags=re.M)[1:];W=[b.split(',')[0] for b in B if re.search(r'\bsway:',b)];print('plants move in',len(W),'of',len(B),'shots:',' '.join(W) or 'none')
M=json.load(open('meta.json'));s=M.get('sub');k=M.get('ask',s-12 if s else E-3.4);b=M.get('bars') or [int(k*x+.5) for x in((.35,.7) if k>100 else (.45,))]
print('subscribe bar at',[x for x in b if x>=11 and x+2.6<=k]+([round(s-.85,2)] if s else []),'(its tap .85 s later; other times: meta.json bars)')
