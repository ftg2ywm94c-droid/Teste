// Ele freou sozinho e passou primeiro: visual pintado à mão (base: Ele pagou caro pra perder).
// Sol dourado contra sombras roxo-azuladas (nunca preto puro). Materiais próprios: 80-99 personagens 2D, 100+ cenário.
uniform vec3 feet[16];
uniform int nfeet;
uniform float crack, stationOn, rainy;
uniform vec4 pool;   // poça de luz da cobertura: centro xz, meia-largura xz
float shadow2(sampler2DShadow s,vec4 u,float spread,float bias){
    vec3 p=.5+.5*u.xyz;p.z-=bias;
    if(any(greaterThan(abs(p.xy-.5),vec2(.498))))return 1.;
    float c=0.;
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        c+=texture(s,p+vec3(vec2(i,j)*spread,0.));
    return mix(c/9.,1.,smoothstep(.425,.497,max(abs(p.x-.5),abs(p.y-.5))));
}

void deform(inout vec3 p,inout vec3 n){}

float sunShadow(vec3 P,bool dyn){
    float s=shadow2(shade,solar*vec4(P,1.),.00041,.00063);
    if(dyn)s=min(s,shadow2(actor,localSun*vec4(P,1.),.00156,.00086));
    return s;
}
// sombra de contato macia sob os pés (pares calcanhar-ponta)
float contact(vec3 P){
    float occ=0.;
    for(int i=0;i<nfeet;i++){
        vec3 a=feet[2*i],d=feet[2*i+1]-a;
        vec3 q=P-a;
        if(dot(q,q)>4.)continue;
        q-=d*sat(dot(q,d)/max(.0001,dot(d,d)));
        float r=dot(q.xz,q.xz)+2.*sq(q.y);
        occ=max(occ,.75*exp(-r*90.)+.35*exp(-r*14.));
    }
    return occ;
}
vec3 shadowTint(){return mix(vec3(.40,.39,.74),vec3(.34,.37,.70),rainy);}
vec3 cel(vec3 alb,float nl,float sh,float soft){
    float l=smoothstep(-.02,soft,nl)*sh;
    vec3 sunTint=mix(vec3(1.30,1.08,.82),vec3(.80,.84,.98),rainy);
    return alb*mix(shadowTint(),sunTint,.06+.94*l);
}
// pinceladas: variação de tom em manchas alongadas
float strokes(vec2 p,float s){
    return noise(vec2(p.x*s,p.y*s*.35))*.6+noise(p*s*2.3)*.4;
}
vec3 asphaltCol(vec3 P,float grit){
    vec3 c=vec3(.30,.29,.35);
    c*=.86+.28*strokes(P.xz,.9);
    c+=.05*(hash(floor(P.xz*90.))-.5);          // brita
    c=mix(c,vec3(.22,.21,.27),.55*smoothstep(.62,.72,noise(P.xz*.17)));   // remendos
    return c;
}
// rachaduras: bordas de células (Voronoi); cada aresta aparece quando crack passa do seu limiar -> crescem aos poucos
float crackEdge(vec2 p){
    vec2 c=floor(p),f=fract(p);
    float d1=8.,d2=8.;vec2 i1=c,i2=c;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        vec2 g=vec2(i,j);
        vec2 o=vec2(hash(c+g),hash(c+g+17.3));
        vec2 r=g+o-f;float d=dot(r,r);
        if(d<d1){d2=d1;i2=i1;d1=d;i1=c+g;}else if(d<d2){d2=d;i2=c+g;}
    }
    float edge=(sqrt(d2)-sqrt(d1))*.5;
    float h=hash(i1+i2*1.37);                // limiar da aresta
    float grow=smoothstep(h-.05,h+.05,crack*1.15-.05);
    return edge/max(grow,.001);
}
void paint0(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    bool chr=k<100;
    float sh=sunShadow(P,!chr);
    if(k==80){col=vec3(.105,.075,.14);return;}             // contorno: tinta escura arroxeada
    vec3 alb=vec3(1.,0.,1.);
    float soft=.18;
    vec3 R=reflect(-normalize(eye-P),n);
    float glossy=pow(sat(dot(R,light)),18.);
    // ---- personagens
    if(k==81)alb=vec3(.88,.58,.44);                         // pele Rafael
    if(k==82)alb=vec3(.78,.85,.95);                         // camisa clara
    if(k==83)alb=vec3(.27,.17,.13);                         // cabelo Rafael
    if(k==84)alb=vec3(.95,.68,.58);                         // pele rival
    if(k==85)alb=vec3(.58,.16,.52);                         // terno chamativo (ameixa)
    if(k==86)alb=vec3(1.,.74,.16);                          // gravata/relógio dourado
    if(k==87)alb=vec3(.12,.11,.22);                         // cabelo lambido
    if(k==88)alb=vec3(1.,.98,.94);                          // branco (olho, dente, gola)
    if(k==89)alb=vec3(.70,.18,.24);                         // boca
    if(k==90)alb=vec3(.88,.62,.30);                         // cachorro
    if(k==91)alb=vec3(.97,.90,.78);                         // cachorro claro
    if(k==92)alb=vec3(.36,.30,.42);                         // calça/sapato escuro
    if(k==93)alb=vec3(.52,.30,.17);                         // cachorro: orelha e mancha marrom
    if(k==94)alb=vec3(.84,.20,.22);                         // coleira vermelha
    if(k==95)alb=vec3(1.,.80,.30);                          // plaquinha dourada
    if(k==90||k==91||k==93)alb*=.93+.12*strokes(P.xz+P.y*.7,2.2); // pelo pincelado
    if(chr){
        vec3 Vd=normalize(eye-P);
        vec3 Lc=normalize(light-2.*min(0.,dot(light,Vd))*Vd);   // chave do desenho sempre do lado da câmera
        float l=smoothstep(-.02,soft,dot(n,Lc))*sh;
        col=alb*mix(shadowTint()*1.15,vec3(1.10,1.0,.90),.06+.94*l);
        if(k==88||k==86||k==95)col+=.06;
        if(k==95||k==88)col+=.25*pow(sat(dot(R,Lc)),24.);
        return;
    }
    // ---- cenário
    if(k==100){                                             // capim seco dourado (o verde não domina)
        float s=strokes(P.xz,.55);
        alb=mix(vec3(.62,.55,.27),vec3(.46,.50,.27),smoothstep(.35,.7,s));
        alb=mix(alb,vec3(.74,.62,.34),.35*smoothstep(.6,.8,noise(P.xz*.09)));
        alb*=.9+.2*noise(P.xz*3.1);
        soft=.5;
    }
    if(k==101){alb=vec3(.66,.53,.40)*(.85+.3*strokes(P.xz,1.4));alb+=.04*(hash(floor(P.xz*60.))-.5);soft=.5;}  // acostamento de terra/cascalho
    if(k==102){
        alb=asphaltCol(P,grit);
        if(crack>0.){
            float e=crackEdge(P.xz*.55+.08*vec2(noise(P.xz*.9),noise(P.zx*.9+3.)));
            float w=.035+.03*noise(P.xz*2.1);
            float line=1.-smoothstep(w*.45,w,e);
            float rim=1.-smoothstep(w,w*1.9,e);
            alb=mix(alb,alb*1.25+.04,rim*.6);
            alb=mix(alb,vec3(.10,.07,.15),line);
        }
        if(rainy>0.)alb=mix(alb,alb*.7+vec3(.05,.06,.12),rainy);
        soft=.45;
    }
    if(k==103||k==104){                                     // faixa pintada gasta
        vec3 paintc=k==103?vec3(.95,.93,.86):vec3(.98,.76,.20);
        float wear=smoothstep(.45,.75,noise(P.xz*vec2(2.6,.7))+.25*(hash(floor(P.xz*70.))-.5));
        alb=mix(paintc,asphaltCol(P,grit),.75*wear);
        soft=.45;
    }
    if(k==105){alb=vec3(.80,.77,.72)*(.9+.16*strokes(P.xz+P.y,1.2));soft=.4;}      // concreto
    if(k==106){alb=vec3(.10,.40,.29);col=cel(alb,nl,sh,.3)+.18*glossy;return;}   // placa verde da rodovia (só detalhe)
    float grime=mix(.78,1.,smoothstep(.05,.9,P.y))*(.94+.1*noise(P.xy*1.7+P.zy*1.3));   // sujeira pintada perto do chão
    if(k==107)alb=vec3(.86,.20,.17)*grime;                  // vermelho do posto
    if(k==108)alb=vec3(.94,.91,.84)*grime;                  // metal pintado claro
    if(k==124)alb=vec3(1.,.78,.10)*grime;                   // amarelo de placa
    if(k==125){alb=vec3(.97,.97,.95);col=cel(alb,nl,sh,.3)+.35*glossy;return;}          // branco refletivo
    if(k==126){                                             // letras/visores: apagados ou acesos
        col=mix(cel(vec3(.86,.83,.76),nl,sh,.3),vec3(2.3,2.0,1.35),stationOn);return;
    }
    if(k==127){                                             // vitrine da loja: reflexo azul ou interior quente
        vec3 off=cel(vec3(.20,.27,.44),nl,sh,.3)+.3*pow(sat(dot(R,light)),10.);
        col=mix(off,vec3(1.75,1.2,.62)*(.85+.15*noise(P.xy*3.)),stationOn);return;
    }
    if(k==109)alb=vec3(.20,.19,.25);                        // borracha/metal escuro
    if(k==110){                                             // vidro (retrovisores); a estufa do hatch não tem vidro: só frisos de reflexo
        vec3 Vd=normalize(eye-P);float fr=pow(1.-sat(abs(dot(n,Vd))),2.);
        alb=vec3(.30,.40,.58);col=cel(alb,nl,sh,.3)+mix(vec3(.10,.10,.18),vec3(1.,.72,.55),fr)*.55
            +.35*pow(sat(dot(reflect(-Vd,n),light)),12.);return;}
    if(k==160){                                             // vidro translúcido (2a passada com alfa da engine)
        vec3 Vd=normalize(eye-P);float fr=pow(1.-sat(abs(dot(n,Vd))),2.);
        col=mix(vec3(.42,.50,.66),vec3(1.15,.86,.66),fr)+.6*pow(sat(dot(reflect(-Vd,n),light)),18.);return;}
    if(k==148){col=vec3(1.25,1.12,.86);return;}             // farol aceso (fim de tarde)
    if(k==111){                                             // lâmpada: apagada ou acesa
        col=mix(vec3(.42,.40,.50),vec3(2.4,1.8,.9),stationOn);return;
    }
    if(k==112)alb=mix(vec3(.45,.25,.15),vec3(.70,.45,.26),.5+.5*sin(P.y*40.+noise(P.xz*3.)*6.));
    if(k==113)alb=vec3(.98,.70,.12);                        // amarelo das máquinas
    if(k==114){alb=vec3(.56,.50,.52)*(.8+.35*strokes(P.xz+P.y*.7,.8));soft=.5;}   // pedra
    if(k==115){alb=mix(vec3(.20,.40,.62),vec3(.42,.70,.86),noise(P.xz*.6+tm*.1));col=cel(alb,nl,sh,.6)+.3*pow(sat(dot(reflect(-normalize(eye-P),n),light)),20.);return;}
    if(k==116){alb=mix(vec3(.30,.40,.22),vec3(.52,.55,.26),noise(P.xy*.9+P.zx*.5));soft=.45;}  // copa de árvore
    if(k==117)alb=vec3(.40,.27,.22);
    if(k==118){                                             // fundo 2D distante (morros pintados)
        alb=mix(vec3(.42,.36,.60),vec3(.66,.50,.56),sat(P.y*.03+.1));
        col=alb*(.9+.15*noise(P.xy*.02));return;
    }
    if(k==119)alb=vec3(.98,.47,.14);                        // laranja
    if(k==120)alb=vec3(1.,.80,.30);                         // moeda
    if(k==121)alb=vec3(.97,.94,.86);                        // papel
    if(k==122)alb=vec3(.20,.38,.62);                        // azul (caminhão)
    if(k==128)alb=vec3(.42,.36,.62)*(.9+.15*noise(P.xy*4.+P.zy*3.));   // sofá (tecido gasto)
    if(k==129)alb=vec3(.96,.80,.62)*grime;                  // parede da casinha
    if(k==130)alb=vec3(.78,.34,.22)*(.9+.12*sin(P.y*28.));  // telhado de barro
    if(k==131)alb=vec3(.22,.45,.82);                        // planta azul
    if(k==136){col=mix(vec3(.72,.80,.95),vec3(.9,.92,1.),.5);return;}   // fio de chuva
    if(k==123)alb=vec3(.92,.50,.20);                        // laranja caminhão
    if(k==132)alb=vec3(.20,.38,.62);                        // cabine azul
    if(k==133)alb=vec3(.86,.20,.17);                        // cabine vermelha
    if(k==134)alb=vec3(.97,.94,.86);                        // cabine branca
    if(k==135)alb=vec3(.40,.65,.32);                        // confete verde (pontual)
    if(k==140){alb=vec3(.42,.08,.10);col=cel(alb,nl,sh,.3)+.25*glossy;return;}   // luz de freio apagada (vidro vermelho)
    if(k==141){col=vec3(1.35,.10,.09)+.25*glossy;return;}     // luz de freio ACESA (emissiva)
    if(k==142)alb=vec3(.30,.62,.58);                        // lataria verde-água do Rafa
    if(k==143)alb=vec3(.93,.75,.20);                        // lataria amarela
    if(k==144)alb=vec3(.55,.55,.62);                        // lataria prata
    if(k==145)alb=vec3(.45,.24,.55);                        // lataria roxa
    if(k==146)alb=vec3(.18,.18,.26);                        // lataria grafite
    if(k==147)alb=vec3(1.,.80,.30);                         // aro dourado (zombador)
    if(k==150){                                             // calçada de pedra com juntas irregulares
        vec2 q=P.xz*vec2(1.6,1.1);q.x+=.5*floor(q.y);
        vec2 f=fract(q),c=floor(q);
        float j=min(min(f.x,1.-f.x)*1.6,min(f.y,1.-f.y)*1.1);
        alb=vec3(.74,.66,.60)*(.85+.25*hash(c))*(.9+.15*strokes(P.xz,2.));
        alb=mix(vec3(.42,.38,.46),alb,smoothstep(.02,.07,j+.03*noise(P.xz*9.)));
        soft=.45;
    }
    if(k==151)alb=vec3(.80,.77,.72)*grime;                  // meio-fio
    if(k==152)alb=vec3(.95,.72,.52)*grime;                  // fachada pêssego
    if(k==153)alb=vec3(.86,.55,.42)*grime;                  // fachada terracota
    if(k==154)alb=vec3(.96,.86,.62)*grime;                  // fachada creme
    if(k==155)alb=vec3(.62,.66,.82)*grime;                  // fachada lavanda
    if(k==156)alb=vec3(.92,.62,.66)*grime;                  // fachada rosada
    if(k==157){alb=vec3(.30,.36,.55);col=cel(alb,nl,sh,.3)+.35*glossy+.10*vec3(1.,.8,.5);return;}  // janela/vitrine
    if(k==158)alb=vec3(.84,.30,.28);                        // toldo vermelho
    col=cel(alb,nl,sh,soft);
    if(k==122||k==123||k==132||k==133||k==134||k==107||(k>=142&&k<=146)){   // pintura automotiva: brilho de verniz + reflexo do céu
        float fr=pow(1.-sat(dot(n,normalize(eye-P))),3.);
        col+=(.45*glossy*sh+.12*fr)*vec3(1.,.93,.85);
    }
    if(stationOn>0.&&pool.z>0.){                            // luz da cobertura acesa: poça quente no pátio e no forro
        vec2 d=abs(P.xz-pool.xy)-pool.zw;
        float f=1.-smoothstep(-1.2,2.4,max(d.x,d.y));
        float floorOrCeiling=smoothstep(.5,.8,abs(n.y));
        col+=alb*vec3(1.2,.84,.44)*stationOn*f*mix(.18,.85,floorOrCeiling);
    }
    if(n.y>.5)col*=1.-vec3(.70,.66,.38)*contact(P);
    col+=.035*grit;
}

void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k<80)return;
    paint0(col,k,P,n,nl,a,grit);
    // a engine aplica depois uma gradação de amanhecer pelo ângulo do sol real: desfaz aqui (a luz é nossa)
    col/=mix(vec3(1.),mix(vec3(.76,.727,.911),vec3(1.16,.914,.724),smoothstep(-.17,.48,nl)),dawn);
}
