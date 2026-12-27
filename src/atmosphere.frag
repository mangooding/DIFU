#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D noiseMap;
uniform vec4 params;
uniform vec3 fogColor,lightColor;
uniform vec2 track;
uniform float shade;
void main(){
  float t=params.x,u=params.y;
  float time=t+.49*params.z;
  vec2 v=uv*vec2(.81,.86);
  float c=texture(noiseMap,v+vec2(time*.057,-.048*time)).r;
  float w=texture(noiseMap,v*vec2(1.45,2.4)-vec2(.096,.047)*time).r;
  float vail=pow(.32*c+.68*w,2.);
  float pos=uv.y+.17*c;
  float height=smoothstep(.68,1.16,pos);
  vec2 delta=(uv-track)*vec2(1.7777778,1.);
  float light=exp2(-dot(delta,delta)*33.);
  float local=(.095+.2*vail)*light*params.w;
  float thin=(smoothstep(.15,.78,c)*smoothstep(.1,.81,w)*height+.031*vail);
  float cover=.34*(1.-smoothstep(.0,.15,abs(uv.x-shade)))*exp2(-pow(abs(uv.y-.5)/.32,2.));
  float alpha=thin*.53+local+cover;
  color=vec4((thin*fogColor*.49+local*lightColor)/max(.001,alpha),min(1.,alpha));
}
