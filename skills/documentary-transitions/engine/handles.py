#!/usr/bin/env python3
"""Export real source audio handles aligned as independently editable timeline stems."""
import argparse,json,pathlib,subprocess as sp
from render import probe_duration
def run():
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['j-cut','l-cut','sound-bridge']);p.add_argument('--a',required=True);p.add_argument('--b',required=True);p.add_argument('--hold',type=float,default=1);p.add_argument('--overlap',type=float,default=.25);p.add_argument('--output-dir',required=True);a=p.parse_args()
    if not 0<a.overlap<a.hold: p.error('0 < overlap < hold required')
    out=pathlib.Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    # Picture cut at hold. Source A end and source B start represent intended audio boundary.
    dA=probe_duration(a.a);dB=probe_duration(a.b)
    before=a.hold+(a.overlap if a.kind=='l-cut' else 0)
    after=a.hold+(a.overlap if a.kind in ('j-cut','sound-bridge') else 0)
    if dA<before or dB<after:raise ValueError('Source handles too short')
    astart=dA-before; bstart=0
    delayB=0 if after==2*a.hold else a.hold-(a.overlap if a.kind in ('j-cut','sound-bridge') else 0)
    for path,start,length,delay,name in [(a.a,astart,before,0,'A-original'),(a.b,bstart,after,delayB,'B-original')]:
        sp.run(['ffmpeg','-v','error','-y','-ss',str(start),'-i',path,'-map','0:a:0','-af',f'atrim=duration={length},adelay={round(delay*1000)}:all=1,apad,atrim=duration={2*a.hold}','-c:a','pcm_s24le','-ar','48000',str(out/(name+'.wav'))],check=True)
    spec={'kind':a.kind,'picture_cut_s':a.hold,'timeline_length_s':2*a.hold,'A_source_start_s':astart,'A_source_duration_s':before,'B_source_start_s':bstart,'B_source_duration_s':after,'B_timeline_start_s':delayB,'note':'Original audio, separately editable, no synthetic dialogue, no mix. Confirm semantic timing by listening. Align the chosen source picture cut in the NLE; this is an audio-handle plan, not an automatic picture edit.'}
    (out/'alignment.json').write_text(json.dumps(spec,indent=2));print(json.dumps(spec))
if __name__=='__main__': run()
