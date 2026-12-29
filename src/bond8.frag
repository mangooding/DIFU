#version 330
// Photographic contact on a flat painting. There is no ground mesh.
in vec2 uv;
out vec4 color;
uniform sampler2D painting,figure,speed,noiseMap,depthOfFigure;
uniform vec2 ankleL,ankleR,pin;
uniform vec3 key,fill;
uniform vec4 cue; // seconds, projected units/metre, pressure, chapter
uniform float side;
const vec2 ar=vec2(1.777778,1.);
const vec3 Y=vec3(.259,.651,.09);
#define S smoothstep
float g(float x){return exp2(-x*x);}
float zAt(vec2 p){return .075/(1.-.9975*texture(depthOfFigure,p).x);}
float contact(vec2 anchor) {
    vec2 p=(uv-anchor)*ar/cue.y;
    return g(p.y/.027)*g(p.x/.159);
}
void main(){
    vec3 bg=texture(painting,uv).rgb;
    vec4 body=texture(figure,uv);
    vec2 px=1./vec2(textureSize(figure,0));
    float t=cue.x;
    int layer=int(cue.w+.1);
    float power=cue.z;
    vec2 level=.5*(ankleL+ankleR);
    // Flatten the painted cast shadow along the side away from the light.
    vec2 delta=(uv-level)*ar/cue.y;
    float sp=delta.y+.042*delta.x*side;
    float longShade=g((delta.x+.235*side)/.615)*g(sp/.095);
    float under=g(delta.x/.36)*g(delta.y/.063);
    float feet=max(contact(ankleL),contact(ankleR));
    float pool=float(layer==4||layer==8||layer==9||layer==13||layer==14||layer==15);
    vec2 cloud=texture(noiseMap,uv*vec2(1.1,1.41)-t*vec2(.031,.087)).rg;
    bg*=1.-.43*longShade-.24*under-.24*feet;
    if(pool>.5 && delta.y>0. && delta.y<.64){
        vec2 r=vec2(uv.x,level.y-delta.y*cue.y*1.22);
        r+=vec2(.015*(cloud.r-.5),.006*cos(t*7.+uv.y*650.));
        vec4 reflected=texture(figure,r);
        float amount=.36*g(delta.y/.31)*reflected.a;
        bg=mix(bg,.84*reflected.rgb,amount);
        float radius=length(vec2(delta.x,delta.y*3.5));
        float spread=fract(.61*t+.09)*1.18;
        bg+=fill*.075*g((radius-spread)/.028)*g(spread/.72)*cloud.g;
    }
    // Gather the moving silhouette against transparency, including samples
    // just outside the cutout. The shutter opens for ~135 degrees.
    vec2 motion=texture(speed,uv).xy;
    float localZ=zAt(uv);
    if(body.a>.01 || texture(figure,uv+px).a+texture(figure,uv-px).a>.01){
        vec2 trail=motion*min(.38,.014/max(.0001,length(motion)));
        float z=0.;
        vec4 acc=body*1.7;
        for(int i=0;i<6;i++){
            float w=float(i);
            vec2 aperture=vec2(cos(w*2.39996),sin(w*2.39996));
            vec2 shift=trail*(w*.2-.50)+aperture*px*.78;
            acc+=texture(figure,uv+shift);
            float dz=localZ-zAt(uv+aperture*px*(3.2+1.21*w));
            z+=S(.002,.026,dz)*(1.-S(.04,.19,dz));
        }
        float alpha=acc.a/7.7;
        vec3 c=acc.rgb/max(.001,acc.a);
        vec3 environment=texture(painting,uv+px*2.).rgb;
        float edge=1.-S(.07,.94,alpha);
        c*=1.-.054*z;
        c+=environment*edge*.36;
        float luminosity=dot(environment,Y);
        float wrap=.042+.04*cloud.x+.034*luminosity;
        c=mix(c,environment,wrap);
        // Subtle window light from the photographed surface and its fires.
        vec2 dist=(uv-pin)*ar;
        float shine=g(length(dist)/.16);
        c+=key*(.028+.035*power)*shine;
        float waist=S(.68,.99,uv.y)*(.19+.33*cloud.x);
        c=mix(c,bg,.24*waist);
        bg=mix(bg,c,alpha);
    }
    float gap=abs(uv.x-mix(.07292,.92708,S(-.5,.5,side)));
    float shade=.45*g((uv.y-.49)/.275)*(1.-S(.0,.143,gap));
    float low=S(.665,1.14,uv.y+.14*cloud.r);
    float wet=low*cloud.g*cloud.r;
    bg=mix(bg,fill*.47,.38*wet);
    float distanceToLight=length((uv-pin)*ar);
    float wick=(layer==4||layer==6||layer==9||layer==13||layer==14||layer==16)?.75:.25;
    bg+=key*(.064+.086*power)*wick*g(distanceToLight/.113)*(.3+cloud.r);
    bg*=1.-shade;
    if(layer==18)bg=mix(bg,vec3(1.,.965,.883),pow(S(5.,5.96,t),2.));
    color=vec4(clamp(bg,0.,1.),1.);
}
