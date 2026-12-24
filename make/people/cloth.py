"""woven cloth pictures: veshti, veshti with border, red, khaki, checked lungi, saree, pallu, blouse. Change the colours for new clothes."""
import os,numpy as np
from PIL import Image
W=os.environ.get('PPL','/home/claude/ppl');r=np.random.default_rng(2);n=1024
def weave():
    y,x=np.mgrid[0:n,0:n];a=1-.05*((x%4<2)^(y%4<2));a-=.05*r.random((n,n));s=np.asarray(Image.fromarray((r.random((64,64))*255).astype('u1')).resize((n,n),3)).astype(float)/255;a-=.09*s;a-=.03*r.random((1,n))+.03*r.random((n,1));return a[...,None]
def sv(f,c):Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(f'{W}/{f}.jpg',quality=93)
w=weave();v=np.linspace(0,1,n)[:,None,None];one=np.ones((n,n,1));y,x=np.mgrid[0:n,0:n]
sv('veshti',w*np.array([.93,.90,.82])*one)
c=w*np.array([.95,.94,.89])*one;c=np.where((v>.955)&(v<.985),w*np.array([.10,.30,.16]),c);c=np.where((v>.932)&(v<.944),w*np.array([.78,.58,.18]),c);sv('veshti_border',c)
sv('red',w*np.array([.62,.13,.09])*one);sv('khaki',w*np.array([.60,.47,.30])*one);sv('blouse',w*np.array([.09,.27,.16])*one)
c=np.ones((n,n,3))*np.array([.16,.27,.45]);c[((x%128)<34)|((y%128)<34)]=[.78,.76,.68];c[((x%128)<34)&((y%128)<34)]=[.93,.91,.84];c[((x%128-60)%128<5)|((y%128-60)%128<5)]=[.62,.16,.13];sv('lungi',c*w)
c=np.ones((n,n,3))*np.array([.50,.05,.17]);c[(((x+((y//64)%2)*32)%64-32)**2+(y%64-32)**2)<22]=[.86,.62,.2];h=np.zeros((n,n),bool);h[int(.90*n):int(.985*n)]=1;z=(np.abs((x%48)-24)+np.abs(((y-int(.9*n))%int(.085*n))-int(.0425*n)))<20;c[h]=[.80,.58,.17];c[h&z]=[.10,.30,.17];sv('saree',c*w)
c=np.ones((n,n,3))*np.array([.50,.05,.17]);c[(((x+((y//40)%2)*32)%64-32)**2+((y%40-20)*1.6)**2)<30]=[.86,.62,.2];e=np.minimum(x,n-1-x)<100;c[e]=[.80,.58,.17];z=(np.abs((x%100)-50)+np.abs((y%50)-25)*1.8)<38;c[e&z]=[.10,.30,.17];sv('pallu',c*w)
