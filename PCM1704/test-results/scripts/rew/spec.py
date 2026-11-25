from rew import *
import base64, struct
def spec():
    c=get('rta/captured-data?unit=dBFS'); c=c[0] if isinstance(c,list) else c
    raw=base64.b64decode(c['magnitude']); m=struct.unpack('>%df'%(len(raw)//4),raw); return c['startFreq'],c['freqStep'],m
def pk(s,f,w=8):
    f0,df,m=s; i=int(round((f-f0)/df)); lo=max(0,i-w); seg=m[lo:i+w+1]; j=max(range(len(seg)),key=lambda k:seg[k]); return round(f0+(lo+j)*df,1), round(seg[j],1)
def floor(s,f,w=40):
    f0,df,m=s; i=int(round((f-f0)/df)); seg=sorted(m[i-w:i+w]); return round(seg[len(seg)//2],1)
