#version 330
// All light positions, occlusion boundaries & velocity masks are in negative space,
// independent of the final output. Distances are measured in fractions of height.
in vec2 uv;
out vec4 color;
uniform vec4 clock,cam,future;
uniform sampler2D sheet,after,noiseMap;
uniform int k;
const vec2 ar=vec2(1.77777778,1.);
const vec3 honey=vec3(1.,.667,.295), pearl=vec3(.75,.88,.99);
#define u clock.x
#define t clock.y
#define sec clock.z
#define sat(x) clamp(x,0.,1.)
#define S smoothstep
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float fog(vec2 p){return texture(noiseMap,p).r;}
float fine(vec2 p){return texture(noiseMap,p).g-.5;}
float bell(float x,float b){x/=b;return exp2(-x*x);}
vec2 project(vec2 v,vec4 camera){return camera.xy+rot(camera.w)*v/ar/camera.z;}
float bell(float x,float c,float b){return bell(x-c,b);}
float head(vec2 z){return 1.-S(.098,.101,length(z*vec2(1.,.941)));}
vec3 rain(vec2 q,vec3 base){
    // Uncover the defocused roof behind the moving, refracting drop.
    vec2 c=vec2(.4883,.547);
    vec2 h=ar*(q-c);
    float fall=max(0.,t-2.59);
    float dy=.76*fall*fall+.008*sin(t*3.)*S(.1,1.9,t);
    float lift=S(2.49,2.99,t);
    float neck=(1.-S(.107,.141,abs(h.x)))*S(.427,.457,q.y)*(1.-S(.647,.696,q.y));
    vec3 air=mix(texture(sheet,vec2(.415,q.y)).rgb,texture(sheet,vec2(.568,q.y)).rgb,sat(.5+h.x*5.));
    float matte=max(head(h),neck)*S(.427,.446,q.y);
    float lip=.434+.020*bell(h.x,0.,.069);
    matte*=S(lip-.005,lip+.003,q.y);
    air+=vec3(.37,.294,.17)*bell(q.y-lip,.002)*bell(h.x,0.,.064);
    base=mix(base,air,matte*S(2.58,2.81,t));
    vec2 p=h-vec2(0.,dy);
    float stretch=.095*sin(7.*fall)*lift;
    p*=vec2(1.+stretch,1.-stretch);
    vec2 pos=c+p/ar;
    vec3 r=texture(sheet,pos).rgb;
    vec2 curve=vec2(p.x,p.y+.002);
    float rim=length(curve);
    vec3 dome=texture(sheet,c+vec2(p.x,-.046-.37*(p.y+.047))/ar).rgb;
    float cap=lift*(1.-S(-.074,-.048,p.y));
    r=mix(r,dome*.64+vec3(.55,.56,.565)*bell(rim,.092,.0032),cap);
    r+=vec3(1.,.78,.44)*bell(p.x+.055-.014*sin(t*2.),.008)*bell(p.y-.012,.015)*.32;
    float mask=mix(max(head(p),neck*(1.-lift))*S(.435,.46,pos.y),1.-S(.096,.099,rim),lift);
    base=mix(base,r,mask);
    float seam=S(3.13,4.5,t);
    vec2 z=(uv-.5)*ar;
    float f=abs(z.x)+.16*abs(z.y)*(1.-seam);
    float gap=.037*seam*seam*seam;
    base*=1.-S(3.24,4.38,t)*.92;
    base+=honey*(.87*bell(f,.002+gap)+.11*bell(f,.004+gap*9.))*seam;
    return base;
}
vec3 world(vec2 D){
    vec2 q=project(D,cam);
    float rr=length(D);
    float a=fog(q*vec2(.53,.91)+vec2(-.042,.045)*t);
    float b=fog(q*vec2(1.13,1.44)+vec2(.03,.069)*t);
    float grain=texture(noiseMap,gl_FragCoord.xy/1024.+fract(vec2(5.76,11.28)*sec)).b-.5;
    float wisp=.69*a+.31*b;
    float beat=exp(-7.*fract(sec/0.75+.0001));
    vec3 ray=vec3(0.);
    float transmit=0.;
    float drift=0.;
    vec2 r=(q-.5)*ar;
    float rad=length(r);
    // Each space owns its projection law. One image-plane coordinate may
    // intersect a cylinder, a moving doorway, reflected water or a solid floor.
    if(k==2){
        float edge=q.x-(.501+.008*q.y);
        float door=1.-S(.795,.881,q.y);
        float d=.032*S(.23,4.65,t)*door;
        float ax=abs(edge);
        q.x-=sign(edge)*min(d,ax*.93)*(1.-S(.24,.355,ax));
        float god=bell(edge,.035+.153*u+.047*q.y);
        ray+=honey*god*(.05+.33*u)*(.24+1.3*wisp);
        ray+=vec3(1.,.86,.53)*bell(edge,.005+1.02*d)*(.95*u);
        ray+=pearl*wisp*wisp*bell(q.y,.748,.154)*.26;
        transmit=.76*(1.-S(.0,.52,t));
        ray+=honey*.73*bell(edge,.019)*(1.-S(.0,.59,t))/(1.-transmit);
        // The travellers move towards the vanishing point, trailing hems lag behind.
        vec2 g=q-vec2(.509,.877);
        float walk=(1.-S(.061,.099,abs(g.x+.039)))*S(.849,.879,q.y)*(1.-S(.962,1.,q.y));
        q+=walk*(g*.13*u+vec2(.00063*sin(7.*t+510.*q.x),.00122*cos(12.*t+103.*q.x)));
    }else if(k==3){
        vec2 v=ar*(q-vec2(.615,.323));
        vec2 f=rot(.52)*v;
        float channel=1.-S(.092,.315,abs(f.y));
        float bow=1.-S(.107,.185,length(vec2(f.x*.70,f.y)));
        float wake=sin(240.*abs(f.y)+57.*f.x+12.*t+3.*a);
        q+=vec2(-.073,.072)*(u-.5)*max(bow,channel*.74);
        q.y+=.0016*channel*(1.-bow)*wake;
        q.y+=.0034*channel*(1.-bow)*fine(q*vec2(2.,3.)+vec2(.061,-.128)*t);
        q.x+=.005*(1.-channel)*(wisp-.5);
        ray+=pearl*max(0.,wake)*channel*(1.-bow)*.041*S(.0,.08,-f.x);
        ray+=vec3(.83,.177,.047)*bell(f.y,.05,.09)*bow*.05;
    }else if(k==4){
        float upper=(1.-S(.14,.466,q.y))*(1.-S(.36,.925,q.x));
        float lower=S(.5,.93,q.y)*(1.-S(.25,.86,q.x));
        q.x+=.048*(upper-lower)*(u-.3);
        q.y-=.018*(lower+upper)*u;
        float shadow=fog(vec2((q.x+.26*q.y)*1.86-t*.027,.69));
        float shafts=bell(q.x-.55+.13*(q.y-.32),.188)*bell(q.y,.409,.29);
        ray+=vec3(1.,.842,.57)*shafts*(.046+shadow*.29)*(.49+wisp);
        ray+=pearl*bell(q.y,.418,.087)*.19*wisp;
        q.y+=S(.742,.859,q.y)*S(.48,.579,q.x)*fine(q*vec2(1.,3.)+vec2(.02,.15)*t)*.003;
    }else if(k==5||k==10||k==15||k==27){
        vec2 center=k==5?vec2(.495,.793):(k==15?vec2(.493,.254):(k==27?vec2(.503,.37):vec2(.5,.582)));
        vec2 m=(q-center)*ar;
        float rho=length(m);
        // Pinhole camera travelling down a circular shaft. Vary radial scale
        // by inverse projected range. The vortex has its own inertial frame.
        m=rot(-.19*u*(1.-S(.07,.66,rho)))*m;
        q=center+m/(ar*(1.+.28*u*S(.05,.49,rho)));
        ray+=honey*(.1+.12*beat)*a*a*bell(rho,.31,.25);
        if(k==10){q.y-=.013*a*u*S(.07,.38,rho);ray+=vec3(.48,.071,.025)*.54*wisp*wisp;}
        if(k==15)ray+=pearl*(.34+.56*u)*wisp*wisp;
    }else if(k==7){
        float near=S(.12,.50,abs(q.x-.5));
        q.x-=(q.x-.5)*.095*near*u;
        q.y+=.0018*fine(q*vec2(2.,3.)+vec2(.03,.071)*t)*S(.765,.86,q.y);
        ray+=pearl*bell(q.y,.625,.215)*.266*wisp*wisp;
        ray+=honey*bell(rad,.09,.245)*.155*u;
    }else if(k==8){
        float glare=bell(q.x-.14*q.y-.16-.498*u,.066);
        ray+=vec3(1.,.89,.69)*glare*(.34+.45*wisp)*.183*(1.-S(.45,.63,rad));
        ray+=honey*bell(q.x,.591,.002)*bell(q.y,.353+.223*u,.012)*.42;
    }else if(k==9){
        float whirl=(1.-S(.39,.68,rad));
        float ang=whirl*(.39*t+.83*u*u+.29*t*bell(rad,0.,.195));
        q=.5+rot(ang)*r*(1.+.025*a)/ar;
        ray+=honey*.23*pow(b,3.)*whirl;
    }else if(k>=11&&k<=28){
        // Relief through receding colonnades, flow fields and heat shimmer.
        float warp=S(.12,.84,rr)*(.12*u);
        q-=warp*r/ar;
        if(k==11||k==12||k==13){
            q.x+=.008*sin(q.y*13.+8.*t)*S(.44,.83,q.y)*a;
            if(k==12)q.y+=.011*sin(6.*t)*S(.096,.50,abs(q.x-.5));
            ray+=vec3(.51,.062,.018)*bell(q.y,.37+.62*u,.079)*wisp;
        }
        if(k==14||k==19||k==24||k==25){
            q.y+=fine(q*vec2(1.,4.)+vec2(.06,-.17)*t)*.009*S(.67,.85,q.y);
            ray+=pearl*.17*a*a;
        }
        if(k==16||k==20||k==26){
            q+=vec2(.0027*fine(q*1.6+vec2(.03,.42)*t),.005*(b-.5))*a;
            ray+=vec3(1.,.362,.068)*wisp*wisp*(.34+.29*beat);
        }
        if(k==17||k==18||k==28)ray+=pearl*.39*a*a;
        if(k==21)q.y-=.052*u*(1.-S(.37,.60,q.y));
        if(k==23)q=.5+rot(.17*u*bell(rad,.2,.38))*ar*(q-.5)/ar;
        if(k==25)q+=.033*(q-.5)*S(.0,.8,u);
        ray+=vec3(.99,.814,.592)*beat*.062;
    }else if(k==29){
        float far=S(.407,.631,q.x)*(1.-S(.69,.80,q.y)*(1.-S(.56,.642,q.x)));
        float gold=bell(q.x-.85+.19*(q.y-.5),.13);
        ray+=pearl*wisp*.246*far*S(.32,.872,q.y);
        float driftSky=S(.61,.72,q.x)*(1.-S(.733,.82,q.x))*S(.38,.73,q.y);
        q.x-=.035*driftSky*(u-.5);
        ray+=vec3(1.,.807,.57)*(.07+.23*wisp)*gold;
        q.x+=.017*(1.-far)*u;
    }else if(k==30){
        float lights=(1.-S(.605,.735,q.x))*S(.17,.42,q.y)*(1.-S(.66,.85,q.y));
        q.y+=lights*.069*u;
        q.x-=lights*(.021*u+.004*a);
        float cloth=S(.67,.746,q.x)*(1.-S(.831,.91,q.x))*S(.55,.894,q.y);
        q.x+=cloth*.011*(a-.5);
    }else if(k==31){
        vec2 v=(q-vec2(.498,.646))*vec2(1.778,2.37);
        float l=length(v);
        float ripple=sin(139.*l-15.*t)*bell(l,.18*max(t-.48,0.),.091)*(1.-S(.243,.302,l));
        q+=vec2(.006,.012)*ripple;
        drift=ripple;
        float steam=bell(q.x,.5,.159)*bell(q.y,.41,.17);
        ray+=pearl*pow(fog(q*vec2(2.,.85)+vec2(.049,.16)*t),3.)*.31*steam;
    }else if(k==32){
        vec2 m=(q-vec2(.5,.416))*ar;
        float d=length(m);
        float spin=(1.-S(.370,.391,d))*(.115*t-.154*t*step(.221,d));
        q=vec2(.5,.416)+rot(spin)*m/ar;
        float beam=fog(vec2(atan(m.y,m.x)*.35+.028*t,.54));
        ray+=honey*(.51+.7*beam)*bell(d,0.,.216+.12*u)*(.11+.27*beat+.24*u);
        q.y+=.004*fine(q*vec2(1.,3.)+vec2(.0,.112)*t)*S(.862,.916,q.y);
    }else if(k==33){
        q.x+=.016*(u-.5)*(1.-S(.34,.51,q.y));
        ray+=vec3(1.,.76,.46)*bell(q.x,.5,.23)*bell(q.y,.222,.32)*.31*a;
    }

    // Reconstruct at screen resolution with a four-diagonal detail residual.
    vec2 px=.58/vec2(textureSize(sheet,0));
    vec3 col=texture(sheet,q).rgb;
    vec3 low=(texture(sheet,q+px).rgb+texture(sheet,q-px).rgb+
       texture(sheet,q+vec2(px.x,-px.y)).rgb+texture(sheet,q+vec2(-px.x,px.y)).rgb)*.25;
    col+=clamp((col-low)*.62,vec3(-.047),vec3(.047));
    if(k==1)col=rain(q,col);
    if(k==6){
        vec2 h=(q-vec2(.437,.726))*vec2(1.6,1.78);
        float crimson=S(.16,.425,col.r-col.g);
        float soak=length(h)+.092*(fog(q*2.69)-.5)+.029*grain;
        float wet=1.-S(.063+.422*u,.14+.481*u,soak);
        float fiber=S(.0,.075,q.y-.517);
        col=mix(col,mix(vec3(.78,.62,.425)+.2*(col.r-.5),col,wet),crimson*fiber);
        col=mix(col,col*vec3(.927,.259,.153),fiber*wet*.63);
    }
    if(k==30||k==4||k==5||k==10||k==24){
        float hearth=S(.082,.275,col.r-col.b)*S(.26,.745,col.r);
        col+=hearth*honey*(.15+.158*sin(t*7.+fog(q*4.)*20.)+.085*beat);
    }
    if(k==31)ray+=vec3(1.,.9,.7)*max(0.,drift)*.14;
    col+=ray;
    col*=1.-transmit;
    if(k==34)col*=.43;
    // A matched occluding aperture, always sampling the next take with its
    // starting camera. The reverse passage uses the same world-space rule.
    if(k==2||k==5||k==8||k==9||k==10||k==31||k==32){
        float begin=k==2?.831:(k==31?.721:.795);
        if(u>begin){
            vec2 anchor=vec2(.5);
            if(k==5)anchor=vec2(.495,.793);
            if(k==10)anchor=vec2(.5,.582);
            if(k==31)anchor=vec2(.523,.638);
            if(k==32)anchor=vec2(.50,.416);
            vec2 delta=D-rot(-cam.w)*((anchor-cam.xy)*ar)*cam.z;
            float p=(u-begin)/(1.-begin);
            float R=length(delta);
            if(k==2)R=abs(delta.x);
            float iris=1.4*p*p*p+.022*p;
            float edge=R-iris+.043*(a-.5)*p;
            float aperture=(1.-S(-.092,.06,edge))*S(.0,.29,p);
            vec2 v=project(D*(.91+.09*p),future);
            vec3 look=texture(after,v).rgb;
            col=mix(col,look,aperture);
            col+=honey*bell(edge,0.,.039+.052*p)*.22*sin(3.14159*p);
        }
    }
    if(k==28||k==29){
        float flash=k==28?S(.55,1.,u):1.-S(0.,.86,t);
        col=mix(col,vec3(1.,.965,.883),flash*flash);
    }
    if(k==33)col*=1.-S(3.63,4.54,t);
    // Local contrast, cool toe, warm roll-off and output-sized moving grain.
    float luma=dot(col,vec3(.262,.661,.077));
    col=mix(vec3(luma),col,1.066);
    col+=vec3(-.011,.001,.009)*(1.-S(.01,.42,luma));
    col*=1.-.245*dot(D,D);
    col-=max(vec3(0.),col-.797)*.28;
    col+=grain*.022;
    return sat(col)*clock.w;
}
void main(){color=vec4(world((uv-.5)*ar),1.);}
