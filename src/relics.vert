#version 330
uniform vec2 pin,head;
uniform vec3 moment;
uniform int n,layer;
uniform float intervals;
in vec4 seed;
out vec2 coord;
out vec4 dye;
flat out int shape;
const vec2 ar=vec2(1.77777778,1.);
const float pi=3.1415926;
mat2 turn(float a){float co=cos(a),si=sin(a);return mat2(co,si,-si,co);}
#define S smoothstep
void main(){
 float t=moment.x,u=moment.y,d=moment.z;
 float i=float(gl_InstanceID),r=seed.x,b=seed.y,h=seed.z,z=seed.w;
 float f=float(gl_VertexID/2)/intervals;
 float e=2.*float(gl_VertexID%2)-1.;
 vec2 q=vec2(e,2.*f-1.);
 coord=q;
 vec2 p=pin*ar;
 float age=fract(h+t*(.49+.82*z)),v=r*2.-1.;
 float L=sin(pi*age);
 float a=t*(1.+z)+i;
 float sc=.0017+.0057*z;
 float alpha=L*(.33+.65*b);
 vec3 warm=vec3(1.,.60,.26),ice=vec3(.56,.89,1.);
 vec3 col=warm;
 vec2 s=vec2(sc);
 float ang=a;
 shape=0;
 bool line=(n==1||(n==2&&layer==0)||(n==15&&layer==0)||(n==18&&layer==0));
 if(line){
   shape=1;
   float w=.00046+.001*z;
   float len=.49+r*.69;
   float x=f*len;
   vec2 D=vec2(-1.,0.);
   alpha=.85;
   if(n==1){
     float xx=x*1.15;
     float y=.074*sin(8.*xx-4.4*t+.72*b)+.126*sin(4.*xx-2.4*t+h)+.22*f*f;
     D=vec2(-xx,y*S(.0,.31,xx)+f*(z-.47)*.18);
     col=mix(vec3(.38,.012,.005),vec3(1.,.15,.044),b);
     if(z>.91)col=vec3(1.,.49,.20);
     w*=1.08;
     alpha=S(.0,.13,f)*.81;
   }
   if(n==2){
     float signX=mod(i,2.)*2.-1.;
     float fall=S(.50,.98,u),split=S(.525,.76,u);
     x=f*1.96;
     D=vec2(signX*(x+.12*split*(.6+.8*b)),.006*v-.048*x+.045*x*v);
     D.y+=fall*(.24+.18*b)*exp(-x*4.)+.104*split*sin(10.*x-t*7.+r)*exp(-x*3.);
     w=.00096+.00088*z;
     col=mix(vec3(.66,.015,.009),vec3(1.,.19,.062),r);
     alpha=1.-.78*fall;
   }
   if(n==15){
     D=vec2(f*1.12,sin(f*4.8-1.7*t)*.32+.31)*vec2(1.,S(0.,.40,f));
     D.y+=.18*f*v*sin(8.*f-4.*t)+.09*f;
     col=vec3(1.,.81,.41);w=.00082;alpha=.88;
   }
   if(n==18){
     float power=S(.16,.64,u);
     x=f*(.07+power*(.33+r*.78));
     D=vec2(-x,-.39*x+sin(5.7*x-2.*t)*.12*f+f*(z-.5)*.12);
     w=(.002+.016*b)*sin(pi*f)*power;
     col=mix(vec3(.18,.003,.002),vec3(.95,.046,.006),r);
     alpha=.87*S(.05,.18,u);
   }
   p+=D+vec2(0.,e*w*(1.15-.61*f));
   alpha*=1.-S(.77,1.,f);
 }else if((n==5||n==10)&&layer==0){
   shape=2;
   p+=vec2((n==5?.11*v+.027*sin(6.*age+i):sign(v)*(.035+.112*age)),age*(n==5?-.43:.24));
   s=vec2(.125,.092)*(.34+age*1.14);
   if(n==10)s*=.59;
   col=n==5?vec3(1.,.92,.78):vec3(.9,.8,.7);
   alpha=L*(n==5?.5:.22);
   p+=turn(v+age)*s*q;
 }else if((n==4||n==7||n==9||n==14||n==16)&&layer==0){
   ang=-.2;
   if(n==4||n==7){
     shape=3;
     float glint=S(.19,.54,u)*(1.-S(.6,.85,u));
     p+=n==4?vec2(.14*(u-.5),-.055*(u-.5)):vec2(.19,.21)*(u-.5);
     col=n==4?vec3(1.,.84,.54):ice;
     alpha=glint;
     s=vec2(.284,.109);
   }else if(n==14){
     shape=4;col=vec3(1.,.61,.18);alpha=.42+.085*sin(t*12.);s=vec2(.29);
   }else{
     shape=5;col=n==9?vec3(1.,.78,.32):vec3(1.,.43,.063);
     s=(n==9?vec2(.025,.069):vec2(.131,.146))*(.96+.085*sin(11.*t));
     p.y-=s.y*.64;
     ang=.041*sin(6.*t);alpha=.93;
   }
   p+=turn(ang)*(q*s);
 }else{
   if(n==2){
     age=clamp((u-.522)*4.,0.,1.);p+=vec2(v*.24*age,(.31*age-.21*b)*age);
     s*=.65;alpha=sin(pi*age)*.76;
   }else if(n==3){
     shape=6;
     p+=vec2(-age*(.26+.62*r)+.048*cos(4.*age+i),age*(.14+.45*b)+.061*sin(t*4.+i));
     s=vec2(.0045,.027)*(.42+z);
     ang=a+4.*age;col=vec3(.68+.21*r,.045,.019);alpha=L*.88;
   }else if(n==4||n==7){
     p+=vec2(v*.19*age,(b-.8)*.25*age);s*=.54;
     col=n==4?vec3(1.,.86,.61):ice;alpha*=sin(pi*u);
   }else if(n==6||n==16||n==9){
     p+=vec2(v*.14*age+.038*sin(6.*age+i)*age,-age*(.17+.62*b))*(n==9?.28:1.);
     s*=vec2(.58,1.58);ang=.36*sin(t*2.+i);
     if(n==6&&layer==0){col=vec3(.13,.051,.025);s*=1.7;}
     else col=mix(vec3(1.,.23,.03),vec3(1.,.81,.30),b);
   }else if(n==8||n==11||n==13){
     p+=vec2(v*(.041+.092*age),.052*b+age*age*(.36+.28*b));
     col=n==8?ice:n==13?vec3(1.,.82,.56):mix(vec3(.20,.165,.14),vec3(.62,.58,.49),r);
     s*=n==13?vec2(.4,1.94):vec2(.79,1.38);ang=n==13?.04:a;
     if(n==11&&layer==0)s*=1.94;
   }else if(n==12){
     age=clamp((u-.531-.034*b)*2.23,0.,1.);
     float flight=age*(1.35*age-1.64*(.32+.79*b));
     p+=vec2((.05+.81*age)*v,flight);
     alpha=S(0.,.076,age)*(1.-S(.63,1.,age))*.95;
     ang=age*13.+6.*h;
     col=mix(vec3(.85,.53,.154),vec3(1.,.98,.8),h);
     s*=vec2(.66,1.36);shape=6;
   }else if(n==14){
     float phi=t*2.45+i*3.97;
     p+=vec2((.10+.19*b)*cos(phi),sin(phi*1.74)*.12-.085*r);
     if(layer==1){s*=vec2(1.6,.67);shape=6;col=vec3(.59,.4,.225);ang=phi;}
     else{s*=.44;col=vec3(1.,.81,.49);}
   }else if(n==15||n==17){
     p+=vec2((v*.147+.076*sin(5.*age+i))*age,n==15?-.27*age*b:age*age*.64);
     s*=n==17?.45:.63;
     col=vec3(1.,.88,.58);
   }else if(n==18){
     age=clamp((u-.20-.22*h)*1.93,0.,1.);
     p+=vec2(-age*(.07+.87*z),age*(-.55*b+.41*age));
     col=vec3(.79,.036,.012);alpha=sin(pi*age)*.92;
     s*=vec2(1.8,.78);ang=atan(.55*b-.81*age,.07+.87*z);
   }
   // Perspective scales and accelerates debris approaching the lens.
   float perspective=1./(1.11-.48*z*age);
   p=pin*ar+(p-pin*ar)*perspective+turn(ang)*(q*s)*perspective;
 }
 float mask=S(.015,.13,length(p-head*ar));
 if(n==1)mask=S(.03,.161,length(p-head*ar));
 if(n==1)mask*=S(.02,.15,u);
 if(n==2)mask*=S(.12,.26,length(p-head*ar));
 if(n==10)mask=1.;
 dye=vec4(col,alpha*mask);
 gl_Position=vec4(p/ar*2.-1.,0.,1.);
}
