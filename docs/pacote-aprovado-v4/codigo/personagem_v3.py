"""Personagem v3 - medido dos frames reais da referencia (127 frames, 2fps).
Essencia: rosto branco chapado contorno preto grosso, olho ponto pequeno,
sobrancelha linha, boca simples, cabelo mancha achatada, tronco capsula
curto cor chapada, braco/perna palito pretos LONGOS, mao/pe minusculos.
Cenario detalhado vende qualidade; personagem simples repete sem erro.
"""
from PIL import Image, ImageDraw
import math
GEO=dict(cabeca_w=0.34,cabeca_h=0.27,cabeca_cy=0.20,tronco_top=0.335,tronco_bot=0.56,
 tronco_w=0.20,olho_r=0.016,olho_dx=0.055,olho_cy=0.215,boca_cy=0.275,
 braco_w=0.012,perna_w=0.013,mao_r=0.018,contorno=0.007)
EXP={
 "neutro":(0,"linha"),"surpreso":(-15,"o"),"medo":(-20,"tremendo"),"raiva":(35,"dentes"),
 "deboche":(-10,"sorriso_lado"),"desconfiado":(15,"linha"),"triste":(-25,"arco_baixo"),
 "feliz":(-8,"sorriso"),"dor":(25,"dentes"),"pensando":(10,"linha"),"gargalhada":(-12,"aberta"),
 "confiante":(-5,"sorriso_lado"),"curioso":(-18,"o"),"choque":(-25,"o"),"realizacao":(-20,"o"),
 "superioridade":(-8,"sorriso_lado"),"desprezo":(15,"linha"),"panico":(-25,"aberta"),
 "morto":(0,"x"),"ouvindo":(-15,"linha")}
def personagem(H=1400,roupa=(250,248,245),detalhe=(210,40,50),cabelo=(95,60,35),
               cabelo_tipo="mancha",expressao="confiante",pose="parado",bigode=False,oculos=False):
    W=int(H*0.55); img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    cx=W/2; g=GEO; preto=(25,22,20); cont=max(3,int(H*g["contorno"]))
    quadril=H*g["tronco_bot"]
    pes={"parado":[(cx-H*0.07,H*0.97),(cx+H*0.07,H*0.97)],
         "andando":[(cx-H*0.16,H*0.97),(cx+H*0.17,H*0.92)],
         "sentado":[(cx-H*0.15,H*0.86),(cx+H*0.15,H*0.86)]}.get(pose,[(cx-H*0.07,H*0.97),(cx+H*0.07,H*0.97)])
    if pose=="sentado": quadril=H*0.64
    for px,py in pes:
        d.line([(cx+(px-cx)*0.3,quadril),(px,py)],fill=preto,width=int(H*g["perna_w"]))
        d.line([(px-H*0.03,py),(px+H*0.035,py)],fill=preto,width=int(H*0.016))
    ombro=H*(g["tronco_top"]+0.04)
    maos={"parado":[(cx-H*0.20,H*0.62),(cx+H*0.20,H*0.62)],
          "apontando":[(cx-H*0.20,H*0.62),(cx+H*0.28,H*0.40)],
          "segurando":[(cx-H*0.13,H*0.58),(cx+H*0.13,H*0.58)],
          "ouvindo":[(cx-H*0.17,H*0.24),(cx+H*0.20,H*0.62)],
          "andando":[(cx-H*0.22,H*0.56),(cx+H*0.22,H*0.66)],
          "comemorando":[(cx-H*0.26,H*0.30),(cx+H*0.26,H*0.30)],
          "sentado":[(cx-H*0.20,H*0.62),(cx+H*0.20,H*0.62)]}.get(pose,[(cx-H*0.20,H*0.62),(cx+H*0.20,H*0.62)])
    for mx,my in maos:
        sx=cx+(-H*0.08 if mx<cx else H*0.08)
        d.line([(sx,ombro),(mx,my)],fill=preto,width=int(H*g["braco_w"]))
        r=H*g["mao_r"]; d.ellipse([mx-r,my-r,mx+r,my+r],fill=(255,255,255),outline=preto,width=cont)
    # tronco capsula
    tw,th=H*g["tronco_w"],H*(g["tronco_bot"]-g["tronco_top"])
    d.rounded_rectangle([cx-tw/2,H*g["tronco_top"],cx+tw/2,H*g["tronco_bot"]],radius=tw*0.42,fill=roupa,outline=preto,width=cont)
    d.line([(cx,H*g["tronco_top"]+H*0.02),(cx,H*g["tronco_bot"]-H*0.02)],fill=tuple(max(0,c-40) for c in roupa),width=cont)
    # laco
    ty=H*g["tronco_top"]+H*0.035
    d.polygon([(cx,ty),(cx-H*0.045,ty-H*0.022),(cx-H*0.045,ty+H*0.022)],fill=detalhe,outline=preto,width=2)
    d.polygon([(cx,ty),(cx+H*0.045,ty-H*0.022),(cx+H*0.045,ty+H*0.022)],fill=detalhe,outline=preto,width=2)
    # cabeca branca
    hw,hh=H*g["cabeca_w"],H*g["cabeca_h"]; cy=H*g["cabeca_cy"]
    d.ellipse([cx-hw/2,cy-hh/2,cx+hw/2,cy+hh/2],fill=(255,255,255),outline=preto,width=cont)
    # cabelo mancha
    if cabelo_tipo=="mancha":
        d.pieslice([cx-hw/2,cy-hh*0.72,cx+hw/2,cy+hh*0.28],180,360,fill=cabelo,outline=preto,width=cont)
        for dx,dy,r in [(-0.32,-0.52,0.20),(0,-0.62,0.24),(0.32,-0.52,0.20)]:
            d.ellipse([cx+hw*dx-hw*r/2,cy+hh*dy-hh*r/2,cx+hw*dx+hw*r/2,cy+hh*dy+hh*r/2],fill=cabelo)
    elif cabelo_tipo=="longo":
        d.rounded_rectangle([cx-hw*0.58,cy-hh*0.62,cx+hw*0.58,cy+hh*0.95],radius=hw*0.35,fill=cabelo,outline=preto,width=cont)
        d.ellipse([cx-hw/2,cy-hh/2,cx+hw/2,cy+hh/2],fill=(255,255,255))
        d.pieslice([cx-hw/2,cy-hh*0.72,cx+hw/2,cy+hh*0.28],180,360,fill=cabelo)
    elif cabelo_tipo=="careca":
        for s in (-1,1): d.ellipse([cx+s*hw*0.42-hw*0.16,cy-hh*0.35,cx+s*hw*0.42+hw*0.16,cy+hh*0.25],fill=cabelo)
    ang,boca=EXP.get(expressao,EXP["neutro"])
    for s in (-1,1):
        ex=cx+s*H*g["olho_dx"]; ey=H*g["olho_cy"]; r=H*g["olho_r"]
        if boca=="x":
            d.line([(ex-r*1.6,ey-r*1.6),(ex+r*1.6,ey+r*1.6)],fill=preto,width=cont)
            d.line([(ex-r*1.6,ey+r*1.6),(ex+r*1.6,ey-r*1.6)],fill=preto,width=cont)
        else:
            d.ellipse([ex-r,ey-r,ex+r,ey+r],fill=preto)
            if expressao in ("surpreso","choque","realizacao","curioso"):
                d.ellipse([ex-r*2.6,ey-r*3.2,ex+r*2.6,ey+r*3.2],outline=preto,width=cont)
        bx0,bx1=ex-H*0.045,ex+H*0.045; by=ey-H*0.055
        dy=math.tan(math.radians(ang))*H*0.045*(1 if s>0 else -1)
        d.line([(bx0,by+dy if s<0 else by-dy),(bx1,by-dy if s<0 else by+dy)],fill=preto,width=int(H*0.011))
        if oculos: d.ellipse([ex-H*0.055,ey-H*0.055,ex+H*0.055,ey+H*0.055],outline=preto,width=cont)
    by=H*g["boca_cy"]; bw=H*0.055
    if boca in ("aberta","o"):
        bh=H*(0.05 if boca=="aberta" else 0.035)
        d.ellipse([cx-bw/2,by-bh/2,cx+bw/2,by+bh/2],fill=(90,30,35),outline=preto,width=cont)
    elif boca=="dentes":
        d.rounded_rectangle([cx-bw/2,by-H*0.02,cx+bw/2,by+H*0.02],radius=4,fill=(255,255,255),outline=preto,width=cont)
        for i in range(-1,2): d.line([(cx+i*bw/3,by-H*0.02),(cx+i*bw/3,by+H*0.02)],fill=preto,width=2)
    elif boca in ("sorriso","sorriso_lado"):
        off=H*0.015 if boca=="sorriso_lado" else 0
        d.arc([cx-bw/2+off,by-H*0.035,cx+bw/2+off,by+H*0.035],15,165,fill=preto,width=int(H*0.011))
    elif boca=="arco_baixo":
        d.arc([cx-bw/2,by,cx+bw/2,by+H*0.06],200,340,fill=preto,width=int(H*0.011))
    elif boca=="tremendo":
        d.line([(cx-bw/2+i*bw/6,by+(H*0.006 if i%2 else -H*0.006)) for i in range(7)],fill=preto,width=int(H*0.010))
    elif boca!="x":
        d.line([(cx-bw/2,by),(cx+bw/2,by)],fill=preto,width=int(H*0.010))
    if bigode:
        for s in (-1,1): d.ellipse([cx+s*H*0.035-H*0.04,by-H*0.03,cx+s*H*0.035+H*0.04,by-H*0.005],fill=cabelo)
    return img
ELENCO={
 "rafael":dict(roupa=(250,248,245),detalhe=(210,40,50),cabelo=(95,60,35)),
 "rival":dict(roupa=(190,40,140),detalhe=(240,190,60),cabelo=(30,25,25)),
 "prefeito":dict(roupa=(45,50,70),detalhe=(160,30,40),cabelo=(170,170,175),cabelo_tipo="careca",bigode=True),
 "bruno":dict(roupa=(60,110,180),detalhe=(240,200,60),cabelo=(40,30,25)),
 "dono":dict(roupa=(240,235,225),detalhe=(90,140,90),cabelo=(70,45,30)),
 "hospede":dict(roupa=(130,70,180),detalhe=(240,190,60),cabelo=(120,70,35),cabelo_tipo="longo"),
 "hospede2":dict(roupa=(70,150,150),detalhe=(250,240,220),cabelo=(160,160,165),oculos=True),
 "motorista":dict(roupa=(50,80,60),detalhe=(240,200,60),cabelo=(50,40,35)),
}
def gerar(nome="rafael",expressao="confiante",pose="parado",H=1400):
    return personagem(H=H,expressao=expressao,pose=pose,**ELENCO[nome])
