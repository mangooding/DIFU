#version 330
uniform sampler2D film,fog,depthMap,noiseMap;
uniform vec3 tint;
uniform float gate;
uniform vec4 cue; // seconds, focus, end, label side
uniform vec2 contact;
in vec2 uv;
out vec4 color;
float g(float x){return exp2(-x*x);}
void main(){
 vec2 px=1./vec2(textureSize(film,0));
 vec2 D=(uv-.5)*vec2(1.77778,1.);
 float t=cue.x;
 float z=texture(depthMap,uv).x;
 float dist=.075/(1.-z*.999643);
 float coc=clamp(abs(1.-cue.y/dist)*.84,0.,1.85);
 vec2 b=px*(.51+1.12*coc);
 vec3 src=texture(film,uv).rgb;
 vec3 soft=.25*(texture(film,uv+b).rgb+texture(film,uv-b).rgb+texture(film,uv+vec2(b.x,-b.y)).rgb+texture(film,uv-vec2(b.x,-b.y)).rgb);
 vec3 c=mix(src,soft,.28+min(.42,coc*.36));
 vec3 bloom=textureLod(fog,uv,2.).rgb*.49+textureLod(fog,uv,4.).rgb*.51;
 c+=.59*bloom;
 if(gate>.001){
    vec3 blur=vec3(0.);
    for(int i=-3;i<=3;i++)blur+=texture(film,(uv-.5)*(1.+.007*float(i))+.5).rgb;
    c=mix(c,blur/7.+bloom*.47,.84*gate);
    c=mix(c,vec3(1.,.68,.34)*(1.-.60*length(D)),gate*smoothstep(.96,3.7,dist));
 }
 vec2 to=(uv-contact)*vec2(1.7778,1.);
 float mist=texture(noiseMap,.83*uv+vec2(.054,-.061)*t).r;
 c+=tint*.054*g(length(to)/.14);
 c+=vec3(.071,.067,.053)*smoothstep(.68,1.17,uv.y+.22*mist)*mist;
 c*=1.-.27*dot(D,D);
 c*=1.-.56*(1.-gate)*g((uv.x-cue.w)/.088)*g((uv.y-.5)/.33);
 float l=dot(c,vec3(.24,.68,.08));
 c=mix(vec3(l),c,1.12);
 c=c*(.71+.37*smoothstep(.08,.56,l))+vec3(-.017,-.007,.006);
 c-=.27*max(c-.83,0.);
 c+=.017*(texture(noiseMap,gl_FragCoord.xy/1024.+fract(vec2(5.76,11.28)*t)).b-.5);
 color=vec4(mix(c,vec3(1.,.964,.87),cue.z),1.);
}
