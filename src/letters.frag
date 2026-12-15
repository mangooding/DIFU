#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D mask,noiseMap;
uniform vec4 control;
void main(){
    float k=control.x,u=control.y,t=control.z;
    bool title=(k>33.5);
    vec2 q=uv;
    if(title)q=.5+(q-.5)*(1.042-.06*u);
    vec4 m=texture(mask,q);
    float light=texture(noiseMap,q*vec2(2.1,1.4)).r;
    if(title){
        float glint=exp(-110.*pow(abs(q.x-.188*u-.30-.33*u-.07*q.y),2.));
        float reveal=smoothstep(.04,.82,t-.39*abs(q.x-.5)+.14*light);
        float leaf=texture(noiseMap,q*vec2(3.75,2.1)).b;
        m.rgb*=vec3(.87,.765,.66)+vec3(.34*light+.145*leaf+.48*glint);
        m.a*=reveal;
    }
    color=vec4(m.rgb,m.a*control.w);
}
