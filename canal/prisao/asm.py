D='/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/'
c=open(D+'cofre/src.html').read().split('\n')
head='\n'.join(c[0:87])
head=head.replace('<title>Cofre do banco</title>','<title>Fuga da prisão</title>').replace('"Cofre do banco"','"Fuga da prisão de segurança máxima"')
head=head.replace('const DUR = 58.6;','const DUR = 57.8;').replace("const VAULT = '__VAULT__', MAN = '__GLB_MAN__';","const PRISON = '__PRISON__', MAN = '__GLB_MAN__';")
head=head.replace('const fog = new THREE.FogExp2(0xc9c6c0, 0);','const fog = new THREE.FogExp2(0x141a22, 0);')
parse='\n'.join(c[163:219]); tail='\n'.join(c[721:])
P=D+'prisao/'
src=head+'\n'+open(P+'mats.part').read()+'\n'+parse+'\n'+open(P+'scene.part').read()+'\n'+open(P+'rig.part').read()+'\n'+open(P+'post.part').read()+'\n'+open(P+'seek.part').read()+'\n'+tail
open(P+'src.html','w').write(src)
