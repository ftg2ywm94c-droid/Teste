import subprocess,numpy as np,glob
for n in sorted(glob.glob('*.mp3')):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',n,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4')
    e=np.sqrt(np.convolve(x**2,np.ones(160)/160,'same'))[::160]; m=e.max(); on=[];last=-99
    for i in range(2,len(e)):
        if e[i]>.3*m and e[i]>1.8*e[max(0,i-3)] and i-last>8: on.append(round(i/100,2)); last=i
    X=np.abs(np.fft.rfft(x));f=np.fft.rfftfreq(len(x),1/16000)
    print('%-16s pico %.2f dur %.2f centro %4d Hz ataques %s | %s'%(n,np.abs(x).max(),len(x)/16000,(X*f).sum()/X.sum(),on[:12],''.join('%d'%(9*v/m) for v in e[::5])))
