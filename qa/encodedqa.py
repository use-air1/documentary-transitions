import pathlib,sys,json,subprocess as sp,wave,concurrent.futures
import numpy as np
sys.path.insert(0,'skills/documentary-transitions/engine')
from catalog import CAT
out=pathlib.Path('output')
def check(r):
 slug=r['mode'];fixture=r['fixture'];f=out/('gallery/clips' if fixture=='still' else 'vertical')/(slug+'.mp4');wav=f.with_suffix('.wav')
 ps=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
 vs=next(s for s in ps if s['codec_type']=='video');aus=next(s for s in ps if s['codec_type']=='audio')
 assert vs['codec_name']=='h264' and aus['codec_name']=='aac' and aus['sample_rate']=='48000'
 assert vs['r_frame_rate']=='24/1' and int(vs['nb_frames'])==r['frames']
 assert (vs['width'],vs['height'])==((640,360) if fixture=='still' else (270,480))
 # Decode ALL frames and audio samples; any decoder error fails this mode.
 sp.run(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(f),'-f','null','-'],check=True)
 with wave.open(str(wav)) as w:
  assert w.getnchannels()==1 and w.getframerate()==48000 and abs(w.getnframes()/48000-r['duration_s'])<=1/48000
  samples=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')/32768
 peak=20*np.log10(max(abs(samples)));assert abs(peak-r['sfx_peak_dbfs'])<.025
 active=np.flatnonzero(abs(samples)>max(abs(samples))*.05)/48000
 assert active[0]>=r['cue_s']-.4 and active[-1]<=r['cue_s']+.4
 # Compare decoded AAC sample envelope with stem timing; codec may add slight edge ringing.
 dec=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-']),dtype='<f4')
 assert abs(len(dec)-len(samples))<2048
 aa=np.flatnonzero(abs(dec)>max(abs(dec))*.05)/48000
 assert abs(aa[0]-active[0])<.075 and abs(aa[-1]-active[-1])<.075
 return dict(mode=slug,fixture=fixture,frames=r['frames'],duration_s=r['duration_s'],cue_s=r['cue_s'],peak_dbfs=round(peak,3),onset_s=round(float(active[0]),5),tail_s=round(float(active[-1]),5),aac_onset_s=round(float(aa[0]),5),aac_tail_s=round(float(aa[-1]),5))
rows=json.loads((out/'renders.json').read_text())
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex: data=list(ex.map(check,rows))
(out/'encodedqa.json').write_text(json.dumps(data,indent=2));print('passed',len(data),'encoded stream frame-count, audio decode/peak, cue timing and AAC vs WAV alignment tests')
