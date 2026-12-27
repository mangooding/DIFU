#version 330
in vec2 st;
in vec3 xyz;
in float head;
in vec2 earlier;
out vec2 tex;
out vec3 proj;
out vec2 move;
out float skull;
void main(){
    tex=st; skull=head;
    proj=vec3(xyz.x*1.7777778,xyz.y,xyz.z);
    move=xyz.xy-earlier;
    gl_Position=vec4(xyz.xy*2.-1.,-xyz.z,1.);
}
