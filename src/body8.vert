#version 330
uniform mat4 projection,sun,oldView;
uniform sampler2D joints,oldBones;
in vec3 pos,normal,dye;
in float metal,bone,group;
out vec3 P,N,base,local,shade;
out float gloss,kind;
out vec4 last;

mat4 socket(sampler2D palette,int i) {
    return mat4(texelFetch(palette,ivec2(0,i),0),texelFetch(palette,ivec2(1,i),0),
                texelFetch(palette,ivec2(2,i),0),texelFetch(palette,ivec2(3,i),0));
}
void main(){
    int i=int(bone+.1);
    mat4 bind=socket(joints,i);
    vec4 p=bind*vec4(pos,1.);
    gl_Position=projection*p;
    local=pos; P=p.xyz;
    N=transpose(inverse(mat3(bind)))*normal;
    base=dye; gloss=metal; kind=group;
    shade=(sun*p).xyz*.5+.5;
    last=oldView*socket(oldBones,i)*vec4(pos,1.);
}
