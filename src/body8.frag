#version 330
// Polychrome carving on a live painting. All surface marks are evaluated
// in the local coordinates of the joint rather than on the camera gate.
in vec3 P,N,base,local,shade;
in float gloss,kind;
in vec4 last;
layout(location=0) out vec4 color;
layout(location=1) out vec2 motion;
uniform sampler2D noiseMap,scenery;
uniform sampler2DShadow shadowMap;
uniform vec3 key,fill,eye,lamp,direction;
uniform vec4 cue;
uniform vec2 invSize;
#define S smoothstep
#define sat(x) clamp(x,0.,1.)
const vec3 LUMA=vec3(.27,.64,.09);
float bell(float x){return exp2(-x*x);}
// Overlapping cloud collars and couched thread, laid out before posing.
// A derivative filter fades details finer than a pixel on the wide shots.
float stitch(vec2 pt) {
    vec2 q=pt*vec2(13.,21.);
    float aa=max(.018,length(fwidth(q))*.37);
    float h=0.;
    for(int i=0;i<2;i++){
        vec2 p=fract(q+.5*float(i))-.5;
        float r=length(p*vec2(1.83,1.15));
        float ridge=abs(abs(r-.385)-.069);
        h=max(h,(1.-S(.011,.015+aa,ridge))*S(-.19,.05,p.y));
    }
    return h*(1.-S(.08,.215,aa));
}
float visible(float nl) {
    vec2 d=vec2(.00049,.00024);
    vec3 q=shade-vec3(0.,0.,.00026+.00051*(1.-nl));
    if(any(greaterThan(abs(q.xy-.5),vec2(.499))))return 1.;
    vec2 w=vec2(d.y,-d.x);
    return .25*(texture(shadowMap,q+vec3(d,0.))+texture(shadowMap,q-vec3(d,0.))
                +texture(shadowMap,q+vec3(w,0.))+texture(shadowMap,q-vec3(w,0.)));
}
void main(){
    vec2 uv=gl_FragCoord.xy*invSize;
    motion=clamp(uv-(last.xy/max(.001,last.w)*.5+.5),vec2(-.12),vec2(.12));
    vec3 v=normalize(eye-P),nn=normalize(N);
    if(dot(nn,v)<0.)nn=-nn;
    float m=sat(gloss);
    float hair=float(kind>1.5&&kind<2.5);
    float vitreous=float(kind>2.5&&kind<3.5);
    float skin=float(kind>.5&&kind<1.5)*(1.-S(.16,.28,gloss));
    vec2 p=local.xy+vec2(.713,.442)*local.z;
    vec3 grain=texture(noiseMap,2.83*p).rgb-.5;
    float patina=texture(noiseMap,p*.43).r;
    float pore=texture(noiseMap,p*7.21).b-.5;
    float filament=texture(noiseMap,vec2(p.x*4.8,p.y*.55)).g-.5;
    float brocade=sin(1130.*p.x+79.*p.y)*sin(947.*p.y+30.*p.x);
    float fibre=mix(grain.g,filament,hair);
    float tooth=mix(.125,.062,skin)*(1.-.9*vitreous);
    vec3 n=normalize(nn+tooth*vec3(fibre+pore,grain.b-.4*fibre,grain.r));
    float w=sat(dot(n,v)),f=pow(1.-w,3.);
    float nl=sat(dot(n,direction)),occ=visible(nl);
    float wrap=sat((dot(n,direction)+.34)/1.34);
    float stain=S(.63,.94,patina+.41*grain.g+.23*grain.r);
    vec3 pigment=base*(.879+.172*patina+.145*grain.r+.095*fibre+.061*pore
                       +.052*brocade*(1.-skin)*(1.-hair)*(1.-m));
    float cloth=(1.-S(.17,.51,m))*(1.-S(.1,.5,kind));
    float embroidery=cloth*stitch(p)*(.47+.51*patina);
    pigment+=mix(vec3(.24,.145,.044),base,.25)*embroidery*.34;
    float strand=hair*(.58*filament+.42*grain.g);
    pigment*=1.+.64*strand;
    pigment*=1.-.095*(1.-skin)*stain;
    m+=.22*embroidery;
    pigment=mix(pigment,vec3(.18,.28,.23),.38*stain*m);
    m*=1.-.41*stain;
    // The painting itself is a low-frequency light probe. Look in the
    // normal direction for indirect light and in the reflection for metals.
    vec3 field=textureLod(scenery,clamp(uv+.19*vec2(n.x,-n.y),.02,.98),6.).rgb;
    vec3 r=reflect(-v,n);
    vec3 refl=textureLod(scenery,vec2(.5)+.46*vec2(r.x,-r.y),3.3+2.9*(1.-m)).rgb;
    vec3 sun=mix(vec3(1.,.91,.785),key,.31);
    vec3 ambient=vec3(.059,.063,.069)+.197*field+fill*(.077+.05*n.y);
    vec3 d=lamp-P;
    float len=length(d);
    vec3 ray=d/max(.001,len);
    float energy=cue.z*(.95+.058*sin(cue.x*9.4)+.036*cos(cue.x*16.1))/(1.+6.7*len*len);
    vec3 diffuse=ambient+sun*(.095+1.31*occ)*mix(nl,wrap,.37+.44*skin)
                 +key*energy*(.095+.92*sat(dot(n,ray)));
    float side=sat(dot(n,normalize(vec3(-direction.x,.48,-.88))));
    diffuse+=fill*side*(.27+.87*f)+vec3(.167,.077,.047)*skin*(.51+.4*side);
    vec3 halfV=normalize(v+direction);
    float h=sat(dot(halfV,n));
    float rough=clamp(.69-.32*m-.17*vitreous+.12*stain+.109*fibre,.27,.82);
    float a4=rough*rough*rough*rough;
    float ggx=a4/(3.14159*pow(1.+h*h*(a4-1.),2.));
    float spec=clamp(ggx*.27*nl/(.4+.6*w)*occ,0.,1.7);
    vec3 specular=mix(vec3(.029),pigment*pigment,m);
    float fire=pow(sat(dot(normalize(ray+v),n)),41.)*energy;
    vec3 c=pigment*pigment*diffuse*(1.-.46*m);
    // The rear light is picked up primarily along the edge facing the
    // centre of the painting, including the dark coat and horned masks.
    float back=sat(dot(n,normalize(vec3(direction.x,.21,-.76))));
    vec3 rim=mix(key,field,.36);
    c+=rim*rim*pow(back,3.)*(.033+.27*f);
    c+=hair*(.07+strand*.12)*pow(side,4.)*mix(key,fill,.48);
    if(cue.w==8.||cue.w==10.||cue.w==12.)c+=skin*mix(fill,key,.46)*(.023+.059*nl);
    c+=specular*(sun*spec+key*fire+refl*refl*(.18+.97*m));
    c+=mix(fill,field,.49)*f*(.031+.11*m+.087*side);
    c+=vec3(.28,.18,.09)*side*side*f*.18*hair;
    if(gloss>1.02)c=pigment*pigment*(gloss*.88)+pigment*.09;
    c*=mix(.54,1.,S(-.03,.26,P.y));
    c=sqrt(max(vec3(0.),c));
    c/=1.+.89*max(c-.67,0.);
    c=mix(vec3(dot(c,LUMA)),c,.885);
    color=vec4(c,1.);
}
