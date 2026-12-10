import array,hashlib,json,math,pathlib,subprocess,wave
p=pathlib.Path('preview-release/night-road')
original=p/'crow-original.ogg'
assert hashlib.sha1(original.read_bytes()).hexdigest()=='cfaba8f53c0ac397cf96a9ea5de1695b836fa7a3'
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(original),'-af','highpass=f=110,lowpass=f=3500','-ac','1','-ar','24000','-f','s16le','-'])
a=array.array('h');a.frombytes(raw)
n=72000
start=max(range(0,len(a)-n,12000),key=lambda i:sum(x*x for x in a[i:i+n:4]))
v=a[start:start+n];peak=max(map(abs,v));assert peak>100
for i,x in enumerate(v):v[i]=int(x*min(1,i/480,(n-1-i)/480)*min(3,18000/peak))
(p/'crow-candidate.s16').write_bytes(v.tobytes())
e=pathlib.Path('evidence');e.mkdir(exist_ok=True)
with wave.open(str(e/'candidate.wav'),'wb') as w:w.setparams((1,2,24000,n,'NONE','not compressed'));w.writeframes(v.tobytes())
(e/'crow-source.json').write_text(json.dumps({'author':'Zeimusu','source':'https://commons.wikimedia.org/wiki/File:Corvus_macrorhynchos_2005-07-10.ogg','license':'https://creativecommons.org/licenses/by-sa/2.5/','sha1':hashlib.sha1(original.read_bytes()).hexdigest(),'derived_sha256':hashlib.sha256(v.tobytes()).hexdigest(),'start_s':start/24000,'duration':3,'changes':'extract, filter, resample, peak normalize, edge fade; derivative CC BY-SA 2.5'},indent=2))
