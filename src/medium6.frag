#version 330
// Integrate extinction and in-scattering along actual camera rays. The
// volume is evaluated separately so the full-res surface stays sharp.
in vec2 uv;
uniform mat3 lens;
uniform mat4 sun;
uniform sampler2D depthMap,noiseMap;
uniform sampler2DShadow shadowMap;
uniform vec3 eye,hue,point,fire;
uniform vec3 cue;
out vec4 color;
float linearZ(vec2 p){return .075/(1.-.99964286*texture(depthMap,p).r);}
float g(float x){return exp2(-x*x);}
void main(){
    float z=linearZ(uv);
    vec3 dir=lens*vec3(uv*2.-1.,1.);
    float dist=min(23.,z*length(dir));
    float dt=dist/14.;
    vec3 s=vec3(0.);
    float trans=1.;
    vec3 v=normalize(dir);
    float jitter=texture(noiseMap,gl_FragCoord.xy/1024.).b;
    vec3 shaft=mix(vec3(.97,.66,.35),hue,.58);
    for(int i=0;i<14;i++){
        float t=(float(i)+.31+.38*jitter)*dt;
        vec3 w=eye+v*t;
        vec3 p=.5*(sun*vec4(w,1.)).xyz+.5;
        float a=texture(shadowMap,p);
        float lit=mix(a,.60,smoothstep(.39,.51,max(abs(p.x-.5),abs(p.y-.5))));
        vec2 flow=w.xz*.084+vec2(.11,-.061)*w.y;
        float cloud=texture(noiseMap,flow+vec2(.017,-.005)*cue.x).r;
        float lobe=texture(noiseMap,flow*.37+vec2(cue.x*.004,.03*cloud)).r;
        float height=abs(w.y-.18);
        float rho=(.0028+.013*g(height*.46)+.032*g(height*2.8))*(.32+cloud*cloud+1.35*lobe*lobe);
        float window=.5+.5*cos(w.x*3.4+w.y*1.76+w.z*.88);
        float shafts=window*window*g((w.x+.51*w.y-1.1)*.45)*lit;
        vec3 d=w-point;
        float lamp=cue.z/(.08+dot(d,d)*2.9);
        vec3 source=hue*(.14+.21*lit)+shaft*shafts*.92+fire*lamp*.51;
        s+=trans*rho*source*dt;
        trans*=exp(-dt*rho);
    }
    // Two staggered rings of opposing depth comparisons suppress flat-slope AO.
    float obscured=0.;
    float r=clamp(.029/z,.0019,.019);
    for(int k=0;k<6;k++){
        float theta=.52359878*float(k);
        vec2 d=r*vec2(.5625*cos(theta),sin(theta))*(.49+.47*float(k%2));
        vec2 dz=z-vec2(linearZ(uv+d),linearZ(uv-d));
        vec2 x=smoothstep(vec2(.004),vec2(.04),dz)*(1.-smoothstep(vec2(.09),vec2(.34),dz));
        obscured+=(x.x+x.y)*smoothstep(-.018,.041,dz.x+dz.y);
    }
    color=vec4(sqrt(max(s,vec3(0.))),trans*(1.-.061*obscured));
}
