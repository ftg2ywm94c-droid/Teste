// Perdeu a perna e voltou aos tubarões: visual pintado à mão (base: Freou sozinho / Pagou caro).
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


// ---- ruído suave próprio (o "field" da engine é serrilhado em escalas grandes)
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.7;a*=.5;}return s/.97;}
// céu de fim de tarde pintado: degradê pêssego->rosa->lavanda, cúmulos iluminados pelo sol, cirros, disco do sol
vec3 skyC(vec3 d){
    vec3 L=normalize(light);
    float h=max(d.y,0.),mu=dot(d,L);
    vec3 hor=vec3(1.06,.78,.52),mid=vec3(.92,.62,.62),zen=vec3(.30,.42,.80);
    vec3 c=mix(hor,mid,smoothstep(0.,.22,h));c=mix(c,zen,smoothstep(.16,.75,h));
    c=mix(c,vec3(1.18,.84,.52),.55*pow(sat(mu),6.)*(1.-smoothstep(0.,.5,h)));   // brilho quente em volta do sol
    vec2 p=d.xz/(h+.10);
    // cirros altos: fiapos alongados
    float ci=fbm(p*vec2(.35,1.6)+vec2(tm*.01,0.));
    c=mix(c,mix(vec3(1.05,.78,.70),vec3(1.2,.95,.75),sat(mu)),.35*smoothstep(.55,.8,ci)*smoothstep(.12,.35,h));
    // cúmulos: densidade + luz por deslocamento em direção ao sol
    vec2 q=p*.32+vec2(tm*.006,0.);
    float w=fbm(q*.7);
    float dens=fbm(q+1.3*w);
    float cov=smoothstep(.50,.56,dens)*smoothstep(.015,.07,h)*(1.-smoothstep(.5,.85,h));
    float lit=sat((dens-fbm(q+1.3*w+normalize(L.xz+1e-4)*.22))*9.+.45);
    vec3 shade=vec3(.56,.46,.68),litc=vec3(1.32,1.02,.76);
    vec3 cl=mix(shade,litc,lit);
    cl+=vec3(1.,.75,.45)*pow(sat(mu),12.)*(1.-smoothstep(.5,.66,dens))*1.4;  // borda prateada perto do sol
    c=mix(c,cl,cov);
    // névoa na linha do horizonte
    c=mix(c,vec3(1.05,.80,.64),(1.-smoothstep(0.,.05,h))*.6);
    // sol: disco + halo
    float ang=acos(clamp(mu,-1.,1.));
    c+=vec3(1.7,1.3,.85)*(1.-smoothstep(.022,.026,ang))*(1.-.5*cov)+vec3(.8,.5,.3)*exp(-ang*9.)*.5;
    return c;
}
// copas de árvore: células arredondadas (relevo falso para a luz)
float crownsF(vec2 p){
    vec2 c=floor(p),f=fract(p);float d=8.;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        vec2 g=vec2(i,j),o=.5+.4*vec2(hash(c+g)-.5,hash(c+g+9.1)-.5)*2.;
        d=min(d,length(g+o-f)*(.8+.4*hash(c+g+4.)));}
    return sqrt(sat(1.-d*d));
}
// perspectiva aérea própria (puxa para a cor do céu na mesma direção)
vec3 aerial(vec3 c,vec3 P,float dist){
    vec3 d=normalize(P-eye);d.y=max(d.y,0.)*.3+.01;
    float f=1.-exp(-max(0.,dist-30.)*.0019);
    vec3 hz=mix(skyC(normalize(d)),vec3(.64,.62,.88),.45*smoothstep(80.,400.,dist));  // longe: azul-lavanda
    return mix(c,hz,f);
}
// desfaz a neblina fixa da engine (cor azulada fria) para o que é pintado aqui
vec3 unfog(vec3 c,float dist){
    float f=1.-exp(-mix(.0068,.00153,wide)*max(0.,dist-6.));
    vec3 haze=mix(air,vec3(1.,.745,.671),dawn*.69);
    return (c-haze*f)/max(1.-f,2e-4);
}
// normal das ondas: ondulações direcionais + marolinhas
vec3 waveN(vec3 P,float dist){
    float fade=exp(-dist*.012);
    vec2 g=vec2(0.);
    vec2 d1=vec2(.2,1.),d2=vec2(-.6,.8),d3=vec2(.9,.4);
    g+=d1*cos(dot(P.xz,d1)*.55+tm*1.4)*.10;
    g+=d2*cos(dot(P.xz,d2)*1.1-tm*1.9)*.06;
    g+=d3*cos(dot(P.xz,d3)*2.3+tm*2.6)*.04*fade;
    float e=.15;
    float r0=vn(P.xz*1.3+tm*.3);
    g+=vec2(vn(P.xz*1.3+vec2(e,0.)+tm*.3)-r0,vn(P.xz*1.3+vec2(0.,e)+tm*.3)-r0)/e*.12*fade;
    return normalize(vec3(-g.x,1.,-g.y));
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
    if(k==170){                                             // pele do tubarão: dorso cinza-azulado fosco, barriga clara
        float edge=smoothstep(-.42,.02,n.y+.12*(noise(P.xz*1.7+P.y*2.)-.5));
        alb=mix(vec3(.93,.92,.90),vec3(.42,.50,.62)*(.9+.2*strokes(P.xz+P.y,1.6)),edge);soft=.6;}
    if(k==171){col=vec3(.06,.07,.13)+.2*glossy;return;}     // olho escuro
    if(k==172){col=vec3(1.3);return;}                       // brilho do olho
    if(k==173)alb=vec3(.20,.22,.32);                        // lábio e brânquias
    if(k==174)alb=vec3(.88,.86,.80);                        // dentes só sugeridos
    if(k==180)alb=vec3(.98,.94,.84);                        // prancha creme
    if(k==181)alb=vec3(.30,.30,.38)*(.8+.4*hash(floor(P.xz*70.)));   // antiderrapante áspera
    if(k==182)alb=vec3(.98,.42,.34);                        // listras coral
    if(k==183)alb=vec3(.20,.42,.62);                        // quilhas
    if(k==185){alb=vec3(1.,.74,.22);col=cel(alb,nl,sh,.4)+.55*glossy*vec3(1.,.85,.5);return;}   // ouro do troféu
    if(k==186)alb=vec3(.22,.18,.26);                        // base escura
    if(k==184)alb=vec3(.16,.50,.82);                        // bodyboard azul
    if(k==203){                                             // ladrilho do piso / calçada
        vec2 q=fract(P.xz*.9);float j=min(min(q.x,1.-q.x),min(q.y,1.-q.y));
        alb=vec3(.86,.84,.80)*(.92+.1*hash(floor(P.xz*.9)));alb=mix(vec3(.62,.62,.66),alb,smoothstep(.0,.04,j));soft=.4;}
    if(k==204)alb=vec3(.74,.88,.82)*(.94+.08*fbm(P.xy*.5+P.zy*.5));   // parede verde-clara do quarto
    if(k==205)alb=vec3(.97,.95,.92)*(.9+.1*fbm(P.xy*.3+P.zy*.3))*mix(.82,1.,smoothstep(0.,1.5,P.y-2.2));   // reboco branco
    if(k==206)alb=vec3(.92,.90,.86);                        // caixilho/rodapé
    if(k==207){alb=vec3(.72,.74,.80);col=cel(alb,nl,sh,.3)+.45*glossy;return;}   // metal escovado
    if(k==208)alb=vec3(.95,.96,.98);                        // lençol
    if(k==209)alb=vec3(.50,.70,.90)*(.92+.1*sin(P.x*6.+P.z*2.));   // cobertor azul com trama
    if(k==210)alb=mix(vec3(.55,.36,.22),vec3(.72,.52,.32),.5+.5*sin(P.x*7.+3.*fbm(P.xz*2.)))*(.9+.15*hash(floor(P.xz*3.)));  // madeira
    if(k==211)alb=vec3(.20,.62,.30);                        // mangueira verde
    if(k==212)alb=vec3(.22,.48,.86);                        // balde azul
    if(k==213){col=vec3(.80,.92,1.05)+.4*glossy;return;}    // gota/jato d'água
    if(k==214)alb=vec3(.88,.16,.18);                        // vermelho (cruz, registro)
    if(k==215)alb=vec3(.90,.94,.98);                        // bolsa de soro / copo
    if(k==195){col=unfog(skyC(normalize(P-eye)),length(P-eye));return;}         // céu pintado (domo)
    vec3 Vd=normalize(eye-P);
    float dist=length(P-eye);
    if(k==191||k==194){                                     // mar: reflexo do céu + cor da profundidade + brilho do sol
        vec3 wn=waveN(P,dist);
        float nv2=sat(dot(wn,Vd));
        float fr=.03+.97*pow(1.-nv2,5.);
        vec3 rr=reflect(-Vd,wn);rr.y=abs(rr.y);vec3 refl=skyC(rr);
        float off=sat(-P.z/60.);
        vec3 deep=mix(vec3(.10,.44,.50),vec3(.06,.20,.36),off);
        deep*=mix(vec3(.62,.66,.98),vec3(1.12,1.0,.86),.5+.5*nl);      // sombra lilás, luz dourada
        float sss=pow(sat(1.-abs(wn.y))*sat(dot(-Vd,light)*.5+.5),2.);  // crista translúcida contra o sol
        col=mix(deep+vec3(.05,.35,.30)*sss,refl,fr);
        float g=pow(sat(dot(reflect(-Vd,wn),light)),420.);
        float tw=step(.82,vn(P.xz*3.1+vec2(tm*1.7,-tm*1.3)));          // cintilação do brilho
        col+=vec3(1.9,1.5,1.05)*(g*14.*(.35+.65*tw)+pow(sat(dot(reflect(-Vd,wn),light)),40.)*.25);
        // cristas de onda chegando na praia: espuma quebrada que avança e some
        float zc=-P.z;
        float ph=zc*.23+tm*.55+.9*vn(P.xz*.05);
        float crest=smoothstep(.86,.97,sin(ph*6.2832*.5)*.5+.5)*smoothstep(42.,6.,zc)*smoothstep(-.5,2.,zc);
        float lace=smoothstep(.45,.8,fbm(P.xz*vec2(.9,2.2)+vec2(0.,tm*.4)));
        col=mix(col,vec3(1.08,1.02,.96)*mix(.78,1.,.5+.5*nl),crest*lace*.9);
        col=aerial(col,P,dist);
        col=unfog(col,dist);
        return;
    }
    if(k==190){                                             // areia: seca, úmida perto da água, fundo raso submerso
        float d=-P.y+.06*sin(.4*P.x+.2*P.z);               // profundidade sob a água (nível médio 0)
        vec2 q=P.xz;
        float warp=fbm(q*.08);
        float rip=sin(dot(q,vec2(.42,.91))*5.2+warp*9.);    // marcas de vento
        float grain=hash(floor(q*95.))-.5, grain2=hash(floor(q*31.)+7.)-.5;
        vec3 dry=vec3(.94,.84,.70)*(.9+.14*fbm(q*.35));
        dry=mix(dry,vec3(1.,.92,.76),.25*smoothstep(.55,.8,fbm(q*.12+3.)));
        vec3 wetc=vec3(.66,.52,.42);
        float wet=1.-smoothstep(.12,.62,P.y+.12*(vn(q*.4)-.5));
        alb=mix(dry,wetc,wet);
        alb*=1.+.05*rip*(1.-wet)*(.5+.5*nl)+.10*grain+.06*grain2;
        // conchinhas e cascalho espalhados
        vec2 cc=floor(q*1.7);vec2 cf=fract(q*1.7)-.5-.3*(vec2(hash(cc),hash(cc+3.1))-.5);
        float shell=step(.93,hash(cc+11.))*(1.-smoothstep(.05,.09,length(cf*vec2(1.,1.6))));
        alb=mix(alb,mix(vec3(1.,.93,.88),vec3(.55,.45,.48),step(.5,hash(cc+5.))),shell*(1.-wet));
        // fio de espuma seca deixado pela última onda
        float swash=smoothstep(.06,0.,abs(P.y-.16-.05*sin(P.x*.3+tm*.2)-.03*vn(q*2.)))*(.5+.5*vn(q*3.));
        alb=mix(alb,vec3(1.,.98,.94),.7*swash);
        if(d>0.){                                           // fundo submerso: turquesa no raso, azul no fundo, cáusticas
            vec3 under=mix(vec3(.30,.62,.60),vec3(.08,.28,.40),smoothstep(.2,2.6,d));
            alb=mix(alb,under,smoothstep(0.,.5,d));
            float ca=pow(1.-abs(2.*vn(q*.7+vec2(tm*.25,tm*.18))-1.),7.)+pow(1.-abs(2.*vn(q*1.1-vec2(tm*.2,-tm*.31))-1.),9.);
            col=cel(alb,nl,sh,.5)+vec3(.7,.95,.85)*ca*.35*exp(-d*.6);
        } else {
            col=cel(alb,nl,sh,.5);
            float sheen=pow(sat(dot(reflect(-Vd,n),light)),25.)*wet;  // areia molhada espelha o sol
            col+=vec3(1.2,.95,.7)*sheen*.6+skyC(reflect(-Vd,n))*wet*.12;
        }
        if(n.y>.5)col*=1.-vec3(.70,.66,.38)*contact(P);
        col=aerial(col,P,dist);col=unfog(col,dist);
        return;
    }
    if(k==192){alb=vec3(1.)*(.92+.1*noise(P.xz*4.+tm));soft=.8;}   // espuma pintada
    if(k==193){                                             // pedra de costão: granito, líquen, base molhada escura
        vec3 Qp=P*.9;
        alb=vec3(.58,.54,.56)*(.78+.3*fbm(Qp.xz+Qp.y*1.3));
        alb=mix(alb,vec3(.70,.62,.48),.35*smoothstep(.5,.75,fbm(Qp.xy*1.6+Qp.zy)));
        float lichen=smoothstep(.66,.72,fbm(P.xz*2.3+P.y*1.1))*sat(n.y);
        alb=mix(alb,vec3(.82,.72,.38),.6*lichen);
        float wetb=1.-smoothstep(.1,.9,P.y+.2*vn(P.xz*3.));
        alb=mix(alb,vec3(.20,.20,.26),.75*wetb);
        alb+=.05*(hash(floor(P.xz*40.+P.y*31.))-.5);
        col=cel(alb,nl,sh,.35)+.25*wetb*pow(sat(dot(reflect(-Vd,n),light)),20.);
        col=aerial(col,P,dist);col=unfog(col,dist);
        return;
    }
    if(k==196){                                             // promontório: mata atlântica fechada, falésia de rocha só no pé
        float hgt=P.y;
        float steep=1.-smoothstep(.18,.42,n.y+.2*(fbm(P.xz*.12)-.5));
        float rockAmt=steep*(1.-smoothstep(5.,13.,hgt+4.*fbm(P.xz*.1)));
        vec2 cq=vec2(P.x+.6*P.z,P.y*1.2+.5*P.z)*.5;
        float canopy=fbm(cq*.35);
        float crowns=crownsF(vec2(P.x+.5*P.z,P.y*1.3)*.28)*.7+.3*crownsF(vec2(P.z-.4*P.x,P.y*1.3)*.6);   // copas redondas
        vec3 forest=mix(vec3(.12,.24,.15),vec3(.36,.50,.22),smoothstep(.3,.75,canopy));
        forest=mix(forest,vec3(.62,.58,.26),.22*smoothstep(.6,.8,fbm(P.xz*.06+5.)));   // ipês/árvores secas
        forest=mix(forest,vec3(.82,.48,.62),.25*step(.94,hash(floor(cq*3.))));          // flores (quaresmeira)
        vec3 rock=vec3(.54,.49,.48)*(.75+.35*fbm(vec2(P.x+P.z,P.y*3.)*.3));
        rock=mix(rock,vec3(.34,.30,.35),.45*smoothstep(.4,.6,sin(P.y*1.7+fbm(P.xz*.2)*3.)));
        alb=mix(forest,rock,rockAmt);
        alb=mix(alb,vec3(.20,.19,.24),1.-smoothstep(.3,2.0,hgt));     // faixa molhada no pé
        float shadeN=nl+(1.-rockAmt)*(.6*crowns-.3);
        col=cel(alb,shadeN,sh,.4);
        col=aerial(col,P,dist);col=unfog(col,dist);
        return;
    }
    if(k==197){                                             // serra distante coberta de mata: verde-azulada, sombra lilás
        float ridge=smoothstep(.0,.6,nl);
        float f=fbm(P.xz*.035+P.y*.04);
        float bump=fbm(vec2(P.x*.9+P.z*.9,P.y*1.4)*.08);          // copas em massa (luz pincelada)
        vec3 shd=mix(vec3(.17,.24,.30),vec3(.22,.30,.28),f);
        vec3 lit=mix(vec3(.36,.46,.28),vec3(.62,.58,.34),f);
        alb=mix(shd,lit,sat(ridge+.35*(bump-.5)));
        col=aerial(alb,P,dist*.9);col=unfog(col,dist);
        return;
    }
    if(k==198){                                             // capim de restinga
        alb=mix(vec3(.46,.52,.24),vec3(.86,.76,.42),vn(P.xz*.6))*(.85+.3*hash(floor(P.xz*7.)));
        col=cel(alb,abs(nl),sh,.6);
        col=aerial(col,P,dist);col=unfog(col,dist);
        return;
    }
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
