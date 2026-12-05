import json, pathlib, numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
root='/tmp/oopsy-voice'; model=Kokoro(root+'/kokoro-v1.0.onnx',root+'/voices-v1.0.bin')
out=pathlib.Path('/workspace/shared/oopsy-voice-audition/supporting-voices')
roles={
'bunny':('af_bella','af_heart',.8,1.08,['Hello, little explorer! I am Bunny.','Hop along with me!','Yippee! You did it!','Oopsy! Let’s try again!']),
'elephant':('am_puck','bf_emma',.90,.78,['Hello, little explorer! I am Elephant.','Let’s count together, nice and slow.','That was wonderful!','Oopsy! Let’s try again!']),
'monkey':('am_puck','af_bella',.70,1.12,['Hello, little explorer! I am Monkey.','Who put this banana on my head?','Yippity yay!','Oopsy! Let’s try again!']),
'duck':('af_sarah','am_puck',.55,1.12,['Hello, little explorer! I am Duck.','Quack quack! Let’s play!','You did it!','Oopsy! Let’s try again!']),
'teddy':('bf_emma','af_sarah',.65,.83,['Hello, little explorer! I am Teddy.','Take your time. We can do it together.','I am so happy for you!','Oopsy! Let’s try again!']),
'penguin':('bf_isabella','af_bella',.65,1.01,['Hello, little explorer! I am Penguin.','Waddle with me! What can we discover?','High five!','Oopsy! Let’s try again!']),
'lion_cub':('am_puck','af_heart',.53,.98,['Hello, little explorer! I am Lion Cub.','Tiny roar! Big adventure!','Super duper!','Oopsy! Let’s try again!']),
}
manifest=[]
for role,(v1,v2,w,speed,lines) in roles.items():
 voice=model.get_voice_style(v1)*w+model.get_voice_style(v2)*(1-w)
 for i,line in enumerate(lines):
  audio,sr=model.create(line,voice=voice,speed=speed,lang='en-us')
  audio=np.asarray(audio,dtype=np.float32); n=min(150,len(audio)//3)
  audio[:n]*=np.linspace(0,1,n); audio[-n:]*=np.linspace(1,0,n)
  audio*=min(.7/(np.max(np.abs(audio))+1e-8), .08/(np.sqrt(np.mean(audio**2))+1e-8))
  audio=np.concatenate([np.zeros(int(sr*.05)),audio,np.zeros(int(sr*.15))])
  name=f'{role}_{i+1}.wav';sf.write(out/name,audio,sr)
  manifest.append(dict(role=role,file=name,text=line,model='Kokoro-82M',status='audition_only',style=[v1,v2,w],speed=speed))
 print(role,flush=True)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
