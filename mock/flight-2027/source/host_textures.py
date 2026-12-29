import numpy as np,sys
from PIL import Image
T='as_/textures/';h=sys.argv[1]
a=np.asarray(Image.open(T+'skin_young_asian_female.jpg').convert('RGB').resize((2048,2048)),float);b=np.asarray(Image.open(T+'skin_young_african_female.jpg').convert('RGB').resize((2048,2048)),float)
s=a**.68*b**.32;s*=np.array([1.06,1.0,.95]);Image.fromarray(np.clip(s,0,255).astype('u1')).save('r/skin.png')
im=Image.open(T+'outfit_toigo_female_suit.png').convert('RGBA');s=np.asarray(im,float);l=s[...,:3].mean(2);sat=s[...,:3].max(2)-s[...,:3].min(2);k=((l<95)&(sat<28))[...,None];c=np.array([122,12,36.])*(l/52)[...,None]**.8;o=np.where(k,c,s[...,:3]);n=o.shape[0];o[int(.28*n):int(.6*n),int(.78*n):]=[240,232,220];Image.fromarray(np.dstack([np.clip(o,0,255),s[...,3]]).astype('u1')).save('r/suit.png')
im=np.asarray(Image.open(T+'hair_'+h+'.png').convert('RGBA'),float);l=im[...,:3].mean(2,keepdims=True)/255;l=l/max(.05,np.percentile(l[im[...,3]>128],95));c=np.array([20,12,9])+np.array([72,44,30])*np.clip(l,0,1.3)**1.2;Image.fromarray(np.dstack([np.clip(c,0,255),im[...,3]]).astype('u1')).save('r/hair.png')
