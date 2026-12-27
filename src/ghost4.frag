#version 330
in vec2 uv;
in float alpha;
uniform vec3 light;
out vec4 color;
void main(){color=vec4(light*1.28,alpha*max(0.,1.-dot(uv,uv)));}
