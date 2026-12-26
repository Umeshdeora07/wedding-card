import re,json,base64,os,hashlib
N='/tmp/ghar/npm/';D={'@3sln/donki-lle-voice-multi@0.1.1':'_3sln_donki-lle-voice-multi','@3sln/donki-lle-voice-multi-2@0.1.1':'_3sln_donki-lle-voice-multi-2','@3sln/donki-lle-voice-multi-3@0.1.1':'_3sln_donki-lle-voice-multi-3'}
s=open(N+D['@3sln/donki-lle-voice-multi@0.1.1']+'/x/package/voice.js').read();j=json.loads(s[s.index('export default')+14:].strip().rstrip(';'))
os.makedirs('st',exist_ok=True)
for f,x in j['files'].items():
    b=b''
    for p in x['parts']:
        k,r=p.split('/c/');t=open(N+D[k]+'/x/package/c/'+r).read();b+=base64.b64decode(t[t.index('"')+1:t.rindex('"')])
    assert len(b)==x['size'],(f,len(b),x['size']);open('st/'+f,'wb').write(b);print(f,len(b))
k=b''.join(open(N+f'kokoro-q8-shards/x/package/kokoro-q8.part{i}.bin','rb').read() for i in range(6));print('kokoro',len(k),hashlib.sha256(k).hexdigest()=='fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478')
os.makedirs('ko',exist_ok=True);open('ko/model.onnx','wb').write(k)
