#version 330
// Responses in three coordinates: screen, plate and the moving hand socket.
// Drawn behind the skin. The foreground particles share precisely the same pin.
in vec2 uv;
out vec4 color;
uniform int k;
uniform vec4 cam,clock;
uniform vec2 grip,gaze;
uniform sampler2D sheet,after,noiseMap;
const vec2 ar=vec2(1.77777778,1.);
const vec3 fire=vec3(1.,.37,.064),gold=vec3(1.,.72,.313),ice=vec3(.55,.89,1.);
#define S smoothstep
#define sat(x) clamp(x,0.,1.)
mat2 spin(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float G(float x,float w){x/=w;return exp2(-x*x);}
float haze(vec2 p){return texture(noiseMap,p).r;}
float ring(float r,float age,float rate,float width){
    return G(r-age*rate,width)*S(-.02,.15,age)*(1.-S(.95,2.9,age));
}
float line(vec2 a,vec2 b,vec2 x){
    vec2 d=b-a;
    return length(x-a-d*sat(dot(x-a,d)/max(.0001,dot(d,d))));
}
void main(){
    int n=k-10;
    float t=clock.y,u=clock.x,age=t-3.,h=max(0.,age);
    vec2 D=(uv-.5)*ar;
    vec2 q=cam.xy+spin(cam.w)*D/ar/cam.z;
    vec2 w=(q-.5)*ar;
    vec2 hand=(uv-grip)*ar;
    float r=length(hand),rq=length(w);
    float a=haze(q*vec2(.91,1.25)+vec2(.034,.068)*t);
    float b=haze(q*vec2(1.41,2.43)-vec2(.073,.038)*t);
    float fog=a*.6+.4*b;
    float pulse=G(age,.28),wake=S(2.87,3.47,t),outro=S(4.1,5.9,t);
    float light=1.,shimmer=0.;
    vec3 glow=vec3(0.);
    vec3 source=texture(after,q).rgb;
    float lum=dot(source,vec3(.27,.63,.1));
    vec2 o=vec2(.5);
    if(n==1){
        // Bell on a pivot. Scarlet fibres below the rim trail behind its swing.
        float move=.016*sin(t*3.4)+.085*exp(-.77*h)*sin(h*8.3);
        o=vec2(.493,-.12);
        q=o+spin(move*(1.-.71*S(.43,.93,q.y)))*((q-o)*ar)/ar;
        q.x+=S(.41,.91,q.y)*.024*sin(q.y*14.-t*8.)*(.4+wake);
        float edge=length((q-vec2(.493,.503))*vec2(1.64,2.99));
        glow+=fire*(.22+.83*a)*ring(edge,age,1.18,.051);
        glow+=vec3(.9,.046,.017)*S(.09,.54,source.r-source.g)*(.21+.49*pulse+.31*sin(q.y*17.-t*9.));
    }else if(n==2){
        // The great shears close behind the hand, then release the two banks of cords.
        float shut=S(2.62,3.,t)-.84*S(3.75,5.56,t);
        vec2 pivot=vec2(.5,.462);
        vec2 z=(q-pivot)*ar;
        float mid=G(z.y,.11+.13*abs(z.x));
        q.y+=.28*shut*z.y*(1.-mid);
        q.x-=.068*sign(z.x)*min(1.,abs(z.x)*4.)*mid*wake;
        q.y-=mid*(.046*wake+.015*sin(7.*t+18.*z.x));
        glow+=gold*(.32*G(r,.19)+.50*G(length(z),.18))*pulse;
        light-=.68*wake*S(.034,.23,source.r-source.g)*(1.-lum);
    }else if(n==3){
        float r1=length(hand*vec2(1.,.87));
        float rolls=ring(r1,t-1.5,.69,.075)+ring(r1,age,.73,.086);
        float canopy=1.-S(.49,.78,q.y);
        q.x+=canopy*(.006+.023*rolls)*sin(14.*q.y+4.*t+7.*q.x);
        glow+=gold*(.13+S(.06,.24,source.r-source.g)*.69)*rolls;
        q.x+=.007*sin(t*4.+q.y*87.)*S(.74,.9,q.y);
        glow+=ice*.14*pow(b,3.);
    }else if(n==4){
        // Specular ray from hand mirror onto the large mirror then reflected pool.
        vec2 sun=vec2(.505,.48);
        vec2 aim=.5+spin(-cam.w)*((sun-cam.xy)*ar)*cam.z/ar;
        float ray=line(grip*ar,aim*ar,uv*ar);
        float align=G(age,.74);
        float disk=length((q-vec2(.504,.401))*ar);
        q.y+=S(.68,.85,q.y)*.009*sin(96.*q.y-9.*t+13.*b);
        glow+=gold*align*(G(ray,.005)+.44*G(ray,.060)*a+.78*G(disk-.322,.014));
        glow+=gold*(.25+.65*align)*G((q.y-.465)-.24*w.x,.052)*G(w.x,.57);
        glow+=ice*(.43*b+.22)*ring(disk,age,.41,.092);
        shimmer=align*.27*G(disk,.4);
    }else if(n==5){
        vec2 center=vec2(.493,.254);
        vec2 v=(q-center)*ar;
        float rho=length(v);
        float gust=S(2.22,3.22,t)-.86*outro;
        q=center+spin(-.27*gust*(1.-S(.09,.62,rho)))*v/ar/(1.+.145*u);
        float plume=haze(hand*vec2(2.,.77)+vec2(.14,.72)*t);
        float path=G(hand.x-.18*hand.y+.063*sin(t*3.+hand.y*12.),.13+.31*max(0.,-hand.y));
        glow+=vec3(1.,.88,.7)*path*(1.-S(-.03,.10,hand.y))*plume*gust*.73;
        glow+=gold*ring(rho,age,.46,.061)*.33;
        light=.87+.11*gust;
    }else if(n==6){
        // Ignition travels in perspective up successive columns.
        float delay=.86*log2(1.+abs(w.x)*2.9)+.24*(b-.5)+.65*(.6-q.y);
        float flame=S(-.37,.21,age-delay+.24*(a-.5));
        q.y+=flame*.009*(b-.5);
        light=.61+.39*flame;
        glow+=fire*(.27+lum)*G(age-delay,.29)*(.26+1.44*fog);
        glow+=fire*(.14+.41*G(age,.84))*G(r,.21)*(.34+a);
        glow+=gold*.53*flame*S(.14,.4,source.r-source.g);
    }else if(n==7){
        // Blade front passes between the ranks. Split the two banks of metal.
        float axis=hand.y-.31*hand.x;
        float pass=age-.71*abs(w.x);
        q.x-=sign(w.x)*min(.064,abs(w.x)*.48)*S(-.07,.63,pass)*(1.-.28*outro);
        glow+=ice*G(age,.22)*(.75*G(axis,.005)+.39*G(axis,.06)*(.2+a));
        glow+=ice*G(pass,.13)*S(.24,.92,lum)*.84;
        glow+=ice*S(.43,.85,q.y)*a*a*.38;
    }else if(n==8){
        // Fracture travels outward from the chain. Refract across each broken edge.
        float f=atan(hand.y,hand.x);
        float crack=abs(sin(f*6.+a*.65+.5*b+.67*sin(22.*r+f*3.)))*r;
        float front=S(-.14,.07,age-r*.85);
        float edge=G(crack,.012)*front*(1.-.68*outro);
        q.x-=sign(w.x)*min(abs(w.x)*.55,.049)*wake;
        q+=edge*vec2(.008,-.013);
        glow+=ice*(.78*edge+.29*G(crack,.026)*front*(1.-outro)+.47*ring(r,age,1.15,.063));
        glow+=ice*G(w.x,.068)*(.13+.12*wake);
    }else if(n==9){
        vec2 c=vec2(.502,.60);
        float dist=length((q-c)*vec2(1.7778,1.03));
        float oil=length((q-vec2(.504,.718))*vec2(1.778,3.));
        float wick=S(2.26,3.1,t);
        float flame=ring(oil+.07*(a-.5),age,.47,.055)*S(.62,.75,q.y);
        q=c+(q-c)*(1.-.067*G(dist,.35)*wick);
        q.y+=.009*(b-.5)*sin(32.*oil-9.*t);
        glow+=gold*.56*G(dist-.277,.022)*wick*(.31+b);
        glow+=fire*(flame*(1.+.70*a)+.28*wick*S(.44,.72,q.y)*S(.17,.38,source.r-source.b));
        glow+=gold*G(r,.13)*(.28+.47*pulse);
    }else if(n==10){
        vec2 eclipse=vec2(.5,.165);
        float rad=length((q-eclipse)*ar);
        float roar=ring(length((uv-gaze)*ar),age,.77,.057);
        q+=.023*roar*normalize(w+.001);
        glow+=fire*(.34+.92*G(age,.74))*G(rad-.112,.041)*(.48+a);
        glow+=fire*.47*roar*(.37+fog);
        glow+=gold*(.18+.22*wake)*S(.37,.75,lum);
        light=.97-.29*G(t-1.78,.83)+.21*pulse;
    }else if(n==11){
        // The underside of the mountain answers the lifting shoulder.
        float top=1.-S(.491,.71,q.y);
        float rise=S(2.10,3.22,t)-.49*outro;
        q.y+=top*(.122*rise-.026*S(.2,1.8,t));
        q.y+=S(.61,.86,q.y)*sin(129.*q.y-9.*t)*.004*wake;
        glow+=vec3(.92,.85,.70)*rise*G(q.y-.57,.113)*(.18+.36*a);
        glow+=ice*.37*ring(length(hand*vec2(1.,3.)),age,.52,.079);
    }else if(n==12){
        float dt=mod(t,3.)-1.5;
        float impact=ring(r,dt,1.09,.104);
        q+=.027*impact*hand;
        glow+=gold*(.71*impact*a+.64*G(dt,.24)*(.15+lum));
        glow+=gold*.29*G(r,.35)*fog;
    }else if(n==13){
        // Falling droplets strike a second, receding water plane.
        float pool=length((q-vec2(.502,.488))*vec2(1.778,1.));
        float ripple=ring(pool,age,.29,.047)+.8*ring(pool,age-.39,.28,.037);
        q=.5+spin((.044*t+.24*wake)*G(pool,.68))*w/ar;
        q+=(q-.5)*ripple*.047;
        glow+=vec3(1.,.69,.39)*ripple*(.27+.36*b);
        glow+=gold*.25*G(r,.21);
    }else if(n==14){
        // Isolate lanterns and wet reflections by luminance. Ignite the street in depth.
        float dist=abs(w.x)*1.41+abs(w.y)*.38;
        float time=age+.59-dist*2.04+.096*b;
        float lit=S(-.12,.26,time);
        float glass=S(.40,.79,lum);
        light=.66+.33*lit-.46*glass*(1.-lit);
        glow+=gold*glass*(.42+.61*G(time,.28))*lit;
        glow+=fire*.29*G(time,.36)*fog;
        glow+=gold*G(r,.28)*.22;
        q.y+=S(.60,.87,q.y)*sin(142.*q.y+21.*a+t*6.)*.007;
    }else if(n==15){
        // A gold seam is pulled through the radial joints of the jade wheel.
        vec2 heart=vec2(.51,.346);
        vec2 d=(q-heart)*ar;
        float f=atan(d.y,d.x),len=length(d);
        float seam=abs(sin(4.*f+.18+.17*(b-.5)))*len;
        float disk=S(.09,.17,len)*(1.-S(.46,.53,len));
        float draw=S(2.34,4.33,t);
        q=heart+spin(-.143*draw*disk)*d/ar*(1.+.071*draw*disk);
        glow+=gold*disk*(.77*G(seam,.005)+.28*G(seam,.033))*draw;
        glow+=ice*ring(len,age,.38,.058)*.39;
        glow+=gold*G(r,.18)*G(age,.84)*.42;
    }else if(n==16){
        vec2 heart=vec2(.49,.49);
        float rad=length((q-heart)*ar);
        float lava=G(rad,.21+.17*wake);
        float plume=haze(vec2(w.x*2.,w.y*.87+t*.37));
        q+=lava*(plume-.5)*vec2(.012,.038)*wake;
        glow+=fire*lava*plume*(.19+1.36*G(age-.58,.87));
        glow+=gold*ring(rad+.04*(a-.5),age,.35,.075)*.41;
        glow+=fire*G(r,.254)*(.35+.68*pulse);
        light=.81+.21*wake;
    }else if(n==17){
        // Concentric rings of stairs have different inertia.
        vec2 hub=vec2(.503,.37);
        vec2 d=(q-hub)*ar;
        float rho=length(d);
        float rev=.073*t+.64*S(1.51,4.88,t);
        float bearing=1.-1.63*S(.255,.341,rho);
        q=hub+spin(rev*bearing*(1.-S(.46,.74,rho)))*d/ar/(1.+.14*u);
        glow+=gold*.48*G(rho-.291,.012)*G(age,.95);
        glow+=gold*G(r,.18)*(.24+.26*sin(t*8.));
    }else{
        // Ink descends the ledger's spine. Mountains open into the next shot.
        float edge=w.x+.025*(a-.5);
        float travel=S(2.29,3.69,t)-q.y;
        float part=S(-.16,.48,travel)*S(2.78,5.32,t);
        q.x-=sign(edge)*min(.166*part,.93*abs(edge));
        glow+=vec3(.89,.039,.017)*G(edge,.016+.027*part)*S(-.13,.01,travel);
        glow+=gold*G(edge,.09+.25*part)*part*.53;
        glow+=ice*.22*a*a;
    }
    vec2 px=.58/vec2(textureSize(sheet,0));
    vec3 col=texture(sheet,q).rgb;
    vec3 avg=.25*(texture(sheet,q+px).rgb+texture(sheet,q-px).rgb+
        texture(sheet,q+vec2(px.x,-px.y)).rgb+texture(sheet,q-vec2(px.x,-px.y)).rgb);
    col+=clamp((col-avg)*.62,vec3(-.047),vec3(.047));
    col=col*light+glow+gold*shimmer;
    col=mix(vec3(dot(col,vec3(.262,.661,.077))),col,1.059);
    col*=1.-.242*dot(D,D);
    col-=max(vec3(0.),col-.796)*.37;
    col+=.021*(texture(noiseMap,gl_FragCoord.xy/1024.+fract(vec2(5.76,11.28)*clock.z)).b-.5);
    if(n==18)col=mix(col,vec3(1.,.965,.883),pow(S(5.,5.96,t),2.));
    color=vec4(sat(col),1.);
}
