#version 330
// Only geometry above the mirror contributes. This is a second camera pass.
in vec3 P,N,base;
in float gloss;
uniform vec3 light,hue,fire,point;
uniform float waterline;
out vec4 color;
void main(){
    if(P.y<=waterline+.022)discard;
    float nl=abs(dot(normalize(N),light));
    float r=length(P.xz);
    vec3 c=base*base*(.07+.72*nl+fire/(.63+5.*dot(P-point,P-point)));
    c+=.064*pow(nl,14.)*clamp(gloss,0.,1.);
    if(gloss>1.02)c=base*base*gloss*1.2;
    color=vec4(mix(c,.051*hue,smoothstep(1.,24.,r)*.91),1.);
}
