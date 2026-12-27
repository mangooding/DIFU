#version 330
in vec3 P,N,base,local;
in float gloss;
in vec4 shade;
out vec4 color;
uniform sampler2D noiseMap;
uniform sampler2DShadow depthMap;
uniform vec3 hue,eye,fire,ice,light,point;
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

 vec3 V=normalize(eye-P);
 vec3 ns=normalize(N);
 if(dot(ns,V)<0.)ns=-ns;
 float t=cue.x;
 float radius=length(P.xz);
 float depth=length(P-eye);
 float court=smoothstep(1.56,8.,radius);
 vec2 p=(local.xy+vec2(.63,.46)*local.z)*(1.-.78*court);
 float rock=float(gloss<-.5 && gloss>-1.5);
 float water=float(gloss<-1.5 && gloss>-2.5);
 float icewall=float(gloss<-3.5 && gloss>-4.5);
 float lining=float(gloss<-6.5);
 if(water>.5)p=P.xz*.21+vec2(.06*t,.014*t);
 if(lining>.5)p=local.xz+.61*local.y;
 vec3 grain=texture(noiseMap,p*.69).rgb-.5;
 float wash=texture(noiseMap,p*.14).r;
 float fine=texture(noiseMap,p*2.8).g-.5;
 float m=gloss<0. ? (.81*water+.64*icewall+.88*lining+.13*rock) : sat(gloss);
 float pit=smoothstep(.27,.42,abs(grain.b))*(.75+.48*grain.r);
 float wear=smoothstep(.63,.96,wash+.37*grain.r+.17*fine);
 m*=1.-.37*wear;
 vec3 n=normalize(ns+(.108+.21*rock+.28*water+.14*icewall)*grain+(.048+.10*pit)*vec3(fine,0.,-fine));
 vec3 ray=point-P;
 float d=length(ray);
 ray/=max(d,.0001);
 float heat=(.9+.10*sin(t*12.)+.086*sin(t*17.))*cue.z/(1.+5.7*d*d);
 float fres=pow(1.-sat(dot(V,n)),3.);
 vec3 paint=base*(.92+.135*wash+(.19+.21*m)*grain.x+.076*fine);
 float ground=1.-smoothstep(.006,.022,P.y);
 paint*=1.-.27*pit-.13*wear;
 paint=mix(paint,vec3(.16,.44,.41),wear*m*.36*float(gloss>.49 && gloss<1.01));
 paint*=1.-.14*court;
 if(ground>.01){
    float contact=min(length(P.xz-step1),length(P.xz-step2));
    paint*=1.-.64*g(5.9*contact)*ground;
    float pat=sin(62.*length(P.xz)+1.1*grain.g);
    paint+=ice*.027*pat*ground;
 }
 float oc=mix(visibility(shade.xyz),1.,smoothstep(.83,1.,max(abs(shade.x),abs(shade.y))));
 float lambert=sat(dot(n,light));
 float rim=sat(dot(n,normalize(vec3(-light.x,.45,-1.))));
 vec3 key=mix(vec3(1.,.87,.7),ice,.16);
 vec3 env=mix(ice,vec3(.69,.76,.89),.57);
 vec3 sun=key*(.19+1.49*oc)*lambert;
 float roll=.5+.5*n.y;
 vec3 diffuse=.086+env*(.14+.29*roll)+sun+fire*(.16+.91*sat(dot(ray,n)))*heat;
 diffuse+=rim*(.54+.47*fres)*ice;
 vec3 F=mix(vec3(.037),max(vec3(.05),paint*paint),m);
 // GGX normal distribution with a Smith visibility term.
 float nh=sat(dot(normalize(light+V),n));
 float rough=clamp(.64-.35*m+.17*wear+.16*grain.g+.08*rock,.21,.89);
 float al=rough*rough,al2=al*al;
 float gg=al2/(3.14159*pow(1.+nh*nh*(al2-1.),2.));
 float vis=.5/max(.05,mix(2.*lambert*sat(dot(n,V)),lambert+sat(dot(n,V)),al));
 float s=min(2.4,gg*vis*lambert)*oc;
 float sp=pow(sat(dot(normalize(ray+V),n)),42.)*heat;
 vec3 rr=reflect(-V,n);
 float reflection=.043+.51*g((rr.y-.14)*8.)+.95*g((rr.y-.8)*4.);
 reflection*=.74+.55*cos(rr.x*12.+rr.z*9.);
 reflection+=.075;
 vec3 spec=F*(key*s*(1.21+2.3*m)+fire*sp*1.9+reflection*(.06+m));
 spec+=pow(rim,3.)*ice*(.045+.19*fres+.21*m);
 spec+=fres*(.09+.20*m)*mix(ice,fire,.36);
 vec3 c=paint*paint*diffuse*(1.-.33*m)+spec;
 c*=1.-.52*court;
 c+=icewall*(.026+.17*fres+.18*wear)*ice;
 if(gloss<-2.5 && gloss>-3.5){
    float lava=texture(noiseMap,.08*P.xz+vec2(.021*t,.002*t)+.036*grain.xy).r;
    c+=vec3(1.,.18,.022)*(.025+.92*pow(lava,3.)+.57*g((lava-.54)*30.));
 }
 if(gloss>1.02)c=paint*paint*(gloss*1.54)+paint*.13;
 if(ground>.05){
    float radius=length(P.xz);
    float wave=cue.y*g((radius-.85-max(t-3.,0.)*1.58)*13.);
    c+=fire*(.072*heat+.66*wave)*ground;
    c+=ice*.019*g((rr.y-.08)*4.)*ground;
 }
 if(P.y<.012){
    c*=.73+.19*wash;
    c*=1.-.67*g(length(P.xz)*1.32);
    c+=fire*.014*g(abs(P.z)*1.63);
 }
 if(P.y<.48){
    float m=texture(noiseMap,P.xz*.23+vec2(.016,-.071)*t).r;
    c+=ice*.107*m*m*(1.-smoothstep(-.3,.48,P.y))*.9;
 }
 // Height-dependent aerial perspective, tied to world space.
 float strata=texture(noiseMap,.026*P.xz+vec2(.005*t,.031*P.y)).r;
 float mist=1.-exp(-max(0.,depth-3.)*(.021+.014*strata));
 vec3 air=hue*hue*.22+vec3(.032,.031,.049);
 c=mix(c,air*(.71+.63*strata),mist*.93);
 c+=hue*.085*strata*strata*exp(-abs(P.y-.12)*.42)*court;
 c+=fire*.035*heat;
 if(lining>.5){
    float k=.28+.37*abs(dot(n,V))+.29*grain.g;
    c=gloss<-7.5 ? paint*1.48 : paint*paint*k+vec3(.23,.093,.024)*pow(fres,.83);
 }
 c=sqrt(max(c,vec3(0.)))*.92;
 color=vec4(c/(1.+.43*max(c-.68,0.)),1.);
}
