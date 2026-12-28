#version 330
uniform mat4 projection;
uniform sampler2D joints;
in vec3 pos,normal,dye;
in float metal,bone;
out vec3 P,N,base,local;
out float gloss;
out vec4 shade;
uniform mat4 sun;
uniform float time;
uniform mat4 oldView;
uniform sampler2D oldBones;
out vec4 last;
void main(){
 int j=int(bone+.1);
 mat4 m=mat4(texelFetch(joints,ivec2(0,j),0),texelFetch(joints,ivec2(1,j),0),texelFetch(joints,ivec2(2,j),0),texelFetch(joints,ivec2(3,j),0));
 vec4 point=m*vec4(pos,1.);
 if(metal< -4.5 && metal> -5.5){
    point.z+=.155*sin(2.4*point.y+point.x-time*2.24)+.073*sin(point.x*8.-time*3.);
    point.x+=.116*cos(1.67*point.y-time*1.93);
 }
 if(metal< -1.5 && metal> -2.5){
    point.y+=.017*sin(length(point.xz)*13.-time*5.)+.013*cos(point.x*4.+time*2.);
 }
 local=pos;
 P=point.xyz;
 N=transpose(inverse(mat3(m)))*normal;
 base=dye;
 gloss=metal;
 shade=sun*point;
 mat4 prior=mat4(texelFetch(oldBones,ivec2(0,j),0),texelFetch(oldBones,ivec2(1,j),0),texelFetch(oldBones,ivec2(2,j),0),texelFetch(oldBones,ivec2(3,j),0));
 last=oldView*prior*vec4(pos,1.);
 gl_Position=projection*point;
}
