import {Quaternion,Vector3} from 'three'

// Shoulder elevation / opening plane / elbow swivel / flexion / wrist / curl.
// Angles are defined in the common bind frame, mirrored for the opposite arm.
const shapes={
 a:[5,55,2,12,3,6], b:[27,58,3,28,18,8], c:[47,16,21,53,16,10],
 d:[66,78,24,23,13,6], e:[83,83,22,13,-12,5], f:[103,75,45,17,9,6],
 g:[124,63,55,27,23,5], h:[136,53,51,18,-17,7], i:[74,28,6,16,18,9],
 j:[44,3,-38,76,-24,14], k:[62,80,80,83,-17,8], l:[45,79,-28,82,35,10],
 m:[19,44,-54,99,13,24], n:[57,54,-52,101,-33,13], o:[89,44,17,66,28,5],
 p:[72,11,7,10,-31,22], q:[89,80,77,88,29,23], r:[26,27,9,114,12,27],
 s:[68,68,-3,89,-29,27], t:[86,10,13,32,-16,8], u:[43,41,44,100,24,11],
 v:[115,22,29,13,18,7], w:[56,12,16,15,-27,24], x:[16,71,-37,40,-22,8],
 y:[80,52,8,40,22,9], z:[94,61,54,57,10,13]
}
export const styles=['芭蕾','古典舞','现代舞','爵士','律动','机械舞']
// A column in the paired scores is a two-beat gesture. Sixteen beats per phrase.
const scores=[
 [['天鹅舒翼',72,'abdefedb','abdefedb'],['月下圆舞',80,'bcigghfe','fedbbcig'],['绸带回旋',76,'bcegvoic','gvoicbce'],['双臂五位',68,'abcyhgeb','abcyhgeb'],['侧倾延展',84,'dghfeabc','eabcdghf'],['轻羽交替',94,'degycedb','ycedbdeg']],
 [['云手',84,'bjyoftic','ofticbjy'],['水袖',72,'abcoygva','deacihfd'],['兰花拂面',76,'mjouvzyb','dbbcyibd'],['揽月',88,'bcivhgfo','gbbyzohg'],['翻腕亮相',104,'xlkeiogu','euxlkeio'],['飞天',92,'dghzkoec','ycbdeghz']],
 [['潮汐',78,'axyfojcb','xyfojcba'],['折叠',96,'irmluqkb','imnsrmkb'],['螺旋',86,'bjygkolx','xolkygbj'],['镜像延迟',108,'bifhlxuc','ucbifhlx'],['向光',72,'abctvhov','axdbcivy'],['失重',90,'zfosklba','bzkefous']],
 [['聚光灯',116,'xkexpgkd','xekxkpfg'],['切分摆臂',124,'eqmqxsdb','xsdbeqmq'],['复古摇摆',120,'bmcbpxle','pxlebmcb'],['扇形开合',110,'acnyqefx','bcnyqedx'],['斜线定格',128,'xgvxkpel','kpelxgvx'],['肩线律动',114,'rlserksu','ukrlserk']],
 [['肩波',92,'abdkqzfl','flabdkqz'],['手腕波浪',86,'yclkzyti','ityzklcy'],['左右摇摆',102,'xwriumpb','umpbxwri'],['节拍推掌',116,'rprwcrpt','wcrprptr'],['回弹',104,'mqkrwrsl','lsrwrkqm'],['交错涌动',98,'bstvoglc','voglcbst']],
 [['直角矩阵',108,'lkqskqle','sqklqkes'],['电流传导',118,'auqkspty','sptyauqk'],['齿轮锁定',106,'xrrpsqke','ekqsrprx'],['定点脉冲',126,'wprqklsq','klsqwprq'],['镜框',100,'lknjseqk','qksjnelk'],['分段复位',112,'qkpslrxk','kqelrwxs']]
]
export const repertoire=scores.flatMap((group,style)=>group.map(([name,bpm,right,left],i)=>({
 name,style,bpm,right,left,index:style*6+i,seconds:16*60/bpm
})))
const tau=Math.PI*2,rad=tau/360
function interp(score,phase,snap){
 const n=Math.floor(phase),t=phase-n
 const a=shapes[score[n%8]],b=shapes[score[(n+1)%8]]
 const x=Math.min(1,t*snap),f=x*x*(3-2*x)
 return a.map((v,k)=>v+(b[k]-v)*f)
}
const xAxis=new Vector3(1,0,0),yAxis=new Vector3(0,1,0),zAxis=new Vector3(0,0,1)
function turn(axis,deg){return new Quaternion().setFromAxisAngle(axis,deg*rad)}
const basis=new WeakMap()
function axes(rig){
 if(!basis.has(rig))basis.set(rig,new Map(rig.bones.map((b,i)=>[b.name,new Quaternion().setFromRotationMatrix(rig.skeleton.boneInverses[i]).normalize()])))
 return basis.get(rig)
}
export function poseAt(rig,d,time){
 const out=new Map(),axesByName=axes(rig)
 function set(name,q){
    const basis=axesByName.get(name)
    out.set(name,basis.clone().multiply(q).multiply(basis.clone().invert()).normalize())
 }
 const u=(time/d.seconds%1+1)%1
 const beat=u*16,p=u*tau,phi=d.index*.73
 const snap=[1,1.06,1.18,1.6,1.27,2.65][d.style]
 const pulse=Math.cos(beat*tau),swing=Math.sin(2*p+phi)
 const soft=d.style<3
 const lean=(d.style===2?8:4)*swing
 const spin=(d.style===5?5:9)*Math.sin(2*p+phi+.5)
 const dip=(soft?3:1.8)*Math.cos(p*4)+(soft?.5:2.3)*pulse
 set('lumbar',turn(yAxis,lean*.49).multiply(turn(zAxis,spin*.45)))
 set('thorax',turn(zAxis,spin*.55).multiply(turn(yAxis,lean*.51)).multiply(turn(xAxis,dip)))
 set('neck',turn(zAxis,spin*.6).multiply(turn(xAxis,-dip*.6)))
 set('head',turn(zAxis,Math.sin(2*p+phi+1.1)*15).multiply(turn(yAxis,-lean*1.1)).multiply(turn(xAxis,5*Math.sin(4*p+.6))))
 for(const [side,sign,score] of [['R',1,d.right],['L',-1,d.left]]){
   const [lift,open,swivel,flex,wrist,grip]=interp(score,8+beat/2,snap)
   const follow=interp(score,8+beat/2-.085,snap)
   const ripple=Math.sin(8*p+sign*.6+phi),lag=Math.sin(8*p+phi-1.05*sign)
   const shrug=lift*.057+(soft?1.4:3.4)*ripple
   set('clavicle.'+side,turn(yAxis,sign*shrug))
   const axis=new Vector3(-Math.cos(open*rad),sign*Math.sin(open*rad),0)
   // Bound inward rotation continuously when both forearms approach the midline.
   const twist=swivel<0?24*Math.tanh(swivel/24):swivel
   set('upper_arm.'+side,turn(axis,lift-shrug*.64+2*ripple).multiply(turn(zAxis,-sign*twist)))
   set('forearm.'+side,turn(xAxis,-.68*flex-.32*follow[3]-2*lag))
   set('forearm_roll.'+side,turn(zAxis,sign*(wrist*.48+lag*14)))
   set('hand.'+side,turn(xAxis,follow[4]+7*lag).multiply(turn(yAxis,sign*(9*Math.sin(p*6+phi)+3*pulse))))
   for(const [finger,k] of ['index','middle','ring','little','thumb'].entries()){
     for(let j=1;j<=3;j++){
       const curl=(grip+3*Math.sin(8*p-finger*.55-j*.3))*(k==='thumb'?.4:.83+finger*.085)
       out.set(k+'.0'+j+'.'+side,turn(zAxis,curl))
     }
   }
 }
 return out
}
