import json,pathlib,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
r='/tmp/oopsy-voice';m=Kokoro(r+'/kokoro-v1.0.onnx',r+'/voices-v1.0.bin')
out=pathlib.Path('/workspace/shared/oopsy-voice-audition/supporting-voices')
voice=m.get_voice_style('af_heart')*.7+m.get_voice_style('af_bella')*.3
groups={'welcome':['Helloooo, little explorer!', "It's me, Oopsy!", 'Ready for some giggles?', 'Fun or learning? You choose!', 'Which magical door shall we open today?'],'fun':['Yippee! Let’s play!', 'Woohoo! It’s giggle time!', 'Ready, steady, FUN!', 'Welcome to Oopsy’s Fun World!'],'learning':['Come on! Let’s discover something new!', 'Little brains, big adventures!', 'Oops! I’m learning!', 'Welcome to Oopsy’s Learning World!'],'correct':['Woohoo!', 'You did it!', 'Wowzers!', 'Super duper!', 'You’re a little superstar!', 'High five!', 'Yippity yay!', 'Look at you!', 'Oh my giggles!', 'We did it!'],'retry':['Oopsy! Let’s try again!', 'Hehe! That was a silly one!', 'Almost there!', 'Hmm... let’s have another go!', 'That’s okay! We’re learning!', 'Oopsie daisy!', 'Let’s do it together!'],'complete':['Woohoo! We did it!', 'You are doing really well!'],'mistake':['Oh no! Is this shoe a hat?', 'Hee hee! I got it wrong. Can you help me?', 'Oopsy! Let’s try again together!']}
manifest=[]
for g,lines in groups.items():
 for i,t in enumerate(lines):
  x,sr=m.create(t,voice=voice,speed=.96,lang='en-us');x=np.asarray(x,dtype=np.float32);n=min(150,len(x)//3);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);x*=min(.7/(np.max(np.abs(x))+1e-8),.08/(np.sqrt(np.mean(x**2))+1e-8));name=f'oopsy_{g}_{i+1}.wav';sf.write(out/name,np.concatenate([np.zeros(int(sr*.05)),x,np.zeros(int(sr*.15))]),sr);manifest.append({'role':'oopsy','event':g,'file':name,'text':t,'status':'audition_only'})
 print(g,flush=True)
(out/'oopsy-event-manifest.json').write_text(json.dumps(manifest,indent=2))
