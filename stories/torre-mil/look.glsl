// A torre de mil metros perdeu: praça das maquetes ao fim da tarde (base: Perdeu a perna / Freou sozinho).
// Sol dourado contra sombras roxo-azuladas (nunca preto puro). Materiais próprios: 80-99 personagens 2D, 100+ cenário.
uniform vec3 feet[16];
uniform int nfeet;
uniform float crack, stationOn, rainy;
uniform vec4 pool;
uniform float obraLit;   // altura (m) até onde as faixas de andares da torre em obra estão acesas
uniform vec3 shadeC;    // sombra longa da torre pronta na virada: centro xz + força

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
    vec3 shade=vec3(.56,.46,.68),litc=vec3(1.10,.88,.72);   // nuvens sem estourar (câmera olha para o lado do sol)
    vec3 cl=mix(shade,litc,lit);
    cl+=vec3(1.,.75,.45)*pow(sat(mu),12.)*(1.-smoothstep(.5,.66,dens))*.6;  // borda prateada perto do sol
    c=mix(c,cl,cov);
    // névoa na linha do horizonte
    c=mix(c,vec3(1.05,.80,.64),(1.-smoothstep(0.,.05,h))*.6);
    // sol: disco + halo
    float ang=acos(clamp(mu,-1.,1.));
    c+=vec3(1.7,1.3,.85)*(1.-smoothstep(.022,.026,ang))*(1.-.5*cov)+vec3(.8,.5,.3)*exp(-ang*9.)*.5;
    return c;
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

// tamanho de um pixel no mundo a esta distância (sem derivadas: a look também entra em passadas sem fwidth)
float pxw(vec3 P){return length(P-eye)*.0016;}
float bandAA(float y,float pitch,float w,vec3 P){  // linha horizontal antisserrilhada a cada `pitch`
    float u=y/pitch,f=abs(fract(u)-.5)*2.;          // 1 no meio do andar, 0 na linha
    float px=pxw(P)/pitch*2.;
    float line=1.-smoothstep(w,w+px,1.-f);
    return line*(1.-smoothstep(.25,.6,px));        // longe demais: some no tom médio (sem serrilhado)
}
vec3 glassFacade(vec3 P,vec3 n,vec3 base,vec3 gold,float sh,float pitch,float bold){
    vec3 Vd=normalize(eye-P);
    float fr=pow(1.-sat(abs(dot(n,Vd))),2.);
    vec3 R=reflect(-Vd,n);
    vec3 sky=skyC(vec3(R.x,abs(R.y)*.6+.05,R.z));
    // reflexos pintados: faixas diagonais largas azul/dourado, como pinceladas
    float sweep=fbm(vec2(dot(P.xz,vec2(-n.z,n.x))*.08,P.y*.05))*1.2;
    vec3 c=mix(base,gold,smoothstep(.45,.85,sweep)*.55);
    c=mix(c,sky*.85,.35+.35*fr);
    float l=smoothstep(-.05,.35,dot(n,light))*sh;
    c*=mix(shadowTint()*1.05,vec3(1.18,1.04,.86),.12+.88*l);
    c+=vec3(1.2,.9,.55)*pow(sat(dot(R,light)),14.)*sh*.8;
    // montantes verticais e faixas de andares
    float u=dot(P.xz,vec2(-n.z,n.x))/.42;float fu=abs(fract(u)-.5)*2.;float pu=pxw(P)/.42*2.;
    float mull=(1.-smoothstep(.10,.10+pu,1.-fu))*(1.-smoothstep(.3,.6,pu))*step(abs(n.y),.6);
    float fl=bandAA(P.y,pitch,.10,P);
    float grp=bandAA(P.y,pitch*bold,.16,P);
    vec3 frame=mix(vec3(.80,.82,.90),vec3(1.05,.92,.70),.4)*mix(.55,1.,l);
    c=mix(c,frame,max(mull*.55,max(fl*.35,grp*.8)));
    return c;
}
void paint0(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    bool chr=k<100;
    float sh=sunShadow(P,!chr);
    if(chr)return;
    float dist=length(P-eye);
    vec3 alb=vec3(1.,0.,1.);
    float soft=.4;
    vec3 R=reflect(-normalize(eye-P),n);
    float glossy=pow(sat(dot(R,light)),18.);
    if(k==195){col=unfog(skyC(normalize(P-eye)),dist);return;}             // céu pintado (domo)
    if(k==170){col=unfog(aerial(glassFacade(P,n,vec3(.34,.48,.74),vec3(1.05,.78,.42),sh,.128,10.),P,dist),dist);return;}  // torre pronta: 163 andares
    if(k==174){                                                         // torre em obra: vidro esverdeado + faixas que acendem
        vec3 c=glassFacade(P,n,vec3(.22,.42,.52),vec3(.95,.76,.48),sh,.135,10.);
        float grp=bandAA(P.y,1.35,.18,P);
        float on=1.-smoothstep(obraLit-.3,obraLit,P.y);
        c=mix(c,vec3(1.9,1.45,.80),grp*on*.9);
        col=unfog(aerial(c,P,dist),dist);return;
    }
    if(k==171){alb=vec3(.86,.88,.94);col=cel(alb,nl,sh,.3)+.55*glossy*vec3(1.,.85,.6);col=unfog(aerial(col,P,dist),dist);return;}  // metal claro da ponta
    if(k==172){alb=vec3(.86,.82,.76)*(.9+.12*fbm(P.xy*1.3+P.zy*1.1))*(.95+.08*hash(vec2(floor(P.y*2.2),3.1)));soft=.35;}  // concreto claro (pintado)
    if(k==173)alb=vec3(.34,.30,.40);                                    // borda de laje: tinta escura
    if(k==176){                                                          // pedra clara das bases: blocos com juntas
        vec2 q=vec2(atan(P.z,P.x)*4.,P.y*4.);q.x+=.5*floor(q.y);
        vec2 f=fract(q);float j=min(min(f.x,1.-f.x),min(f.y,1.-f.y));
        alb=vec3(.92,.84,.72)*(.88+.18*hash(floor(q)))*(.92+.1*fbm(P.xz*2.+P.y));
        if(n.y>.5)alb=vec3(.90,.83,.72)*(.9+.12*fbm(P.xz*1.4));
        else alb=mix(vec3(.62,.54,.58),alb,smoothstep(.0,.08,j));soft=.35;}
    if(k==177){alb=vec3(.96,.80,.62)*(.9+.1*fbm(P.xy*.9+P.zy*.9))*mix(.82,1.,smoothstep(0.,.8,P.y));soft=.35;}   // parede de reboco
    if(k==150){                                                          // praça: pedra portuguesa pintada, juntas e desgaste
        vec2 q=P.xz*vec2(.9,.75);q.x+=.5*floor(q.y);
        vec2 f=fract(q),c=floor(q);
        float j=min(min(f.x,1.-f.x)*1.4,min(f.y,1.-f.y));
        alb=vec3(.86,.76,.64)*(.86+.2*hash(c))*(.9+.14*strokes(P.xz,1.6));
        alb=mix(alb,vec3(.76,.64,.56),.35*smoothstep(.55,.75,fbm(P.xz*.12)));         // manchas de desgaste
        float wave=smoothstep(.0,.6,abs(sin(P.x*.18+sin(P.z*.11)*2.)));                  // ondas de pedra escura (calçadão)
        alb=mix(vec3(.46,.40,.52)*(.9+.2*hash(c)),alb,smoothstep(.12,.2,wave));
        alb=mix(vec3(.52,.46,.56),alb,smoothstep(.02,.08,j+.03*vn(P.xz*9.)));
        soft=.45;
    }
    if(k==100){                                                          // gramado em volta (dourado, verde não domina)
        float s=fbm(P.xz*.4);
        alb=mix(vec3(.64,.60,.30),vec3(.48,.54,.28),smoothstep(.35,.7,s));
        alb*=.88+.2*vn(P.xz*3.1);soft=.5;
    }
    if(k==116){alb=mix(vec3(.36,.44,.24),vec3(.62,.58,.28),fbm(P.xy*.6+P.zx*.4));soft=.5;}   // copa de árvore
    if(k==117)alb=vec3(.42,.28,.22);
    if(k==118){                                                          // fundo 2D distante: cidade e morros pintados, desfocados
        alb=mix(vec3(.52,.44,.66),vec3(.80,.58,.58),sat(P.y*.012+.05));
        alb*=.92+.12*fbm(P.xy*.03);
        col=unfog(aerial(alb,P,dist*.8),dist);return;
    }
    if(k==112){                                                          // madeira com veios
        float g=sin(dot(P,vec3(9.,3.,7.))+3.*fbm(P.xz*3.+P.y*2.));
        alb=mix(vec3(.52,.31,.18),vec3(.76,.52,.30),.5+.5*g)*(.9+.12*hash(floor(P.xz*5.)));soft=.35;}
    if(k==113)alb=vec3(.98,.72,.16);                                     // amarelo do pórtico
    if(k==109)alb=vec3(.24,.22,.30);                                     // metal escuro
    if(k==108){alb=vec3(.82,.84,.88);col=cel(alb,nl,sh,.3)+.4*glossy;return;}
    if(k==119)alb=vec3(.98,.42,.16);                                     // manopla laranja
    if(k==121)alb=vec3(.98,.96,.90)*(.96+.05*vn(P.xy*30.));              // papel
    if(k==175)alb=vec3(.30,.30,.38);                                     // traço de lápis
    if(k==178){col=vec3(.55,1.45,2.0);return;}                           // contorno tracejado projetado (luz ciano, lê contra o céu quente)
    if(k==179){col=vec3(1.7,.55,.28);return;}                            // linha marcadora de altura
    if(k==180)alb=vec3(.95,.86,.30);                                     // fita métrica
    col=cel(alb,nl,sh,soft);
    if(shadeC.z>0.){                                                     // sombra longa da torre pronta na virada
        float d=length(P.xz-shadeC.xy);
        col*=mix(vec3(1.),shadowTint()*1.25,shadeC.z*(1.-smoothstep(2.5,6.,d)));
    }
    if(n.y>.5)col*=1.-vec3(.70,.66,.38)*contact(P);
    col+=.03*grit;
    col=unfog(aerial(col,P,dist),dist);
}

void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k<80)return;
    paint0(col,k,P,n,nl,a,grit);
    col/=mix(vec3(1.),mix(vec3(.76,.727,.911),vec3(1.16,.914,.724),smoothstep(-.17,.48,nl)),dawn);
}
