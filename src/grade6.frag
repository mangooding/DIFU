#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D film,depthMap,noiseMap,motionMap,medium,fog;
uniform vec3 tint;
uniform float gate;
uniform vec4 cue;
uniform vec2 contact;
float g(float x){return exp2(-x*x);}
float distanceAt(vec2 p){return .075/(1.-.99964286*texture(depthMap,p).r);}
void main(){
 vec2 px=1./vec2(textureSize(film,0));
 vec2 D=(uv-.5)*vec2(1.777778,1.);
 float t=cue.x;
 float dist=distanceAt(uv);
 float lens=clamp(abs(1.-cue.y/dist),0.,2.);
 float coc=clamp(lens*.0036/(1.18+cue.y*.22),0.,.0056);
 vec2 v=texture(motionMap,uv).xy;
 vec2 trail=v*min(.34,.014/max(length(v),.00001));
 // Velocity and focus share a staggered, depth-weighted aperture.
 float blur=.55*px.y+coc;
 vec3 orig=texture(film,uv).rgb;
 vec3 accum=orig*1.8;
 float weight=1.8;
 for(int k=0;k<8;k++){
    float i=float(k);
    vec2 aperture=vec2(.5625*cos(i*2.4),sin(i*2.4));
    vec2 p=uv+aperture*blur*(.53+.06*i)+trail*(i/7.-.5);
    float z=distanceAt(p);
    float keep=mix(1.,.11,smoothstep(.016,.14,abs(z-dist)/dist));
    accum+=texture(film,p).rgb*keep;
    weight+=keep;
 }
 vec3 c=accum/weight;
 c+=.18*(orig-c)*(1.-smoothstep(.16,.7,lens))*g(length(v)*88.);
 vec3 bloom=textureLod(fog,uv,1.4).rgb*.33+textureLod(fog,uv,3.).rgb*.39+textureLod(fog,uv,4.7).rgb*.28;
 vec4 air=texture(medium,uv);
 c=sqrt(max(vec3(0.),c*c*air.a+air.rgb*air.rgb*.72));
 c+=.71*bloom;
 vec2 offset=(uv-contact)*vec2(1.77778,1.);
 c+=tint*(.034*g(length(offset)*7.8)+.012*g(offset.x*4.)*g(offset.y*133.));
 if(gate>.001)c=mix(c,vec3(.97,.60,.29)*(1.-.59*length(D)),gate*smoothstep(.96,3.7,dist));
 c*=1.-.32*dot(D,D);
 float edge=g((uv.x-cue.w)/.088)*g((uv.y-.5)/.33);
 c*=1.-.48*(1.-gate)*edge;
 float l=dot(c,vec3(.24,.68,.08));
 c=mix(vec3(l),c,1.08);
 c=c*(.71+.43*smoothstep(.07,.58,l))+vec3(-.024,-.009,.001);
 c+=vec3(-.009,.009,.014)*(1.-smoothstep(.03,.52,l));
 c-=.38*max(c-.77,0.);
 c+=.014*(texture(noiseMap,gl_FragCoord.xy/1024.+fract(vec2(5.76,11.28)*t)).b-.5);
 color=vec4(mix(c,vec3(1.,.964,.87),cue.z),1.);
}
