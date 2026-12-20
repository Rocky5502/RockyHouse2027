"""Concept study only. Coordinates in metres from front left, depth positive."""
import ezdxf,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
from textwrap import wrap
c=Canvas('House.pdf',pagesize=landscape(A3))
cad=ezdxf.new('R2010',setup=True);cad.units=6;m=cad.modelspace()
ink='#203837';red='#a34f33';oak='#d8b78d';sage='#d7e5dc';blue='#cce2e4';paper='#fbfaf6'
boxes=[]
def box(x,y,z,w,d,h,color,group):
 boxes.append([x,y,z,w,d,h,color,group])
def txt(x,y,t,size=12,color=ink,font='Helvetica',align='left'):
 c.setFillColor(HexColor(color));c.setFont(font,size)
 (c.drawString if align=='left' else c.drawCentredString)(x*mm,(297-y)*mm,t)
def page(n,title,notes,scale=50):
 global S,X,Y,O,N
 S=1000/scale;X=112 if n==0 else 95;Y=48 if n else 34;O=n*30;N=n
 txt(17,14,'HOUSE     /     DESIGN STUDY                                       01     DEC 2026'.replace('01     DEC','21     DEC'),10,red,'Helvetica-Bold')
 txt(17,27,title,26,ink,'Times-Bold')
 txt(285,24,'A0%d     /     %s'%(n,'1 : '+str(scale)+'   AT A3' if n<3 else 'DIAGRAM'),12,red,'Helvetica-Bold')
 y=53
 for head,body in notes:
  txt(285,y,head,16,ink,'Times-Bold');y+=8
  for l in wrap(body,48):txt(285,y,l,12);y+=6
  y+=11
 txt(17,288,'CONCEPT ONLY     /     NOT FOR PERMIT OR CONSTRUCTION                                      Dimensions in metres. Confirm survey, road reserve and levels.',11,red,'Helvetica-Bold')
def line(x,y,a,b,col=ink,lw=.45,layer='Detail'):
 c.setLineWidth(lw*mm);c.setStrokeColor(HexColor(col));c.line((X+x*S)*mm,(297-Y-y*S)*mm,(X+a*S)*mm,(297-Y-b*S)*mm)
 if layer not in cad.layers:cad.layers.add(layer)
 m.add_line((O+x,-y),(O+a,-b),dxfattribs={'layer':layer})
def rect(x,y,w,d,color=paper,layer='Furniture',lw=.24):
 c.setFillColor(HexColor(color));c.rect((X+x*S)*mm,(297-Y-y*S)*mm,w*S*mm,-d*S*mm,fill=1,stroke=0)
 for i,j,a,b in [(x,y,x+w,y),(x+w,y,x+w,y+d),(x+w,y+d,x,y+d),(x,y+d,x,y)]:line(i,j,a,b,ink,lw,layer)
def label(x,y,t,size=11,col=ink):
 txt(X+x*S,Y+y*S,t,size,col,'Helvetica-Bold','center')
 m.add_text(t,height=size*.3/S,dxfattribs={'layer':'0'}).set_placement((O+x,-y),align=ezdxf.enums.TextEntityAlignment.CENTER)
def dim(x,y,a,b,t):
 line(x,y,a,b,red,.24)
 for u,v in [(x,y),(a,b)]:line(u-.12,v+.12,u+.12,v-.12,red,.3)
 label((x+a)/2 if y==b else x-.55,(y+b)/2-.1,t,10,red)
page(0,'The garden approach',[
('Plot assumption','13 x 26 m gives 338 m². The road follows the short side. Owner reports north at the top. Replace this rectangle with surveyed corners.'),
('Arrival','A 3 x 5.4 m parking bay sits beside a 1.4 m walk. Test the gate and turning path with the actual road width and vehicle.'),
('Building position','Allow 6 m in front, 2.5 m each side and 9.5 m behind. These are design choices. Confirm legal clearances including eaves.'),
('Area check','84 m² per level and 168 m² gross overall. The footprint covers 24.9% of the assumed plot. The simple area ratio is 0.50 before local counting rules.'),
('Water and services','Survey flood marks and the road drain. Reserve rear space for utilities until the engineer checks sewer or septic options and water sources.')],120)
rect(0,0,13,26,'#eef2e9');rect(0,-1.45,13,1.45,'#e4e3de');label(6.5,-.5,'ROAD  (symbolic)')
rect(.7,.3,3,5.4);label(2.2,3,'Car');rect(6.85,0,1.4,6,oak);rect(2.5,6,8,10.5,paper)
label(6.5,11,'8 x 10.5 m');label(6.5,12,'Two levels');label(6.5,21,'Rear garden');dim(-.8,0,-.8,26,'26');dim(0,26.6,13,26.6,'13')
label(10.6,3,'Garden');label(-5,2,'N   /   TOP',11,red)
for x,y in [(11,4.5),(2,23),(10,19),(9,24)]:
 for r in [1,.68,.29]:c.setStrokeColor(HexColor('#829780'));c.circle((X+x*S)*mm,(297-Y-y*S)*mm,r*S*mm)
c.showPage()
def wall(x,y,L,v=False,gaps=(),ext=False):
 t=.2 if ext else .12
 def part(i,j,h,z,color):
  if j<=i:return
  a,b,w,d=(x-t/2,y+i,t,j-i) if v else (x+i,y-t/2,j-i,t)
  box(a,b,Z+z,w,d,h,color,N)
  if z==0:rect(a,b,w,d,ink,'Walls')
 p=0
 for i,j,k in gaps:
  assert p<=i<j<=L
  part(p,i,3,0,'#eee9dc')
  if k=='w':
   part(i,j,.9,0,'#eee9dc');part(i,j,1.4,.9,'#53787b')
   a,b=(x,y+i) if v else (x+i,y)
   line(a,b,x if v else x+j,y+j if v else y,blue,2.2,'Window')
  elif k=='d':
   a,b=(x,y+i) if v else (x+i,y)
   line(a,b,x if v else x+j,y+j if v else y,red,.55,'Threshold')
   if ext:part(i,j,2.3,.001,'#935939')
  part(i,j,.7,2.3,'#eee9dc');p=j
 part(p,L,3,0,'#eee9dc')
def item(x,y,w,d,h=.55,color=oak):
 rect(x,y,w,d,color);box(x,y,Z,w,d,h,color,N)
def bed(x,y,w):
 item(x,y,w,2,.48,'#e5dece')
 for a in [x+.08,x+w/2+.04]:rect(a,y+1.48,w/2-.12,.42)
 line(x,y+1.35,x+w,y+1.35)
def bath(x):
 item(x+.15,5.95,.85,.85,.05,blue);item(x+(1.2 if x==6 else .2),4.68,.5,.65,.42,paper);item(x+1.2,6.32,.6,.5,.8,paper)
for N in [1,2]:
 up=N==2;Z=3.2*int(up)
 page(N,'First floor   /   Bedrooms' if up else 'Ground floor   /   Family rooms',[
 ('Private landing','The stair opens to a front landing with a desk. A short hall connects all three bedrooms. There is no second kitchen or lounge.'),
 ('Room sizes','Front bedroom 5.5 x 3 m. Rear bedrooms 4.2 x 3.5 and 3.8 x 3.5 m. Dimensions refer to planning zones before wall deductions.'),
 ('Shared bathrooms','Both open from the hall. The west one stacks over the ground bath. Check a separate waste route for the east one above dining.'),
 ('Future office','The stair position allows further study. Check privacy, independent escape, structural capacity and office approval before adding a level.')] if up else [
 ('One family space','Place the sofa under the front window facing a low table. Keep the route to the stair clear. Four seats fit by the kitchen.'),
 ('Ground bedroom','The southwest room has a 4.2 x 3.5 m planning zone. The shared shower is just outside. Check a step-free route and grab rails.'),
 ('Vastu preferences','With north at the road, use the northeast for prayer and the southeast for cooking. The bed head faces south. Recheck after survey.'),
 ('Reading both plans','Dark walls, blue windows and rust thresholds. Doors show openings only. Test swings and clear widths. Stair treads are symbolic.'),
 ('Street elevation','White render, charcoal shades and a timber screen give the entry a quiet Chinese influence.')])
 dim(0,-.55,8,-.55,'8.00');dim(-.6,0,-.6,10.5,'10.50');dim(0,11,4.2,11,'4.20');dim(4.2,11,8,11,'3.80')
 for a,b in [(0,3),(3,7),(7,10.5)]:dim(9,a,9,b,str(b-a))
 label(4,-.99,'ROAD SIDE   /   NORTH',9,red)
 for x,y,w,d in ([(0,0,8,3),(2.5,3,5.5,4),(0,7,8,3.5)] if up else [(0,0,8,10.5)]):box(x,y,Z-.2,w,d,.2,'#abaaa2',N)
 wall(0,.1,8,False,[(.65,2.25,'w'),(3.4,5.9,'w')] if up else [(.65,3.45,'w'),(4.5,5.7,'d'),(6.7,7.5,'w')],True)
 wall(0,10.4,8,False,[(2.85,3.85,'w')]+([] if up else [(4.35,5.25,'d')])+[(5.5,6.8,'w')],True)
 for x in [.1,7.9]:wall(x,0,10.5,True,[(1,2,'w'),(5.4,6.2,'w'),(8,9.3,'w')],True)
 wall(0,7,8,False,[(3,4,'d'),(4.55,5.55,'d')]);wall(4.2,7,3.5,True)
 wall(2.5,3,4,True);wall(2.5,4.5,2);wall(4.5,4.5,2.5,True,[(.18,1.13,'d')]);bath(2.5);label(3.5,5.8,'Bath 1' if not up else 'Bath 2')
 for i in range(10):
  for j in range(2):
   rect(.23+j*1.1,3+i*.28,1.05,.28,'#edeae2')
   if not up:box(.23+j*1.1,3+i*.28,.16*(i if not j else 19-i),1.05,.28,.16,'#ba9672',1)
 rect(.23,5.8,2.15,1);label(1.3,6.37,'Down' if up else 'Up')
 if not up:box(.23,5.8,1.44,2.15,1,.16,oak,1)
 bed(.89,8.18,1.8);item(3.53,8.28,.55,1.8,2);label(1.69,7.75,'Bedroom 3' if up else 'Bedroom 1')
 if up:
  wall(2.5,0,3,True);wall(2.5,3,5.5,False,[(2,3,'d')]);wall(6,4.5,2);wall(6,4.5,2.5,True,[(.18,1.13,'d')]);bath(6);label(7,5.8,'Bath 3')
  bed(5.12,8.18,1.5);label(6,7.75,'Bedroom 4');item(7.1,7.35,.55,1.9,2)
  bed(2.75,.78,1.5);label(5.94,1.55,'Bedroom 2');item(7.12,.36,.55,2,2);item(.45,.3,1.6,.62,.75);label(1.28,1.49,'Desk');label(4.8,3.91,'Hall')
 else:
  item(.6,.34,2.85,.85,.78,sage)
  for x in [1.55,2.5]:line(x,.34,x,1.19)
  item(1.23,1.64,1.46,.61,.4);label(3.57,2.67,'Living');item(6.36,.3,1.27,.45,1.2);label(7,1.26,'Puja');wall(6.15,0,1.7,True);wall(6.15,1.7,1.85,False,[(.2,1.2,'d')])
  item(6.03,4.51,.85,1.46,.75)
  for x in [5.52,6.96]:
   for y in [4.6,5.4]:item(x,y,.43,.43,.45,sage)
  label(6.46,4.1,'Dining');item(7.15,7.18,.62,3,.9);item(5.4,9.65,1.75,.53,.9);rect(7.2,8,.46,.74,ink);rect(5.75,9.73,.7,.36,blue);label(5.96,8.71,'Kitchen')
 c.showPage()
cad.saveas('Plans.dxf')
for z in (2.88,6.1):box(-.32,-.62,z,8.64,11.44,.16,'#293838',3 if z>4 else 1)
# Limit the lower shade to the street side and preserve the stair void.
boxes[-2][4]=.62
box(0,0,6.2,8,10.5,.2,'#687574',3)
for i in range(8):box(6.22+i*.18,-.12,0,.07,.12,2.85,'#a46841',1)
page(3,'Street elevation and section',[
('Street face','The entrance sits beside a timber screen. Projecting bands shade the windows. Check wind resistance, drainage and permissible projections.'),
('Section through the rooms','Assume 3.2 m between floors for discussion. Confirm the plinth against flood levels and coordinate headroom, slab depths and stairs.'),
('Roof strategy','The model shows a flat roof outline. Detail slopes, overflow routes, parapets, safe access and waterproofing before tender.'),
('Design limit','No foundation, member sizes or reinforcing details are specified. A structural engineer must model the final intended use and both construction stages.')],75)
X=68
for x,y,z,w,d,h,col,g in sorted(boxes,key=lambda b:-b[1]):
 if y<=.001:rect(x,6.5-z-h,w,h,col)
rect(-.32,.24,8.64,.16,ink);line(-1,6.5,9,6.5);label(4,7.18,'Front elevation   /   8 m body')
Y=164;X=54
for h in [0,3.2,6.4]:rect(0,h,10.5,.15,ink)
for h in [0,3.2]:
 for x in [0,7,10.36]:rect(x,h,.14,3.2,ink)
rect(3,0,.12,3.2,ink);label(1.5,1.7,'Bed 2');label(5,1.7,'Hall / bath');label(8.7,1.7,'Bed 4');label(3.5,4.9,'Living and dining');label(8.7,4.9,'Kitchen')
label(5.2,7.24,'Long section   /   10.5 m body');dim(12,0,12,3.2,'3.2');dim(12,3.2,12,6.4,'3.2')
c.showPage();c.save()
open('House.html','w').write("""<!doctype html><meta name=viewport content="width=device-width, initial-scale=1"><title>Garden house</title>
<style>body{margin:0;background:#eeeae1;color:#183735;font:16px system-ui;overflow:hidden}header{position:absolute;z-index:2;padding:18px}button{background:#214541;color:white;border:none;padding:10px;margin:4px}main{position:absolute;inset:0;touch-action:none;cursor:grab}#s{position:absolute;top:55%;left:50%;transform-style:preserve-3d}i{position:absolute;transform-origin:0 0;box-shadow:inset 0 0 0 .45px #26383555}</style>
<header><b>Garden house</b> &nbsp; Concept only<br><button onclick="show(0)">Exterior</button><button onclick="show(1)">Ground</button><button onclick="show(2)">First</button><br>Drag to rotate. Scroll to zoom.</header><main><div id=s></div></main>
<script>let data="""+json.dumps(boxes)+""",a=-24,b=21,k=1,s=document.querySelector('#s'),m=document.querySelector('main')
function turn(){s.style.transform='scale('+Math.min(innerWidth/690,innerHeight/760)*k+') rotateX('+b+'deg) rotateY('+a+'deg)'}
function show(n){s.innerHTML='';b=n?68:21;a=n?-8:-24
for(let [x,y,z,w,d,h,c,g] of data){if(n&&(g!=n||y<0))continue
function face(X,Y,Z,W,H,r,l){let f=document.createElement('i');f.style.cssText='width:'+40*W+'px;height:'+40*H+'px;background:'+c+';filter:brightness('+l+');transform:translate3d('+40*(X-4)+'px,'+40*((n?1.5+(n-1)*3.2:3.2)-Z)+'px,'+40*(5.25-Y)+'px) '+r;s.append(f)}
for(let q of [0,1]){face(x,y+q*d,z+h,w,h,'',.96);face(x+q*w,y,z+h,d,h,'rotateY(90deg)',.8);face(x,y,z+h*q,w,d,'rotateX(-90deg)',1.04)}}
turn()}m.onpointerdown=e=>m.setPointerCapture(e.pointerId);m.onpointermove=e=>{if(m.hasPointerCapture(e.pointerId)){a+=e.movementX*.42;b=Math.max(0,Math.min(90,b-e.movementY*.4));turn()}};m.onwheel=e=>{k=Math.max(.5,Math.min(3,k-e.deltaY*.001));turn()};onresize=turn;show(0)</script>""")
# Z up, units metres. OBJ groups separate the two storeys and roof.
with open('House.obj','w') as out,open('House.mtl','w') as mat:
 print('mtllib House.mtl',file=out)
 for col in sorted(set(b[6] for b in boxes)):
  print('newmtl M'+col[1:],'\nKd',*[int(col[j:j+2],16)/255 for j in (1,3,5)],file=mat)
 for i,(x,y,z,w,d,h,col,g) in enumerate(boxes):
  print('g Level'+str(g)+'\nusemtl M'+col[1:],file=out)
  for a in (0,h):
   for u,v in [(0,0),(0,d),(w,d),(w,0)]:print('v',x+u,-y-v,z+a,file=out)
  for face in [(4,3,2,1),(5,6,7,8),(1,2,6,5),(2,3,7,6),(3,4,8,7),(4,1,5,8)]:print('f',*[8*i+j for j in face],file=out)
