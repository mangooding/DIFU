#version 330
in vec2 v;
in vec4 tint;
in float detail;
uniform int kind;
out vec4 color;
void main(){
    float d=dot(v,v);
    color=tint;
    if(kind==3){
        float stamp=step(.51,v.x)*step(.24,v.y)*step(v.x,.83)*step(v.y,.75);
        float rules=step(.67,fract(9.*v.x))*step(abs(v.y),.71)*step(abs(v.x),.88);
        color.rgb*=1.-.42*rules;
        color.rgb=mix(color.rgb,vec3(.64,.071,.03),stamp*.93);
    }else if(kind==4){
        float x=abs(v.x)+.13*v.y*v.y+.06*v.y;
        color.a*=1.-smoothstep(.79,.89,x);
        color.rgb*=detail*(.48+.57*smoothstep(-1.,.71,v.y));
        color.rgb+=vec3(.62,.59,.46)*exp(-8.*dot(v-vec2(0.,.607),v-vec2(0.,.607)));
    }else if(kind==7||kind==8){
        color.a*=1.-smoothstep(.68,1.,d);
        color.rgb*=.45+.39*d+.64*(1.-smoothstep(-.87,-.55,v.y));
        color.rgb+=vec3(.51)*exp(-36.*dot(v+vec2(.23,.6),v+vec2(.23,.6)));
    }else if(kind==6){
        color.a*=1.-smoothstep(.21,1.,length(vec2(v.x,v.y-.44*(v.x*v.x-.25))));
    }else color.a*=max(0.,exp(-3.45*d)-.025);
}
