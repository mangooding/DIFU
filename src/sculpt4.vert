#version 330
uniform mat4 projection;
uniform sampler2D joints;
in vec3 pos,normal,dye;
in float metal,bone;
out vec3 P,N,base,local;
out float gloss;
out vec4 shade;
uniform mat4 sun;
void main(){
 int j=int(bone+.1);
 mat4 m=mat4(texelFetch(joints,ivec2(0,j),0),texelFetch(joints,ivec2(1,j),0),texelFetch(joints,ivec2(2,j),0),texelFetch(joints,ivec2(3,j),0));
 vec4 point=m*vec4(pos,1.);
 local=pos;
 P=point.xyz;
 N=mat3(m)*normal;
 base=dye;
 gloss=metal;
 shade=sun*point;
 gl_Position=projection*point;
}
