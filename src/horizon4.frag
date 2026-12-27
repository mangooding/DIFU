#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D sheet,noiseMap;
uniform mat3 lens;
uniform vec3 hue;
uniform float time;
void main(){
 vec3 dir=normalize(lens*vec3(2.*uv-1.,1.));
 vec2 portal=vec2(.5+atan(dir.x,-dir.z)*.61,.484-asin(dir.y)*1.02);
 float a=texture(noiseMap,portal*.47+time*vec2(.016,.027)).r;
 portal.y+=.017*(a-.5);
 vec2 q=1.-abs(mod(portal,2.)-1.);
 vec3 c=textureLod(sheet,q,1.26).rgb;
 float lum=dot(c,vec3(.24,.68,.08));
 c=mix(c,vec3(lum),.26);
 c*=.69;
 c+=hue*(.055+.16*a*a);
 c*=.85+.15*smoothstep(-.3,.48,dir.y);
 color=vec4(c,1.);
}
