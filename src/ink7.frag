#version 330
// A moving, dry-brush boundary between *two* moving sheets. Linear fragments
// of gold and cinnabar are confined to the fibres actually picking up pigment.
in vec2 uv;
out vec4 color;
uniform sampler2D present,past,noiseMap;
uniform vec4 stage;   // layer, seconds, wetness front progress, writing direction
uniform vec2 pin;
const vec3 Y=vec3(.255,.663,.082);
const vec2 ar=vec2(1.777778,1.);
const vec3 vermilion=vec3(.69,.082,.034);
const vec3 leaf=vec3(1.,.738,.372);
#define S smoothstep

float age(vec2 p,int n,float d) {
    vec2 q=p;
    if(d>0.)q.x=1.-q.x;
    float e=q.x;
    if(n==3||n==7||n==12||n==18) {
        // A rising cliff, descending cut, falling pestle, judge's downstroke.
        if(n==3)q.y=1.-q.y;
        e=q.y*.70+q.x*.30+.046*sin(6.*q.x);
    }else if(n==4||n==9||n==15||n==17){
        // The mirror, the oil pool, the jade and the mill.
        vec2 v=(p-vec2(.50,n==9?.604:.475))*ar;
        e=length(v)*.991;
        if(n==17)e=1.-e;
    }else if(n==8||n==13||n==14){
        // Pools of wash meet where the water is still dark.
        e=min(length((q-vec2(.28,.71))*ar),.19+length((q-vec2(.82,.31))*ar));
    }else{
        e=.78*q.x+.22*q.y+.056*sin(7.*q.y+.9*float(n));
    }
    return e;
}

void main(){
    int n=int(stage.x);
    float t=stage.y,a=stage.z;
    vec3 c=texture(present,uv).rgb;
    vec2 px=gl_FragCoord.xy/1024.;
    vec3 grain=texture(noiseMap,px).rgb;
    float l=dot(c,Y);
    if(a<1.) {
        vec3 old=texture(past,uv).rgb;
        vec2 p=uv*ar+vec2(float(n)*.318,.157);
        vec3 fibres=texture(noiseMap,p*vec2(.32,1.08)).rgb;
        float broad=texture(noiseMap,p*.51).r-.5;
        float drift=.155*broad+.095*(fibres.r-.5)+.047*(fibres.g-.5);
        float front=age(uv,n,stage.w)+drift+.039*(grain.r-.5);
        // Dark strokes wick ahead of the boundary. The leading edge prints
        // fine fibres, then a pool of ink, then the next image.
        float dist=mix(-.21,1.23,a)-front+.052*(dot(old,Y)-l);
        float wet=S(-.047,.061,dist);
        float ink=(1.-S(.003,.082,abs(dist)))*(.57+.41*grain.r);
        float bristle=S(.20,.74,fibres.g)*S(.25,.78,grain.g);
        c=mix(old,c,wet);
        c=mix(c,vec3(.016,.022,.026),ink);
        float line=1.-S(.001,.009,abs(dist+.020));
        c=mix(c,mix(vermilion,leaf,S(.38,.82,grain.r)),line*bristle);
        c+=leaf*.105*ink*max(grain.b-.38,0.);
        l=dot(c,Y);
    }
    // Print a transparent outline only at changes of value in the drawing.
    // Keep the highlights and the quiet, deep shadows untextured.
    float h=1./float(textureSize(present,0).y);
    vec2 e=h*vec2(1.4,1.65);
    float grad=0.;
    if(a>=1.){
        float back=dot(texture(present,uv-e).rgb,Y);
        float ahead=dot(texture(present,uv+e).rgb,Y);
        grad=clamp(.5*(back+ahead)-l,-.20,.20);
    }
    float mid=4.*l*(1.-l);
    vec3 black=vec3(.011,.017,.022);
    vec3 rice=vec3(.995,.936,.816);
    vec3 wash=mix(black,rice,l);
    float red=S(.055,.25,c.r-max(c.g,c.b));
    c=mix(c,wash,.129-.079*red);
    c+=mid*(vec3(.007,.005,-.001)+.015*(grain.g-.5)+.009*(grain.b-.5));
    c+=vec3(.006,.009,.012)*(1.-S(.02,.28,l));
    c-=grad*.21;
    // Flecks catch the reflection from the moving wrist on its downbeat.
    float d=length((uv-pin)*ar);
    float beat=(n==12?mod(t,3.)-1.5:t-3.);
    float glint=1.-S(.01,.11,abs(d-.12-.37*beat));
    float gild=glint*S(-.19,.13,beat)*(1.-S(.32,1.1,beat));
    c+=leaf*gild*S(.56,.9,grain.g)*S(.016,.128,abs(grad))*.42;
    if(n==18)c=mix(c,vec3(1.,.965,.883),S(5.6,5.96,t));
    color=vec4(clamp(c,0.,1.),1.);
}
