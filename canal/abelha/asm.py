D='/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/'
c=open(D+'cofre/src.html').read().split('\n')
head='\n'.join(c[0:87])
head=head.replace('<title>Cofre do banco</title>','<title>Picada de abelha</title>').replace('"Cofre do banco"','"O que acontece se uma abelha te picar"')
head=head.replace('const DUR = 58.6;','const DUR = 41.2;').replace("const VAULT = '__VAULT__', MAN = '__GLB_MAN__';","const BEE = '__BEE__', MAN = '__GLB_MAN__';")
head=head.replace('new THREE.PerspectiveCamera(50, W / H, 0.02, 200)','new THREE.PerspectiveCamera(30, W / H, 0.01, 130)').replace('background:#1a1816','background:#6f9a58')
parse='\n'.join(c[163:219]).replace("set('JOINTS_0', 'skinIndex');", "set('JOINTS_0', 'skinIndex'); set('COLOR_0', 'color');")
tail='\n'.join(c[721:])
P=D+'abelha/'
src=head+'\n'+open(P+'mats.part').read()+'\n'+parse+'\n'+open(P+'scene.part').read()+'\n'+open(D+'gelo/post.part').read()+'\n'+open(P+'seek.part').read()+'\n'+tail
open(P+'src.html','w').write(src)
