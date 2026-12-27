#version 330
uniform mat3 lens;
uniform sampler2D noiseMap;
uniform vec3 hue;
uniform float time;
in vec2 uv;
out vec4 color;
void main(){
    vec3 d=normalize(lens*vec3(2.*uv-1.,1.));
    vec2 w=d.xz/(.23+abs(d.y));
    float v=texture(noiseMap,w*.17+vec2(time*.004,.01)).r;
    float a=texture(noiseMap,w*.34+.064*v).r;
    float b=texture(noiseMap,w*1.2+vec2(0.,.04*time)).r;
    float edge=smoothstep(.12,.97,.53*v+.30*a+.17*b);
    float day=pow(max(0.,1.-abs(d.y-.13)),4.5);
    float sun=max(0.,dot(d,normalize(vec3(.38,.41,-.89))));
    vec3 c=hue*(.10+.52*day+.18*edge)*(.78+.56*edge);
    c+=vec3(1.,.67,.41)*(.26*pow(sun,14.)+.81*pow(sun,240.)+smoothstep(.997,.998,sun))*(.47+.62*edge);
    color=vec4(c,1.);
}
