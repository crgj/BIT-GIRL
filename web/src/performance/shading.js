// Positions and textile fields are stored in bind space. Lighting is in world space.
export const skinVertex=`
#ifdef WORKSHOP
uniform int kind;
uniform vec3 shellShift;
varying vec3 viewLocal;
#endif
#if defined(VESSEL) || defined(STRAND)
attribute vec4 dynamics;
#endif
#ifdef STRAND
uniform highp sampler2D modes;
#endif
#ifdef VESSEL
varying vec4 course;
#endif
attribute vec4 point, joints, blends, paint, nAO;
uniform vec4 qReal[48], qDual[48];
varying vec3 pos, bind, nn, bn;
varying vec4 fields;
varying vec2 coord;
varying float station;
vec3 rotateQ(vec4 q,vec3 p){return p+2.*cross(q.xyz,cross(q.xyz,p)+q.w*p);}
void main(){
 vec4 base=qReal[int(joints.x)];
 vec4 q=base*blends.x,d=qDual[int(joints.x)]*blends.x;
 for(int k=1;k<4;k++){
    int id=int(joints[k]);
    float weight=blends[k]*(dot(base,qReal[id])<0.?-1.:1.);
    q+=qReal[id]*weight; d+=qDual[id]*weight;
 }
 float inv=inversesqrt(dot(q,q));q*=inv;d*=inv;
 bind=(point.xyz-.5)*1.28+vec3(0.,0.,.56);
 #ifdef STRAND
 int id=int(dynamics.x*65535.+.5);
 vec4 mode=texelFetch(modes,ivec2(id%128,id/128),0);
 float t=dynamics.y;
 vec2 flex=16.*t*t*(1.-t)*(1.-t)*(mode.xy+(2.*t-1.)*mode.zw);
 vec2 lateral=(2.*dynamics.zw-1.)*flex.x;
 bind+=vec3(lateral.x,flex.y,lateral.y);
 #endif
 #ifdef VESSEL
 course=dynamics;
 #endif
 bn=normalize(nAO.xyz*2.-1.);
 nn=rotateQ(q,bn);
 pos=rotateQ(q,bind)+2.*(q.w*d.xyz-d.w*q.xyz+cross(q.xyz,d.xyz));
 coord=uv;
 fields=paint; station=point.w*1024.;
 #ifdef WORKSHOP
 viewLocal=(inverse(modelMatrix)*vec4(cameraPosition,1.)).xyz;
 if(kind==1)pos+=shellShift;
 #endif
 gl_Position=projectionMatrix*modelViewMatrix*vec4(pos,1.);
}`
export const surface=`
#ifdef WORKSHOP
uniform float workGrade;
varying vec3 viewLocal;
#endif
uniform int kind,finish;
uniform sampler2D normalTex,twill;
uniform vec3 lamp[8],lampColor[8],across[8],upLamp[8];
uniform vec2 halfSize[8];
uniform float flow,reveal;
#ifndef WORKSHOP
uniform vec4 spot; // centre and radius in framebuffer pixels, expansion phase
#endif
#ifdef VESSEL
varying vec4 course;
#endif
varying vec3 pos, bind, nn, bn;
varying vec4 fields;
varying vec2 coord;
varying float station;
float hash(vec3 p){
 p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
float noise3(vec3 p){
 vec3 d=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 vec2 v=vec2(0,1);
 return mix(mix(mix(hash(d),hash(d+v.yxx),f.x),mix(hash(d+v.xyx),hash(d+v.yyx),f.x),f.y),
  mix(mix(hash(d+v.xxy),hash(d+v.yxy),f.x),mix(hash(d+v.xyy),hash(d+v.yyy),f.x),f.y),f.z);
}
vec3 tangentNormal(vec3 n,vec2 t,vec3 s){
 vec3 a=dFdx(pos),b=dFdy(pos);
 vec2 dx=dFdx(t),dy=dFdy(t);
 vec3 p=cross(b,n),q=cross(n,a);
 vec3 tx=p*dx.x+q*dy.x,ty=p*dx.y+q*dy.y;
 float inv=inversesqrt(max(1e-22,max(dot(tx,tx),dot(ty,ty))));
 return normalize(n+s.x*tx*inv+s.y*ty*inv);
}
float twillPattern(){
 vec3 f=pow(abs(normalize(bn)),vec3(7.)); f/=max(.0001,f.x+f.y+f.z);
 vec3 xyz=bind*29.;
 return dot(f,vec3(texture2D(twill,xyz.yz).r,texture2D(twill,xyz.xz).r,texture2D(twill,xyz.xy).r));
}
vec3 filmic(vec3 c){
 c=max(vec3(0.),c);
 return pow(c/(c+.62)*1.24,vec3(.49));
}
void main(){
 vec3 N=normalize(nn)*(gl_FrontFacing?1.:-1.);
 #ifdef WORKSHOP
 vec3 V=normalize(viewLocal-pos);
 #else
 vec3 V=normalize(cameraPosition-pos);
 #endif
 float gaze=abs(dot(N,V));
 float edge=pow(1.-clamp(gaze,0.,1.),3.);
 float seed=fields.x,under=fields.y;
 float ao=clamp(fields.w,0.,1.), alpha=1.;
 float rough=.28,gloss=.24;
 vec3 base=vec3(.024,.027,.035),emit=vec3(0.);
 #ifdef VESSEL
 // Axial distance in metres. Moving plasma fronts, two sets of finer streaks,
 // and a softer transmitted caustic on the transparent wall.
 float path=course.x-flow*.205+.019*course.w;
 vec2 radial=course.yz*2.-1.;
 float phase=fract(path/.128);
 float tip=min(phase,1.-phase);
 float wave=exp(-tip*tip*570.)+.56*exp(-abs(fract(phase+.36)-.195)*10.);
 float fine=noise3(vec3(radial*2.6,path*143.));
 float spiral=dot(radial,vec2(sin(path*99.),cos(path*99.)));
 float sparkle=smoothstep(.57,.85,fine)*smoothstep(-.32,.76,spiral);
 float plasma=wave*(.81+.57*fine)+.74*sparkle;
 #else
 float plasma=0.;
 #endif
 if(kind==1){
    vec3 detail=texture2D(normalTex,coord*3.8).xyz*2.-1.;
    N=tangentNormal(N,coord,detail*.075);
    float grain=noise3(bind*46.);
    base=mix(vec3(.305,.296,.342),vec3(.443,.43,.50),grain);
    gloss=.70;rough=.191+grain*.026;
 }else if(kind==3){
    float t=twillPattern();
    float cloth=pow(clamp(t,0.,1.),2.);
    base=vec3(.004,.004,.005)+vec3(.034,.033,.033)*cloth;
    rough=.46-.19*t;gloss=.085+.095*cloth;
 }else if(kind==2||kind==21){
    base=vec3(.61,.64,.72);gloss=.41;rough=.22;
    if(kind==21)alpha=.72+.26*edge;
 }else if(kind==4||kind==5||kind==6){
    base=vec3(.87,.89,.97)*(kind==4?.013:kind==5?.004:.036);
    rough=kind==5?.52:.285;gloss=kind==5?.051:.175;
 }else if(kind==7){
    base=vec3(.40,.438,.556);gloss=.61;rough=.16;
    alpha=mix(.85,.51,seed)+.17*edge;
 }else if(kind==8){
    base=vec3(.025,.154,.58);gloss=.96;rough=.09;
    alpha=clamp(.14+.58*edge,.14,.87);
    emit=vec3(.018,.50,1.32)*plasma*(1.-edge)*1.12;
 }else if(kind==9){
    base=vec3(.0009,.006,.046);gloss=.38;rough=.226;
 }else if(kind==10){
    #ifdef VESSEL
    float layer=clamp(gaze*1.38-.22,0.,1.);
    vec3 blue=mix(vec3(.0008,.005,.063),vec3(.004,.074,.56),layer);
    blue+=vec3(.004,.057,.29)*fine;
    base=mix(blue,vec3(.001,.002,.024),edge);
    emit=(blue*.42+(vec3(.023,.82,3.7)+vec3(.54,1.2,.6)*smoothstep(.72,1.25,plasma))*plasma)*layer;
    gloss=.37;rough=.17;
    #endif
 }else if(kind>=11&&kind<=13){
    // Match the three milk() lobes in surfaces.py. Raster transmittance approximates forward scatter.
    vec3 lobe=kind==11?vec3(.16,.41,.115):kind==12?vec3(.085,.31,.132):vec3(.053,.29,.15);
    base=mix(vec3(.45,.407,.404),vec3(.772,.731,.709),smoothstep(.02,.39,seed));
    base=mix(base,vec3(.921,.887,.871),smoothstep(.39,.73,seed));
    base=mix(base,vec3(.95,.926,.918),smoothstep(.73,.99,seed));
    rough=mix(.17,.34,seed);gloss=lobe.y;
    emit=vec3(.94,.86,.965)*lobe.z+.065*edge;
    alpha=1.-lobe.x*(1.-edge);
    ao=.21+.79*ao;
 }else if(kind==14){
    base=mix(vec3(.50,.522,.64),vec3(.89,.845,.797),under);
    gloss=.65;rough=.162+noise3(bind*29.)*.07;
    alpha=mix(.52+.36*edge,.925,under);
    ao=.12+.88*ao;
 }else if(kind==15){
    float h=fract(station*.032);
    float lock=smoothstep(.04,.052,h)*(1.-smoothstep(.116,.13,h));
    base=mix(vec3(.08,.092,.121)+.068*sin(3.14*h),vec3(.43,.45,.5),lock);
    ao=.46;rough=.37;gloss=.21;alpha=.94+.06*edge;
 }else if(kind==16){
    base=vec3(.073,.085,.106);emit=base*.07;gloss=.415;rough=.253;alpha=.848+.152*edge;
 }else if(kind==17){
    base=vec3(.031,.039,.056);emit=base*.014;gloss=.415;rough=.195;alpha=.96+.04*edge;
 }else if(kind==18){
    base=vec3(.44,.454,.513);rough=.226;gloss=.415;alpha=.81+.19*edge;
 }
 if(kind>=3&&kind<=6)base=mix(base,vec3(.36,.38,.44),smoothstep(.30,.76,seed));
 if(kind==2||kind==7||kind==14)base=mix(base,vec3(.015,.016,.02),smoothstep(.31,.75,fields.z));
 // The ignition front follows the undeformed body. Vessels lead the fibre and shell fronts.
 float arc=0., ion=0., coverage=finish==1?0.:1.;
 #ifndef WORKSHOP
 if(finish==0 && reveal<1.){
    float r=length((bind-vec3(0.,-.045,.65))*vec3(.61,.54,1.));
    float spread=.044*noise3(bind*24.)+.018*noise3(bind*98.);
    float delay=kind==8||kind==10?-.055:kind==1?.026:kind==3?.013:0.;
    float d=mix(-.126,.79,reveal)-r+spread+delay;
    coverage=smoothstep(-.012,.031,d);
    float speck=noise3(bind*vec3(410.,410.,565.));
    float tracer=smoothstep(.54,.87,speck)*exp(-abs(d+.03)*24.);
    float contour=exp(-abs(d)*172.)+.34*exp(-abs(d-.03)*310.);
    arc=(contour+tracer*2.6)*(.46+.54*edge+.5*speck);
    ion=exp(-abs(d)*31.)*(.44+edge+.5*speck);
 }else if(finish==1 && spot.w>0.){
    // Only shade fragments of the actual model. Distort the boundary at two
    // scales, leaving a fully resolved centre and a soft falloff into clay.
    vec2 uv=(gl_FragCoord.xy-spot.xy)/spot.z;
    float radius=length(uv);
    if(radius<1.22){
       float warp=.38*(noise3(vec3(uv*3.4,spot.w))-.5)
                 +.16*(noise3(vec3(uv*8.7,spot.w*1.6))-.5);
       float d=radius+warp*smoothstep(.22,.72,radius);
       coverage=smoothstep(0.,.72,spot.w)*(1.-smoothstep(.30,.94,d));
       float ice=smoothstep(.54,.89,noise3(bind*485.));
       float band=exp(-abs(d-.71)*14.)*spot.w;
       arc=band*(.034+.56*ice);
       ion=band*(.24+.41*edge);
    }
 }
 #endif
 if(coverage<1.){
    base=mix(vec3(.46,.50,.57),base,coverage);
    rough=mix(.51,rough,coverage);gloss=mix(.12,gloss,coverage);
    alpha=mix(1.,alpha,coverage);emit*=coverage;
 }
 emit+=vec3(.11,1.17,3.6)*arc+vec3(.012,.12,.52)*ion;
 if(finish==2){base=vec3(.023,.052,.083);rough=.48;gloss=.09;alpha=1.;emit=vec3(.015,.022,.038);}
 vec3 R=reflect(-V,N);
 vec3 light=vec3(.182,.193,.226)*(.74+.21*N.z);
 vec3 spec=vec3(.014,.018,.027)*(.6+.4*R.z);
 for(int i=0;i<8;++i){
   vec3 L=lamp[i]-pos;
   vec3 X=across[i],Y=upLamp[i],Z=cross(X,Y);
   float d2=max(dot(L,L),.0001);
   vec3 l=L*inversesqrt(d2);
   vec3 energy=lampColor[i];
   float facing=max(dot(l,Z),0.);
   vec2 box=halfSize[i];
   float lambert=clamp(dot(N,l)+.12,0.,1.);
   light+=energy*facing*lambert/(9.87*(d2+box.x*box.y*.67));
   float a=dot(R,Z);
   if(a>.001&&facing>0.){
      vec3 hit=R*dot(L,Z)/a-L;
      vec2 sep=vec2(dot(hit,X),dot(hit,Y));
      float blur=(rough*rough+.008)*sqrt(d2)*.91;
      vec2 r=abs(sep)-box;
      vec2 b=(vec2(1.)-smoothstep(vec2(-blur),vec2(blur),r));
      float gain=box.x*box.y/(box.x*box.y+blur*blur);
      spec+=b.x*b.y*energy*gain/(12.566*box.x*box.y);
   }
 }
 float visibility=.085+.915*pow(ao,.72);
 vec3 c=base*light*visibility*(kind==1?.423:kind>=11&&kind<=13?.455:kind==14?.365:.406)+spec*gloss*(kind==1?.039:.022+.125*edge)*(.05+.95*ao)+emit*.81;
 c+=edge*(.008+.041*base)*(.27+.73*ao);
 if(kind==8)alpha+=min(.75,.3*length(spec*.041));
 gl_FragColor=vec4(filmic(c),clamp(alpha,0.,1.));
 gl_FragColor.rgb+=arc*vec3(.25,.54,.78)+ion*vec3(0.,.045,.16);
 #ifdef WORKSHOP
 if(workGrade>0.)gl_FragColor.rgb=c*workGrade;
 #endif
}`
