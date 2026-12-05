from kokoro_onnx import Kokoro
import numpy as np, soundfile as sf
from pathlib import Path
r='/tmp/oopsy-voice';m=Kokoro(r+'/kokoro-v1.0.onnx',r+'/voices-v1.0.bin')
out=Path('/workspace/shared/oopsy-voice-audition/teacher')
phrases=["Hello, Alex! Let's learn together.", "This is a lion. Lion. A lion is a big cat.", "Can you find the lion?", "Good job, Alex! You're doing really well!", "That's okay. Let's try together."]
for name,a,b,w,speed,lang in [('warm_teacher','af_heart','af_sarah',.65,.91,'en-us'),('bubbly_teacher','af_bella','af_heart',.55,.93,'en-us'),('gentle_teacher','bf_emma','bf_isabella',.75,.9,'en-gb')]:
 voice=m.get_voice_style(a)*w+m.get_voice_style(b)*(1-w);clips=[]
 for phrase in phrases:
  x,sr=m.create(phrase,voice=voice,speed=speed,lang=lang);x=np.asarray(x,dtype=np.float32);n=min(150,len(x)//3);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);clips += [x,np.zeros(int(sr*.50),dtype=np.float32)]
 sf.write(out/(name+'.wav'),np.concatenate(clips),sr);print(name,flush=True)
