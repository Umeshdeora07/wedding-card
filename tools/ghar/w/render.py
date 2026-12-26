# draws the film piece by piece (72 pictures = 2.4 s each), both languages at once. python render.py folder worker workers [pieces]
import sys,os,time,subprocess;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np,film
D=sys.argv[1];w,n=int(sys.argv[2]),int(sys.argv[3]);os.makedirs(D,exist_ok=True);P=[int(q) for q in sys.argv[4].split(',')] if len(sys.argv)>4 else list(range(35));F=film.Film(1080,1920)
def pipe(f):return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','ultrafast','-crf','7','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',f],stdin=subprocess.PIPE)
for i in P:
    lock=f'{D}/{i:02d}.lock'
    if os.path.exists(f'{D}/hi_{i:02d}.mkv') and os.path.exists(f'{D}/en_{i:02d}.mkv'):continue
    try:os.close(os.open(lock,os.O_CREAT|os.O_EXCL))
    except FileExistsError:continue
    t0=time.time();q={l:pipe(f'{D}/_{l}_{i:02d}.mkv') for l in('en','hi')}
    for k in range(72):
        t=(i*72+k)/30.;I=F.picture(t);same=not F.words(t);last=None
        for l in q:
            if same and last is not None:J=last
            else:J=F.tone(F.dress(I.copy(),t,l),t).tobytes();last=J
            q[l].stdin.write(J)
    for l in q:
        q[l].stdin.close();assert q[l].wait()==0;os.replace(f'{D}/_{l}_{i:02d}.mkv',f'{D}/{l}_{i:02d}.mkv')
    os.remove(lock);print(i,round((time.time()-t0)/72,2),'s a picture',flush=True)
print('worker',w,'ready',flush=True)
