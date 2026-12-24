D='/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/'
c=open(D+'cofre/src.html').read().split('\n')
head='\n'.join(c[0:87])
head=head.replace('<title>Cofre do banco</title>','<title>Rio congelado</title>').replace('"Cofre do banco"','"O que acontece se você cair num rio congelado"')
head=head.replace('const DUR = 58.6;','const DUR = 55.2;').replace("const VAULT = '__VAULT__', MAN = '__GLB_MAN__';","const RIVER = '__RIVER__', MAN = '__GLB_MAN__';")
head=head.replace('const fog = new THREE.FogExp2(0xc9c6c0, 0);','const fog = new THREE.FogExp2(0xcdb9ad, 0);').replace('background:#1a1816','background:#1c1e26')
parse='\n'.join(c[163:219]).replace("set('JOINTS_0', 'skinIndex');", "set('JOINTS_0', 'skinIndex'); set('COLOR_0', 'color');")
tail='\n'.join(c[721:])
P=D+'gelo/'
MO=open('/home/user/Teste/canal/motion/motion.part').read()
src=head+'\n'+open(P+'mats.part').read()+'\n'+parse+'\n'+open(P+'plan.part').read()+'\n'+MO+'\nconst MT_T = motionTable(MPT, DUR);\n'+open(P+'scene.part').read()+'\n'+open(P+'rig.part').read()+'\n'+open(P+'anatomy.part').read()+'\n'+open(P+'post.part').read()+'\n'+open(P+'seek.part').read()+'\n'+tail
open(P+'src.html','w').write(src)
