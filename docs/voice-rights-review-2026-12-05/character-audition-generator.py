import os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
root='/tmp/oopsy-voice'
model=Kokoro(root+'/kokoro-v1.0.onnx',root+'/voices-v1.0.bin')
variants=[('A','af_heart','af_bella',.7,0.96,'en-us'),('B','af_bella','af_sarah',.65,.94,'en-us'),('C','am_puck','af_heart',.7,.97,'en-us'),('D','bf_emma','bf_isabella',.7,.92,'en-gb'),('E','af_heart','am_puck',.55,.98,'en-us')]
phrases=['Hello, little explorer!', "Oopsy! Let's try again!", 'Yippee! You did it!', "Oops! I'm learning!", 'Hee hee hee!']
for label,v1,v2,w,speed,lang in variants:
 voice=model.get_voice_style(v1)*w+model.get_voice_style(v2)*(1-w)
 clips=[]
 for phrase in phrases:
  arr,sr=model.create(phrase,voice=voice,speed=speed,lang=lang)
  arr=np.asarray(arr,dtype=np.float32)
  n=min(120,len(arr)//3)
  if n: arr[:n]*=np.linspace(0,1,n); arr[-n:]*=np.linspace(1,0,n)
  clips.extend([arr,np.zeros(int(sr*.38),dtype=np.float32)])
 sf.write(f'{root}/raw/{label}.wav',np.concatenate(clips),sr)
 print(label,flush=True)
