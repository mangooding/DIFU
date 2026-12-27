#version 330
in vec4 seed;
uniform int n;
uniform float t;
uniform mat4 view;
uniform vec3 pin;
out vec2 uv;
out float alpha;
void main(){
 float f=seed.x,b=seed.y,r=seed.z,z=seed.w;
 float dt=(n==12?mod(t,3.)-1.5:t-3.);
 float age=fract(z+t*(.14+.31*f));
 float a=r*6.2831853+age;
 vec2 dir=vec2(cos(a),sin(a));
 vec3 p=vec3(dir.x*(.46+2.9*f),age*3.36-.24,dir.y*(.46+2.9*f));
 float size=.003+.010*b*b;
 float stretch=1.;
 float spin=t*(1.+b)+a;
 alpha=sin(3.14159*age)*(.15+.64*r);
 if(gl_InstanceID<300){
    float time=clamp(dt-.14*z,0.,2.5);
    vec2 delta=dir*time*(.22+1.67*b);
    p=pin+vec3(delta.x,time*(.45+3.15*f-2.1*time),delta.y);
    alpha=smoothstep(0.,.12,time)*(1.-smoothstep(.58,1.36,time))*.87;
    if(n==12){stretch=2.4;size*=1.15;}
    if(n==8||n==11||n==3)stretch=3.;
    if(n==13)p.y-=time*time*1.74;
 }else if(n==8||n==13||n==14){
    p.y=3.2-p.y;
    stretch=3.6;spin=.11;size*=.47;
 }
 vec2 q=vec2(2.*float(gl_VertexID%2)-1.,2.*float(gl_VertexID/2)-1.);
 uv=q;
 vec2 d=mat2(cos(spin),sin(spin),-sin(spin),cos(spin))*(q*vec2(size,size*stretch));
 gl_Position=view*vec4(p,1.);
 gl_Position.xy+=d*vec2(1.54,2.74);
}
