#version 330
in vec3 P,N,base,local;
in float gloss;
in vec4 shade;
out vec4 color;
uniform sampler2D noiseMap;
uniform sampler2DShadow depthMap;
uniform vec3 eye,fire,ice,light,point;
uniform vec4 cue; // time, impulse, torch, layer
uniform vec2 step1,step2;
float sat(float x){return clamp(x,0.,1.);}
float g(float x){return exp2(-x*x);}
float visibility(vec3 p){
 if(any(greaterThan(abs(p.xy),vec2(.997))))return 1.;
 p=.5+p*.5;
 p.z-=.00041;
 vec2 f=vec2(.00061,.00024);
 vec2 j=vec2(f.y,-f.x);
 return .25*(texture(depthMap,p+vec3(f,0.))+texture(depthMap,p-vec3(f,0.))+texture(depthMap,p+vec3(j,0.))+texture(depthMap,p-vec3(j,0.)));
}
void main(){
 if(P.y>.015&&dot(P.xz,normalize(eye.xz))>1.22)discard;
 vec3 V=normalize(eye-P);
 vec3 ns=normalize(N);
 if(dot(ns,V)<0.)ns=-ns;
 float t=cue.x;
 vec2 p=local.xy+vec2(.63,.46)*local.z;
 vec3 grain=texture(noiseMap,p*.69).rgb-.5;
 float wash=texture(noiseMap,p*.14).r;
 float fine=texture(noiseMap,p*2.8).g-.5;
 float m=sat(gloss);
 vec3 n=normalize(ns+.087*grain+.047*vec3(fine,0.,-fine));
 vec3 ray=point-P;
 float d=length(ray);
 ray/=max(d,.0001);
 float heat=(.9+.10*sin(t*12.)+.086*sin(t*17.))*cue.z/(1.+5.7*d*d);
 float fres=pow(1.-sat(dot(V,n)),3.);
 vec3 paint=base*(.92+.135*wash+(.19+.21*m)*grain.x+.076*fine);
 float ground=1.-smoothstep(-.01,.012,P.y);
 if(ground>.01){
    float contact=min(length(P.xz-step1),length(P.xz-step2));
    paint*=1.-.64*g(5.9*contact)*ground;
    float pat=sin(62.*length(P.xz)+1.1*grain.g);
    paint+=ice*.027*pat*ground;
 }
 float oc=visibility(shade.xyz);
 float lambert=sat(dot(n,light));
 float rim=sat(dot(n,normalize(vec3(-light.x,.45,-1.))));
 vec3 key=mix(vec3(1.,.87,.7),ice,.16);
 vec3 env=mix(ice,vec3(.69,.76,.89),.57);
 vec3 sun=key*(.19+1.49*oc)*lambert;
 float roll=.5+.5*n.y;
 vec3 diffuse=.086+env*(.14+.29*roll)+sun+fire*(.16+.91*sat(dot(ray,n)))*heat;
 diffuse+=rim*(.54+.47*fres)*ice;
 vec3 F=mix(vec3(.037),max(vec3(.05),paint*paint),m);
 float s=pow(sat(dot(normalize(light+V),n)),mix(28.,92.,m))*oc;
 float sp=pow(sat(dot(normalize(ray+V),n)),42.)*heat;
 vec3 rr=reflect(-V,n);
 float reflection=.12+.69*g((rr.y-.14)*6.)+1.52*g((rr.y-.8)*4.);
 vec3 spec=F*(key*s*(1.21+2.3*m)+fire*sp*1.9+reflection*(.06+m));
 spec+=pow(rim,3.)*ice*(.045+.19*fres+.21*m);
 spec+=fres*(.09+.20*m)*mix(ice,fire,.36);
 vec3 c=paint*paint*diffuse*(1.-.33*m)+spec;
 if(gloss>1.02)c=paint*paint*(gloss*1.54)+paint*.13;
 if(ground>.05){
    float radius=length(P.xz);
    float wave=cue.y*g((radius-.85-max(t-3.,0.)*1.58)*13.);
    c+=fire*(.072*heat+.66*wave)*ground;
    c+=ice*.019*g((rr.y-.08)*4.)*ground;
 }
 float depth=length(P-eye);
 if(P.y<.012){
    c*=.67+.17*wash;
    c*=1.-.67*g(length(P.xz)*1.32);
    c+=fire*.014*g(abs(P.z)*1.63);
 }
 if(P.y<.48){
    float m=texture(noiseMap,P.xz*.23+vec2(.016,-.071)*t).r;
    c+=ice*.107*m*m*(1.-smoothstep(-.3,.48,P.y))*.9;
 }
 float mist=1.-exp(-max(0.,depth-3.)*.095);
 c=mix(c,env*vec3(.123,.134,.148),mist);
 if(P.y<.20) {
   float r=length(P.xz);
   float low=texture(noiseMap,P.xz*.13+vec2(-.024,.015)*t).r;
   c=mix(c,(env*.126+fire*.037)*(.4+low),smoothstep(2.1,6.5,r)*.89);
   c+=mix(fire,ice,.72)*.079*low*low*smoothstep(.44,1.9,r);
 }
 c+=fire*.035*heat;
 c=sqrt(max(c,vec3(0.)))*.92;
 color=vec4(c/(1.+.43*max(c-.68,0.)),1.);
}
