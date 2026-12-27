#version 330
uniform sampler2D field;
uniform vec3 moment;
in vec2 coord;
in vec4 dye;
flat in int shape;
out vec4 color;
#define S smoothstep
void main(){
 vec2 p=coord;
 float t=moment.x,r=length(p);
 vec3 col=dye.rgb;
 float a=dye.a;
 if(shape==0)a*=exp2(-4.3*r*r)*(1.-S(.82,1.,r));
 if(shape==1)a*=1.-S(.31,1.,abs(p.x));
 if(shape==2||shape==5){
   vec2 q=gl_FragCoord.xy*vec2(.0013,.0019)+vec2(.039,.15)*t;
   float mist=texture(field,q).x*.68+.32*texture(field,2.74*q-vec2(.09,0.)*t).y;
   if(shape==2)a*=S(.16,.85,mist)*(1.-S(.05,1.,r));
   else{
     p.x+=(.4-.5*p.y)*(mist-.49);
     float flame=length(p*vec2(1.3-.49*p.y,.86));
     a*=S(.02,.15,1.-abs(p.y))*(1.-S(.29,1.05,flame+.23-.71*mist));
     col*=.88+.39*mist;
   }
 }
 if(shape==3)a*=min(1.,exp2(-4.*abs(p.x)-50.*abs(p.y))+.77*exp2(-21.*r*r)+exp2(-71.*abs(p.x)-9.*abs(p.y)));
 if(shape==4)a*=exp2(-5.4*r*r);
 if(shape==6)a*=1.-S(.45,1.,r);
 color=vec4(col,a);
}
