#version 330
in vec2 tex,move;
in vec3 proj;
in float skull;
out vec4 color;
uniform sampler2D actor,noiseMap;
uniform vec4 cue; // seconds, progress, width, flash
uniform vec3 key, fill;
uniform vec2 track;
uniform vec4 eyes;
uniform float side;
uniform int layer;
#define S smoothstep
float bell(float x){return exp2(-x*x);}
void main(){
  vec2 pos=proj.xy/vec2(1.77777778,1.);
  float t=cue.x,u=cue.y;
  vec2 p=tex*vec2(320.,480.);
  vec2 d=tex;
  float closing=bell((t-(.51+.175*mod(float(layer),5.)))/.079);
  // Skin pulled over the eye; leave a darker crease at full closure.
  float lid=0.;
  if(eyes.x>0.){
    vec2 e=length(p-eyes.xy)<length(p-eyes.zw)?eyes.xy:eyes.zw;
    vec2 b=p-e;
    float w=(1.-S(4.,11.,abs(b.x)))*closing;
    d.y-=w*4.9/480.*bell(b.y/5.2);
    lid=w*bell((b.y-1.65)/.67);
  }
  vec2 dx=dFdx(d),dy=dFdy(d);
  vec3 norm=normalize(cross(dFdx(proj),dFdy(proj)));
  vec2 speed=move*cue.z*vec2(.245,.1378125);
  vec2 shutter=dx*speed.x+dy*speed.y;
  vec4 al=texture(actor,d);
  // Velocity blur in local mesh tangents, leaving still areas detailed.
  if(dot(speed,speed)>.52){
    al=al*.44+.28*(textureGrad(actor,d+shutter,dx,dy)+textureGrad(actor,d-shutter,dx,dy));
  }
  float a=S(.013,.962,al.a);
  if(layer==5&&p.x<135.)a*=1.-smoothstep(243.,250.,p.y)*(1.-smoothstep(258.,264.,p.y));
  if(layer==1)a*=S(-.03,.12,u-.024*sin(pos.y*8.)+.025*(pos.x-.5));
  if(a<.003)discard;
  vec3 col=al.rgb;
  float light=dot(col,vec3(.27,.64,.09));
  float noise=texture(noiseMap,vec2(1.27,.91)*pos+vec2(.062*t,-.069*t)).r;
  float g=texture(noiseMap,gl_FragCoord.xy/1024.+fract(vec2(5.76,11.28)*t)).b-.5;
  float wrap=clamp(.33-.72*side*norm.x-.32*norm.y,0.,1.);
  float edge=1.-S(.06,.96,norm.z);
  float sweep=bell((pos.x*side+.32*pos.y-(.5*side-.38+.99*u))/.093);
  float pulse=.35+.32*sin(t*4.+6.*noise)+.23*sin(t*8.1);
  col*=vec3(.849,.858,.88)+key*(.12+.13*wrap)+skull*.076;
  col=mix(vec3(light),col,1.065);
  col+=key*(edge*(.013+.055*wrap)+(.02+.15*light)*sweep*(.28+.75*noise));
  col+=fill*(.028+.064*wrap)*(1.-S(.12,.70,light));
  vec2 to=proj.xy-track*vec2(1.77777778,1.);
  float dist=length(to);
  float hot=layer==6||layer==9||layer==14||layer==16||layer==13?1.:.3;
  float prod=(.55+.28*pulse+.25*sin(11.*t));
  col+=key*(.11+.54*light)*hot*bell(dist/.26)*prod;
  col+=fill*.085*noise*noise*S(.62,1.,pos.y);
  if(layer==13||layer==4||layer==8){
    float wave=sin(77.*pos.y+8.*pos.x+noise*5.+t*3.);
    col+=fill*pow(max(0.,wave),6.)*(.11+.063*pulse)*noise*S(.18,.88,pos.y);
  }
  if(layer==16||layer==6||layer==10)col+=key*(.055+.084*pulse)*S(.28,.97,pos.y);
  if(layer==18)col+=vec3(.36,.043,.012)*bell(dist/.155)*S(.08,.73,u);
  col*=1.-.33*lid;
  vec2 aspect=(pos-.5)*vec2(1.7777778,1.);
  col*=1.-.25*dot(aspect,aspect);
  col+=g*.027;
  col=mix(col,vec3(1.,.965,.883),cue.w);
  // Side attenuation is limited to the last few millimetres of loose cloth.
  float f=min(p.x,320.-p.x);
  a*=S(0.,8.,f);
  color=vec4(clamp(col,0.,1.),a);
}
