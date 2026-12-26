// O jarro vazio derrubou o rival: salão de pedra do palácio ao fim da tarde, túnel em corte e adega.
// Sol dourado contra sombras roxo-azuladas (nunca preto puro). Materiais próprios 195-218 (ver blender/models.py).
uniform vec3 jarC;      // base do jarro (símbolos, rachaduras e poeira pintados no referencial dele)
uniform float buzz;     // zumbido (anéis de som)
uniform vec3 bowlC;     // centro da água da tigela
uniform float rip;      // anéis na água
uniform float lamps;    // força das lamparinas da muralha (sino)
uniform vec3 feet[16];
uniform int nfeet;
uniform float rainy;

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
float aaLine(float d,float w,vec3 P){float px=pxw(P);return 1.-smoothstep(w,w+px,d);}
// blocos de pedra com juntas (u,v em metros), desgaste nas bordas; devolve albedo
vec3 ashlar(vec2 q,vec2 sz,vec3 base,vec3 joint,vec3 P,float wear){
    vec2 u=q/sz;u.x+=.5*floor(u.y);
    vec2 c=floor(u),f=fract(u);
    float jx=min(f.x,1.-f.x)*sz.x,jy=min(f.y,1.-f.y)*sz.y,j=min(jx,jy);
    vec3 a=base*(.86+.2*hash(c))*(.92+.12*strokes(q,1.1));
    a=mix(a,a*vec3(.86,.82,.92),wear*smoothstep(.06,.0,j-.01*vn(q*14.)));     // quina gasta
    a=mix(a,base*vec3(.82,.78,.86),.3*smoothstep(.5,.8,fbm(q*.35)));          // manchas
    return mix(joint,a,smoothstep(.0,max(.018,pxw(P)),j-.012));
}
vec3 jarPaint(vec3 P,vec3 n){
    vec3 q=P-jarC;float h=q.y;float az=atan(q.z,q.x);
    vec3 a=mix(vec3(.70,.38,.24),vec3(.86,.54,.32),smoothstep(.0,.9,h));       // terracota, mais escura embaixo
    a*=.88+.16*fbm(vec2(az*2.,h*3.));
    a=mix(a,vec3(.58,.40,.34),.35*smoothstep(.55,.8,fbm(vec2(az*3.1,h*5.)+7.)));   // manchas de idade
    // faixa de símbolos geométricos pintados à mão (losangos e zigue-zague), gasta
    float v=(h-.52)/.30;
    if(v>-.12&&v<1.12){
        float u=az*12./6.2832;float fu=fract(u)-.5;
        float dia=abs(fu)*2.+abs(v-.5)*2.;
        float sym=aaLine(abs(dia-.62),.07,P)+step(dia,.22);
        float zig=aaLine(abs(v-(.08+.06*abs(fract(u*2.)*2.-1.))),.022,P)+aaLine(abs(v-(.92-.06*abs(fract(u*2.)*2.-1.))),.022,P);
        float brd=aaLine(abs(v+.06),.02,P)+aaLine(abs(v-1.06),.02,P);
        float m=sat(sym+zig+brd)*(.55+.45*smoothstep(.3,.6,fbm(vec2(az*6.,h*14.))));
        a=mix(a,vec3(.26,.14,.16),m);
    }
    float v2=(h-1.02)/.05;a=mix(a,vec3(.30,.16,.17),aaLine(abs(v2),.5,P)*.8);   // filete no ombro
    // rachaduras finas
    float cr=abs(fbm(vec2(az*1.7,h*2.3)+3.)-.5);
    float crk=aaLine(cr,.010,P)*smoothstep(.55,.7,fbm(vec2(az*.9,h*.8)+11.));
    a=mix(a,vec3(.30,.18,.20),crk*.9);
    // poeira acumulada na borda e nas partes de cima
    float dust=smoothstep(.2,.8,n.y)*(smoothstep(1.25,1.5,h)+.5*smoothstep(.95,1.1,h)*(1.-smoothstep(1.15,1.25,h)));
    a=mix(a,vec3(.92,.84,.72),sat(dust*(.6+.5*fbm(vec2(az*8.,h*20.)))));
    return a;
}
vec3 portrait(vec3 P){                      // retrato do Rival: terno ameixa, faixa dourada, topete escuro, deboche
    vec2 uv=vec2((P.x-18.2)/2.,(P.y+3.7)/2.5);
    vec3 c=mix(vec3(.46,.26,.22),vec3(.62,.38,.28),uv.y)*(.9+.12*strokes(uv*8.,2.));
    vec2 b=(uv-vec2(.5,.02))/vec2(.42,.42);
    if(length(b)<1.&&uv.y<.42){c=vec3(.56,.16,.48);
        if(abs((uv.x-.5)+(uv.y-.2)*.9)<.05)c=vec3(1.,.76,.24);}
    vec2 f=(uv-vec2(.5,.60))/vec2(.21,.17);
    if(length(f)<1.){c=vec3(1.,.86,.76);
        if(length((uv-vec2(.43,.62))/vec2(.018,.026))<1.||length((uv-vec2(.57,.62))/vec2(.018,.026))<1.)c=vec3(.18,.12,.2);
        if(abs(uv.y-(.53+3.*sq(uv.x-.52)))<.007&&abs(uv.x-.52)<.06)c=vec3(.4,.15,.2);
        if(length((uv-vec2(.38,.56))/vec2(.04,.025))<1.||length((uv-vec2(.62,.56))/vec2(.04,.025))<1.)c=mix(c,vec3(1.,.55,.55),.5);}
    vec2 hq=(uv-vec2(.53,.76))/vec2(.24,.09);
    if(length(hq)<1.&&uv.y>.72)c=vec3(.14,.10,.20);
    return c;
}
void paint0(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    bool chr=k<100;
    float sh=sunShadow(P,!chr);
    if(chr)return;
    if(P.y<-.45)sh=max(sh,.5);                        // túnel aberto na frente: luz rebatida, nunca breu
    float dist=length(P-eye);
    vec3 alb=vec3(1.,0.,1.);
    float soft=.4;
    vec3 R=reflect(-normalize(eye-P),n);
    float glossy=pow(sat(dot(R,light)),18.);
    if(k==195){col=unfog(skyC(normalize(P-eye)),dist);return;}
    if(k==200){alb=jarPaint(P,n);soft=.32;}
    if(k==201){float d=sat((jarC.y+1.5-P.y)/.6);alb=mix(vec3(.30,.18,.18),vec3(.13,.09,.14),d);col=alb*mix(1.,.6,d);col=unfog(col,dist);return;}
    if(k==202){vec2 q=abs(n.z)>.5?vec2(P.x,P.y):vec2(P.z,P.y);
        alb=ashlar(q,vec2(1.15,.55),vec3(.90,.74,.60),vec3(.52,.42,.50),P,.8);
        alb*=mix(.80,1.,smoothstep(0.,1.2,P.y));soft=.38;}
    if(k==203){alb=ashlar(P.xz,vec2(1.3,1.3),vec3(.88,.76,.62),vec3(.50,.42,.50),P,.6);soft=.42;}
    if(k==204){vec2 q=abs(n.y)>.5?P.xz:(abs(n.z)>.5?P.xy:P.zy);
        alb=vec3(.94,.86,.74)*(.88+.14*fbm(q*2.3))*(.94+.08*strokes(q,2.));soft=.34;}
    if(k==205){                                       // terra em camadas roxo-azuladas, pedrinhas e raízes pintadas
        float y=P.y+.25*fbm(P.xz*.3)+.15*sin(P.x*.4);
        float L=floor(y*1.1);
        alb=mix(vec3(.50,.36,.40),vec3(.62,.46,.44),hash(vec2(L,2.)))*(.86+.18*fbm(P.xy*1.6+P.zy));
        alb=mix(alb,vec3(.42,.36,.52),.45*smoothstep(-2.,-6.,P.y));
        vec2 g=(abs(n.z)>.5?P.xy:P.zy)*11.;float pb=step(.95,hash(floor(g)))*step(length(fract(g)-.5),.26);
        alb=mix(alb,vec3(.78,.70,.66),pb*.7);
        float rt=aaLine(abs(fbm(vec2(P.x*.8,P.y*2.)+5.)-.5),.012,P)*smoothstep(-1.6,-.7,P.y);
        alb=mix(alb,vec3(.36,.24,.20),rt);
        if(n.y>.6&&P.y>-.1)alb=vec3(.74,.62,.50)*(.88+.16*fbm(P.xz*1.4));   // chão de fora (terra batida)
        soft=.5;}
    if(k==222)k=206;                                  // torrões caindo: mesma terra solta
    if(k==206){alb=vec3(.58,.40,.32)*(.78+.3*vn(P.xz*14.+P.y*9.))*(.9+.14*fbm(P.xz*3.));soft=.55;}
    if(k==112){float g=sin(dot(P,vec3(9.,3.,7.))+3.*fbm(P.xz*3.+P.y*2.));
        alb=mix(vec3(.52,.31,.18),vec3(.76,.52,.30),.5+.5*g)*(.9+.12*hash(floor(P.xz*5.)));soft=.35;}
    if(k==109)alb=vec3(.26,.24,.32);
    if(k==208){vec3 Vd=normalize(eye-P);float fr=pow(1.-sat(abs(dot(n,Vd))),2.);
        col=mix(vec3(.62,.68,.82),vec3(1.2,.92,.70),fr)+.8*pow(sat(dot(R,light)),20.);return;}
    if(k==209){float r=length(P.xz-bowlC.xz);
        float ring=rip*sin(r*48.-tm*14.)*smoothstep(.29,.05,r);
        vec3 nn=normalize(vec3((P.xz-bowlC.xz)/max(r,1e-3)*ring*.35,1.).xzy);
        alb=mix(vec3(.30,.42,.62),vec3(.50,.66,.82),.5+.5*ring);
        col=cel(alb,dot(nn,light),sh,.5)+.7*pow(sat(dot(reflect(-normalize(eye-P),nn),light)),24.);col=unfog(col,dist);return;}
    if(k==210){float f=.8+.2*sin(tm*9.+P.x*7.+P.z*5.);col=vec3(2.2,1.3,.5)*f*(P.z<-15.?mix(1.,1.8,lamps):1.);return;}
    if(k==219){col=vec3(1.5,1.15,.62);return;}        // anel de som/tremor: risco dourado luminoso
    if(k==220){alb=vec3(.86,.74,.58);soft=.6;}         // poeira da boca do jarro
    if(k==221){alb=vec3(.62,.46,.38);soft=.7;}   // rastro da terra caindo
    if(k==212){alb=vec3(.78,.56,.26);col=cel(alb,nl,sh,.3)+.6*glossy*vec3(1.,.8,.5);col=unfog(col,dist);return;}
    if(k==213)alb=vec3(.80,.66,.44)*(.85+.2*step(.5,fract(P.y*9.+P.x*3.)));
    if(k==214)alb=vec3(.62,.16,.50)*(.9+.1*fbm(P.zy*4.));
    if(k==215){alb=portrait(P);soft=.3;}
    if(k==216){alb=vec3(.80,.70,.66)*(.86+.16*fbm(P.xy*.6+P.zy*.6));}
    if(k==217){float s=fbm(P.xz*.06);alb=mix(vec3(.74,.62,.40),vec3(.58,.58,.36),smoothstep(.4,.7,s))*(.9+.12*vn(P.xz*.5));soft=.55;}
    if(k==218){alb=vec3(.80,.66,.52)*(.86+.18*fbm(P.xz*.25));soft=.5;}
    col=cel(alb,nl,sh,soft);
    if(n.y>.5)col*=1.-vec3(.70,.66,.38)*contact(P);
    col+=.03*grit;
    col=unfog(aerial(col,P,dist),dist);
}

void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k<80)return;
    paint0(col,k,P,n,nl,a,grit);
    col/=mix(vec3(1.),mix(vec3(.76,.727,.911),vec3(1.16,.914,.724),smoothstep(-.17,.48,nl)),dawn);
}
