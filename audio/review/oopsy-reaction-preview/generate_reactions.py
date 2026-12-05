"""Original synthetic cartoon reactions for Oopsy. No recordings or external samples."""
import hashlib, json, wave
from pathlib import Path
import numpy as np
SR=24000
OUT=Path(__file__).parent
def chirp(f0,f1,d,kind='bright',seed=1):
    n=int(SR*d);t=np.arange(n)/SR;x=t/d
    f=f0+(f1-f0)*x+12*np.sin(2*np.pi*7*t)
    p=np.cumsum(f)/SR*2*np.pi
    attack=np.minimum(x/.12,1);release=np.minimum((1-x)/.18,1)
    env=attack*release*np.sin(np.pi*x)**.55
    rng=np.random.default_rng(seed)
    if kind=='giggle':
        # Soft vowel-like resonances, a little breath, no intelligible speech.
        harmonics=sum((.9*np.exp(-((k*f-950)/500)**2)+.36*np.exp(-((k*f-2400)/800)**2))/k**.65*np.sin(k*p) for k in range(1,9))
        breath=np.convolve(rng.normal(0,1,n),np.ones(7)/7,mode='same')
        y=.75*harmonics+.055*breath
    elif kind=='purr': y=np.sin(p)*(0.65+.25*np.sin(2*np.pi*20*t))+.16*np.sin(2*p)
    elif kind=='trumpet':y=np.sin(p+.42*np.sin(2*p))+.28*np.sin(2*p)
    else:y=np.sin(p)+.18*np.sin(2*p)+.05*np.sin(3*p)
    return y*env
def render(name,parts,seconds,description):
    a=np.zeros(int(SR*seconds))
    for start,w,gain in parts:
        i=int(start*SR);n=min(len(a)-i,len(w));a[i:i+n]+=w[:n]*gain
    # gentle fade to silence, restrained peak; mono offline PCM
    fade=int(.018*SR);a[:fade]*=np.linspace(0,1,fade);a[-fade:]*=np.linspace(1,0,fade)
    a*=.19/max(np.max(np.abs(a)),1e-12)
    p=OUT/(name+'.wav')
    with wave.open(str(p),'wb') as w:w.setparams((1,2,SR,len(a),'NONE','not compressed'));w.writeframes(np.round(a*32767).astype('<i2').tobytes())
    return {'file':p.name,'description':description,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'seconds':seconds,'approval':'candidate; audio listening and device approval pending','source':'original procedural synthesis; no third-party clips or voice recording'}
rows=[]
# Same recognizable short-short-long contour, variations use the same musical identity.
for name,notes,desc in [
 ('oopsy_giggle_signature',[(435,535,.19),(510,620,.19),(560,365,.34)],'Signature little creature laugh: two rising chuckles ending in a falling squeaky laugh'),
 ('oopsy_giggle_shy',[(370,445,.15),(435,520,.15),(490,345,.26)],'Quieter shy giggle for a silly mistake'),
 ('oopsy_giggle_delight',[(470,580,.18),(555,690,.18),(630,410,.37)],'Happy excited giggle for a celebration')]:
    starts=[0,.205,.43];rows.append(render(name,[(s,chirp(f,g,d,'giggle',i+91),v) for i,(s,(f,g,d),v) in enumerate(zip(starts,notes,[.85,.96,1]))],.86,desc))
for name,parts,d,desc in [
 ('bunny_nose_squeak',[(0,chirp(650,930,.16),.8),(.19,chirp(810,580,.18),.65)],.42,'Soft playful bunny reaction, not a real animal recording'),
 ('elephant_trumpet_soft',[(0,chirp(210,330,.32,'trumpet'),.9),(.26,chirp(330,240,.25,'trumpet'),.65)],.58,'Gentle cartoon elephant reaction, not a real animal sound'),
 ('monkey_cheeky_chuckle',[(i*.15,chirp(f,f+90,.12,'giggle',i+39),.8) for i,f in enumerate([400,465,390])],.52,'Playful monkey chuckle, created from synthesis'),
 ('penguin_happy_chirp',[(0,chirp(780,520,.16),.8),(.2,chirp(640,850,.18),.65)],.43,'Bright little penguin reaction'),
 ('lion_cub_purr',[(0,chirp(165,235,.45,'purr'),.85),(.35,chirp(220,150,.26,'purr'),.5)],.68,'Soft friendly cub purr, not a growl'),
 ('teddy_comfort_hum',[(0,chirp(260,330,.25,'purr'),.8),(.28,chirp(330,260,.3,'purr'),.7)],.65,'Warm teddy hum'),
 ('oopsy_pratfall_giggle',[(0,chirp(370,125,.2),.6),(.23,chirp(420,580,.16,'giggle'),.7),(.43,chirp(530,345,.27,'giggle'),.8)],.76,'Gentle cartoon tumble with a short laugh')]:
    rows.append(render(name,parts,d,desc))
(OUT/'reaction-provenance.json').write_text(json.dumps({'scope':'Original offline nonverbal cartoon SFX candidates; not final approved voice or genuine animal recordings','sample_rate':SR,'channels':1,'files':rows},indent=2)+'\n')
print('Generated',len(rows),'original reaction candidates')
