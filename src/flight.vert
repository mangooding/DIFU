#version 330
in vec4 seed;
out vec2 v;
out vec4 tint;
out float detail;
uniform vec4 clock,cam;
uniform int shot,kind;
uniform float strength;
const float tau=6.28318531;
const vec2 ar=vec2(1.7777778,1.);
mat2 R(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec2 project(vec2 p){return R(-cam.w)*((p-cam.xy)*ar)*cam.z;}
void main(){
    float t=clock.x,s=clock.y,u=clock.z;
    vec4 a=seed;
    float phase=tau*a.x;
    vec2 p=vec2(0.),d=vec2(0.);
    v=vec2(float(gl_VertexID/2),float(gl_VertexID%2))*2.-1.;
    detail=a.w;
    vec3 gold=vec3(1.,.615,.264);
    tint=vec4(gold,1.);
    if(kind==0){
        float z=.14+1.78*a.w;
        p=vec2(fract(a.x+.013*s/z),fract(a.y-.024*s/z))-.5;
        p+=.018*vec2(sin(1.5*s+6.*a.z),cos(s*a.z+phase));
        p*=ar;
        float r=(.0007+.0016*a.z)/z;
        d=v*r*(z<.26?2.8:1.);
        tint=vec4(mix(gold,vec3(1.,.94,.86),a.z*.68),(.22+.15*sin(3.*s+18.*a.z))*(z<.26?.26:1.));
        if(shot==29)tint.a*=smoothstep(.18,.72,t);
    }else if(kind==1){
        float cycle=fract(a.y-(s-30.)*.176);
        float z=.08+3.8*cycle;
        float theta=phase+s*.132;
        vec2 track=vec2(cos(theta),sin(theta));
        float f=(.17+1.24*sqrt(a.z))/z;
        p=track*f;
        d=R(theta)*vec2(.0017+.015*f/z,.0007+.0015*a.w)*v;
        tint=vec4(mix(gold,vec3(.81,.90,1.),a.w),(.24+.37*a.w)*(1.-smoothstep(.66,.997,cycle)));
    }else if(kind==2){
        p=vec2(fract(a.x-.043*t),fract(a.y+(.535+a.z*.47)*t))-.5;
        p*=ar;
        d=R(.066)*v*vec2(.00059+.00092*a.w,.009+.023*a.w);
        tint=vec4(.83,.883,.97,.32*a.z+.09);
        if(shot==1)tint.a*=1.-smoothstep(2.8,3.8,t);
    }else if(kind==3){
        // A 12-panel strip bends around its spine. The normal and two
        // principal axes change with turbulence before perspective divide.
        v.x=(v.x+1.)/12.-1.;
        float h=fract(a.y-.179*t-.056*u*u);
        float z=.218+4.1*h;
        float phi=phase+.75*t+.85*u*u+z*.57;
        float spin=phi*3.3+1.7*sin(phase+t*1.3);
        float fold=6.*a.w+2.31*t;
        float curl=v.x*v.x*.36*sin(fold+v.x*.66);
        vec3 b=vec3(.031*v.x,.015*v.y,.036*curl);
        b.yz=R(fold)*b.yz;b.xz=R(.8*phi)*b.xz;b.xy=R(spin)*b.xy;
        vec2 xy=(.29+.61*a.z)*vec2(cos(phi),sin(phi));
        p=(xy+b.xy)/(z+b.z)+project(vec2(.495,.793));
        tint=vec4(vec3(.93,.732,.48)*(.55+.41*abs(cos(fold+v.x*.6))),.93*(1.-smoothstep(.8,1.,h)));
    }else if(kind==4){
        float z=1.+6.1*a.z;
        vec2 at=vec2(.391+.79*(a.x-.5)/sqrt(z),.84-.47*a.y-.126*t/z);
        at.x+=.031*sin(a.w*12.+t*1.1)/z;
        p=project(at);d=R(.12*sin(t*1.48+a.z*44.))*v*vec2(.016,.021)*cam.z/z;
        tint=vec4(1.,.528,.117,.74*smoothstep(.06,.23,at.y)*(1.-smoothstep(.68,.817,at.y)));
        detail=.9+.10*cos(t*9.+phase);
    }else if(kind==5){
        // Six unwinding star streams in three inclined orbital planes.
        float branch=float(gl_InstanceID%6);
        float theta=tau*branch/6.+.33*t+1.38*a.y;
        float h=fract(a.y+.129*t);
        float spread=.028+.06*h;
        float rad=.051+.68*h*h;
        theta+=1.5*(h-a.y)+spread*(a.w-.5);
        vec3 g=vec3(rad*cos(theta),rad*sin(theta),.28*sin(phase)*h);
        g.yz=R(.17*sin(.5*t))*g.yz;
        p=project(vec2(.50,.416))+cam.z*g.xy/(1.+g.z);
        d=R(theta+1.21)*v*vec2(.0023+.007*h,.00061+.0014*a.z);
        tint=vec4(1.,.779,.418,a.z*.96*(1.-smoothstep(.66,.995,h))*smoothstep(.06,.43,t));
    }else if(kind==6){
        float f=s*1.17+a.z*14.;
        float z=.3+a.w*2.77;
        p=ar*(fract(a.xy+vec2(.053,.038)*s/z)-.5)+.03*vec2(sin(f),cos(f));
        d=R(.72*f)*vec2(.005,.0018*cos(f))*v/z;
        tint=vec4(.824,.178,.051,.67);
    }else if(kind==7){
        float age=min(0.,t-1.167);
        p=project(vec2(.493,.663-(-age*.98+age*age*.44)));
        d=v*vec2(.011,.014-age*.016);
        tint=vec4(.89,.86,.69,1.-smoothstep(1.13,1.208,t));
    }else if(kind==8){
        float age=max(0.,t-1.167);
        float f=.124+a.y*.57;
        p=project(vec2(.493+.26*age*cos(phase),.663-age*f+age*age*.992+.074*age*sin(phase)));
        d=R(phase)*v*vec2(.0015,.0028)*(.57+1.5*a.w);
        tint=vec4(1.,.92,.71,smoothstep(.0,.041,age)*(1.-smoothstep(.65,1.,age/f)));
    }else if(kind==9){
        float h=fract(a.y+.69*t);
        float r=h*(.73+.62*a.z);
        p=R(phase)*vec2(r,.0)+vec2(0.,.084+.31*h*h);
        d=R(phase)*v*vec2(.006+.015*h,.0019)*a.w;
        tint=vec4(1.,.46+.32*a.z,.12,(1.-h)*.94);
    }
    gl_Position=vec4(2.*(p+d)/ar,0.,1.);
    tint.a*=clock.w*strength;
}
