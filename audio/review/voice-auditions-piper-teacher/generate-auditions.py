import pathlib,wave,json,hashlib,numpy as np
from piper_tts import PiperVoice,SynthesisConfig
r=pathlib.Path('/tmp/oopsy-piper/ljspeech');out=pathlib.Path('/workspace/shared/oopsy-voice-audition/piper-teacher')
model=r/'en_US-ljspeech-medium.onnx';v=PiperVoice.load(model)
lines={'welcome':'Hello, little explorer! Let’s learn together.','animal':'This is a rabbit. Rabbit. A rabbit has long ears.','count':'Let’s count the stars. One, two, three.','colour':'This is blue. Blue like the sky.','shape':'This is a circle. A circle is round.','food':'This is a banana. Banana.','vehicle':'This is a train. A train travels on tracks.','object':'This is a spoon. We can eat soup with a spoon.','body':'These are your hands. You can clap your hands.','opposite':'Big and small. Can you find something big?','instrument':'This is a drum. We can tap a drum.','habit':'Let’s wash our hands with soap and water.','ask':'Can you find the rabbit?','praise':'Good job! You are doing really well!','retry':'That’s okay. Let’s try together.','complete':'Wonderful work! We learned something new today.'}
manifest=[]
for key,t in lines.items():
 p=out/(key+'.wav')
 with wave.open(str(p),'wb') as w:v.synthesize_wav(t,w,SynthesisConfig(length_scale=1.12,volume=.62,sentence_silence=.25))
 with wave.open(str(p),'rb') as w:
  a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2');sr=w.getframerate()
 peak=int(np.max(np.abs(a.astype(np.int32))));manifest.append({'file':p.name,'text':t,'peak_dbfs':round(20*np.log10(max(peak,1)/32768),2),'sample_rate':sr,'duration':round(len(a)/sr,2),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':'audition_only'})
 print(key,flush=True)
(out/'manifest.json').write_text(json.dumps({'model':'en_US-ljspeech-medium','model_sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'config_sha256':hashlib.sha256((r/(model.name+'.json')).read_bytes()).hexdigest(),'runtime':'piper-tts 1.9.0','clips':manifest},indent=2))
