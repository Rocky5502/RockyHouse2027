"""North-facing villa concept, metres. Run with reportlab and ezdxf.
Outputs are for layout discussion only; no structural design or permit certification."""
import json, math
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from textwrap import wrap
import ezdxf
W,D=9.6,15
ink='#253e42';accent='#a35439';sage='#dce5d8';wood='#d9b78e';blue='#bddce2';cream='#f9f6ed';gray='#ebe8e0'
c=Canvas('Villa_Concept.pdf',pagesize=landscape(A3))
cad=ezdxf.new('R2010',setup=True);cad.units=6;m=cad.modelspace()
boxes=[];rooms=[];N=0;S=1;X=0;Y=0;Z=0;O=0
def txt(x,y,t,size=12,color=ink,font='Helvetica',align='left'):
 c.setFillColor(HexColor(color));c.setFont(font,size)
 (c.drawString if align=='left' else c.drawCentredString)(x*mm,(297-y)*mm,t)
def layer(n,color=7):
 if n not in cad.layers:cad.layers.add(n,color=color)
 return n
def line(x,y,a,b,col=ink,lw=.26,lay='Details'):
 c.setLineWidth(lw*mm);c.setStrokeColor(HexColor(col));c.line((X+x*S)*mm,(297-Y-y*S)*mm,(X+a*S)*mm,(297-Y-b*S)*mm)
 m.add_line((O+x,-y),(O+a,-b),dxfattribs={'layer':layer(lay,4 if lay=='Windows' else 7)})
def rect(x,y,w,d,color=cream,lay='Furniture',lw=.18):
 c.setFillColor(HexColor(color));c.rect((X+x*S)*mm,(297-Y-y*S)*mm,w*S*mm,-d*S*mm,fill=1,stroke=0)
 for a,b,e,f in [(x,y,x+w,y),(x+w,y,x+w,y+d),(x+w,y+d,x,y+d),(x,y+d,x,y)]:line(a,b,e,f,ink,lw,lay)
def label(x,y,t,size=10,col=ink):
 txt(X+x*S,Y+y*S,t,size,col,'Helvetica-Bold','center')
 m.add_text(t,height=size*.27/S,dxfattribs={'layer':layer('Labels')}).set_placement((O+x,-y),align=ezdxf.enums.TextEntityAlignment.CENTER)
def note(x,y,t,size=9):label(x,y,t,size,accent)
def dim(x,y,a,b,t):
 line(x,y,a,b,accent,.2,'Dimensions')
 for u,v in [(x,y),(a,b)]:line(u-.09,v+.09,u+.09,v-.09,accent,.3,'Dimensions')
 note((x+a)/2 if y==b else x-.47,(y+b)/2-.12,t,10)
def box(x,y,z,w,d,h,col,group=None):
 assert min(w,d,h)>0,(x,y,z,w,d,h)
 boxes.append([x,y,z,w,d,h,col,N if group is None else group])
def title(n,name,notes,scale=75):
 global N,S,X,Y,Z,O
 N=n;S=1000/scale;X=70 if n in (1,2) else 75;Y=50 if n==1 else 67 if n==2 else 40;Z=(n-1)*3.3;O=n*32
 txt(16,13,'ROCKY VILLA     /     CONCEPT 02',11,accent,'Helvetica-Bold')
 txt(16,28,name,26,ink,'Times-Bold')
 txt(252,25,'A0%d    /    %s'%(n,'1 : '+str(scale)+' AT A3' if n<3 else 'SCHEMATIC'),11,accent,'Helvetica-Bold')
 y=49
 for h,b in notes:
  txt(252,y,h,15,ink,'Times-Bold');y+=7
  for l in wrap(b,63):txt(252,y,l,11);y+=5.4
  y+=9
 txt(16,288,'CONCEPT ONLY   /   NO PERMIT OR CONSTRUCTION USE',11,accent,'Helvetica-Bold')
 txt(252,288,'Metres   /   Survey and engineer review required',10)
def room(name,x,y,w,d,col):
 rooms.append(dict(level=N,name=name,x=x,y=y,width=w,depth=d,area=round(w*d,2)))
 rect(x,y,w,d,col,'Room zones',.08)
def wall(x,y,L,v=False,gaps=(),ext=False):
 t=.20 if ext else .12
 def part(i,j,h,z,col):
  if j<=i:return
  a,b,w,d=(x-t/2,y+i,t,j-i) if v else (x+i,y-t/2,j-i,t)
  box(a,b,Z+z,w,d,h,col)
  if z==0:rect(a,b,w,d,ink,'Walls',.1)
 p=0
 for i,j,k in gaps:
  assert p<=i<j<=L,(L,i,j,k)
  part(p,i,3.1,0,'#e6dfd1')
  a,b=(x,y+i) if v else (x+i,y); e,f=(x,y+j) if v else (x+j,y)
  if k=='w':
   part(i,j,.8,0,'#e6dfd1');part(i,j,1.6,.8,'#73969d')
   line(a,b,e,f,'#4b8b9b',1.8,'Windows')
  else:
   line(a,b,e,f,accent,.5,'Door openings')
  part(i,j,.7,2.4,'#e6dfd1');p=j
 part(p,L,3.1,0,'#e6dfd1')
def item(x,y,w,d,h=.54,color=wood,t=None):
 rect(x,y,w,d,color);box(x,y,Z,w,d,h,color)
 if t:label(x+w/2,y+d/2+.08,t,7.2)
def bed(x,y,w=1.8):
 item(x,y,w,2.05,.50,'#e5dbcb')
 for a in [x+.08,x+w/2+.04]:rect(a,y+1.55,w/2-.12,.40,'#ffffff')
 line(x,y+1.39,x+w,y+1.39)
def robe(x,y,w,d):
 item(x,y,w,d,2,wood,'Wardrobe')
def ac(x,y):item(x,y,.85,.18,.10,'#c3d4d5','AC')
def shower(x,y,w=1.05,d=1.05):
 item(x,y,w,d,.04,blue,'Shower')
def wc(x,y):item(x,y,.48,.65,.43,'#fffefa','WC')
def sink(x,y):item(x,y,.72,.42,.85,'#fffefa','Basin')
def bath(x,y):
 shower(x+.18,y+.18,.93,.94)
 if x==0:
  wc(x+1.36,y+.18);item(x+1.56,y+1.13,.36,.70,.85,'#fffefa','Basin')
 else:
  wc(x+.22,y+1.29);sink(x+1.20,y+1.53)
def sofa(x,y,w=2.85,d=.88):
 item(x,y,w,d,.78,sage)
 for i in range(1,3):line(x+w*i/3,y,x+w*i/3,y+d)
def table(x,y,w=1.8,d=.90):
 item(x,y,w,d,.75,wood,'Dining')
 for i in range(3):
  for j in [-.48,d+.04]:item(x+.13+i*w/3,y+j,.45,.43,.43,sage)
def roomname(x,y,n,a):label(x,y,n,11);label(x,y+.38,a,8)
def tree(x,y):
 for r in [.7,.48,.23]:
  c.setStrokeColor(HexColor('#7d956f'));c.circle((X+x*S)*mm,(297-Y-y*S)*mm,r*S*mm)
# Site: upper balcony is 1.5 m deeper than the body, within front garden.
title(0,'Villa setting',[
 ('North-facing plot','13 x 26 m (338 m2), based on owner dimensions. Road estimated at 4 m. Survey the actual boundary, bearing, access pinch points and road reservation.'),
 ('Garden and arrival','Body 9.6 x 15 m. Set body 6 m from front, 1.7 m from each side and 5 m from rear. Balcony extends 1.8 m forward. All setbacks and projections are provisional.'),
 ('Parking and path','One 3.3 x 5.5 m bay and a separate 1.4 m pedestrian route. Test turning and gate recess from the actual narrow lane. Keep side paths for drainage and maintenance.'),
 ('Size and budget','144 m2 per level, 288 m2 gross (about 3,100 sq ft), plus 9 m2 balcony. 40-50 lakh equals roughly NPR 1,290-1,613/sq ft before separate balcony or site costs. Obtain local estimates.'),
 ('Landscape','Garden lawn, seating, kitchen garden and provisional utility area. Determine drainage, flood levels and sanitation before locating tanks or soakaways.')],115)
rect(0,0,13,26,'#edf3e7','Plot');rect(0,-1.4,13,1.4,gray,'Road')
label(6.5,-.5,'NORTH ROAD (~4 m, symbolic)');rect(.45,.3,3.3,5.5,'#e5e6e3');rect(1.02,.64,2.12,4.7,'#ffffff');label(2.08,3.15,'CAR')
rect(6,0,1.4,6,wood);rect(1.7,6,W,D,cream,'Footprint')
rect(6.3,4.2,5,1.8,blue,'Balcony above');label(8.8,5.15,'Balcony above',8)
roomname(6.5,13,'VILLA','9.60 x 15.00 m');label(6.5,14.4,'G + 1')
for p in [(11.5,2.3),(4.6,2.4),(1,23),(11,24),(6,23)]:tree(*p)
label(7,24.5,'Rear garden / services');dim(-.9,0,-.9,26,'26.00');dim(0,26.7,13,26.7,'13.00');dim(14,0,14,6,'6.00');dim(14,6,14,21,'15.00');dim(14,21,14,26,'5.00')
c.showPage()
# Plans use common backbone. The east stair has upper slab opening.
for n in (1,2):
 upper=n==2
 title(n,'Upper level  /  Lounge & balcony' if upper else 'Ground level  /  Three bedrooms',[
  ('Family lounge','Large sectional sofa, TV console, coffee table, AC and north sliding doors to the 5 x 1.8 m balcony. One kitchen only, downstairs.'),
  ('Bedrooms','Front bedroom and a generous rear suite. Both have double beds, wardrobes, desks and AC positions. Rear suite has private bath.'),
  ('Study and utility','Middle west is the quiet study, with two workstations. East rear flex room for exercise or hobbies. Laundry has washer and utility sink.'),
  ('Stair and balcony','Stair geometry shows 20 nominal rises at 165 mm and 270 mm going. Verify actual finishes, landing, headroom and guards. Balcony rail and support require engineering.'),
  ('Future office','Retain the stair core. Engineer must design compliant future roof access. Check separate access if clients visit and obtain approval for future use.')] if upper else [
  ('Generous family living','L-shaped sofa, media wall, coffee table, AC and shoe storage by the north entry. Northeast prayer enclosure. Keep the entry and hall unobstructed.'),
  ('Mom and dad','Southwest bedroom, king bed, wardrobes, chair and AC. Adjacent ensuite with a level shower. Confirm door swing, accessible clearances and grab bars.'),
  ('Two extra rooms','A north-west guest bedroom and another western bedroom. Both have double beds, wardrobes and AC. Common bathroom opens from the hall.'),
  ('One kitchen only','Southeast 5.4 x 3.2 m planning zone. L-counter, fridge, cooktop with exhaust, sink, pantry and movable prep cart. Six-seat dining and rear service exit.'),
  ('Reading the drawing','Dark walls, blue windows and rust door thresholds. Room sizes are planning zones before wall deductions. Final door swings, furniture and fittings need local detailing.')])
 for x,y,w,d in [(0,0,W,5.8),(0,5.8,7.1,4),(0,9.8,W,5.2)] if upper else [(0,0,W,D)]:
  box(x,y,Z-.20,w,d,.20,'#a9a9a1')
 if upper:
  rect(4.6,-1.8,5,1.8,blue,'Balcony');box(4.6,-1.5,Z-.20,5,1.5,.20,'#b3aca0')
  for x,y,w,d in [(4.6,-1.8,5,.05),(4.6,-1.8,.055,1.8),(9.545,-1.8,.055,1.8)]:box(x,y,Z,w,d,1.05,'#a8c5ca');line(x,y,x+w,y+d,'#4b8b9b',.7,'Balcony guard')
  item(7.85,-1.49,.65,.6,.48,wood);item(8.65,-1.50,.55,.58,.44,sage);label(6.22,-.66,'Balcony 5 x 1.8',9)
 # Color planning zones
 for name,x,y,w,d,col in [
 ('Bedroom 4' if upper else 'Guest bedroom',0,0,4.2,4.2,cream),
 ('Study' if upper else 'Bedroom 2',0,4.2,4.2,4,cream),
 ('Ensuite',0,8.2,2.1,2.1,blue),('Common bath',2.1,8.2,2.1,2.1,blue),
 ('Bedroom 5' if upper else 'Parents suite',0,10.3,4.2,4.7,cream),
 ('Upstairs lounge' if upper else 'Family lounge',4.2,0,5.4,5.8,sage),
 ('Hall',4.2,5.8,1.3,6,gray),
 ('Stair',7.1,5.8,2.5,4,gray),('Passage',5.5,5.8,1.6,4,gray),
 ('Laundry' if upper else 'Dining',5.5,9.8,4.1,2,gray if upper else sage),
 ('Flex room' if upper else 'Kitchen',4.2,11.8,5.4,3.2,cream)]:room(name,x,y,w,d,col)
 # Openings on exterior walls
 wall(0,.1,W,False,[(.7,3.45,'w'),(5.05,8.9,'d')] if upper else [(.7,3.45,'w'),(4.55,5.8,'d'),(6.4,7.5,'w'),(8.2,9.15,'w')],True)
 wall(0,D-.1,W,False,[(.65,3.35,'w'),(5.05,6.2,'w'),(7.7,8.9,'w')] if upper else [(.65,3.35,'w'),(4.7,5.7,'d'),(6.6,8.5,'w')],True)
 wall(.1,0,D,True,[(.85,2.4,'w'),(5,6.75,'w'),(8.5,9.0,'w'),(11.6,13.8,'w')],True)
 wall(W-.1,0,D,True,[(2.2,4.8,'w'),(6.5,8.05,'w'),(10.25,11.2,'w'),(12.3,13.9,'w')],True)
 wall(4.2,0,11.8,True,[(2.8,3.75,'d'),(5.05,6,'d'),(8.45,9.4,'d'),(10.65,11.65,'d')])
 wall(0,4.2,4.2);wall(0,8.2,4.2);wall(0,10.3,4.2,False,[(.42,1.49,'d')]);wall(2.1,8.2,2.1,True)
 # Parents wall extends full rear depth
 wall(4.2,11.8,3.2,True)
 wall(7.1,5.8,2.5,False,[(1.17,2.30,'d')] if upper else [(0.12,1.19,'d')]);wall(7.1,5.8,4,True);wall(7.1,9.8,2.5)
 # stair stair runs toward south and back to north
 for i in range(9):
  for j in range(2):
   x=7.23+j*1.12;y=5.96+i*.27
   rect(x,y,1.07,.27,'#ede9df','Stair')
   if not upper:
    h=.165*(i+1 if j==0 else 19-i)
    box(x,y,Z,1.07,.27,h,wood)
 rect(7.23,8.39,2.19,1.22,'#ede9df','Stair')
 if not upper:box(7.23,8.39,Z,2.19,1.22,1.65,wood)
 label(8.32,9.13,'Landing',8);label(8.32,7.4,'DOWN' if upper else 'UP',9,accent)
 # Beds at south side of rooms, head south
 bed(.83,1.85,1.8);robe(3.49,.34,.55,1.75);item(.32,.35,1.2,.56,.74,wood,'Desk');ac(.31,.18);roomname(2.1,1.39,'Bedroom 4' if upper else 'Guest bedroom','4.2 x 4.2')
 if upper:
  item(.32,4.52,1.68,.64,.74,wood,'Desk');item(.32,5.65,1.68,.64,.74,wood,'Desk');item(.74,5.19,.5,.44,.45,sage);item(.74,6.33,.5,.44,.45,sage);robe(3.48,6.72,.55,1.25);roomname(2.21,7.33,'Study','4.2 x 4.0');ac(.3,4.34)
 else:
  bed(.83,5.99,1.8);robe(3.49,6.41,.55,1.53);item(.32,4.53,1.3,.54,.75,wood,'Desk');ac(.31,4.35);roomname(2.15,5.42,'Bedroom 2','4.2 x 4.0')
 bath(0,8.2);bath(2.1,8.2);label(1.05,9.45,'Ensuite',9);label(3.15,9.45,'Common bath',9)
 bed(.86,12.68,1.95);robe(3.48,12.1,.55,2.5);item(.33,10.55,.75,.68,.73,sage,'Chair');item(.32,11.54,1.1,.52,.7,wood,'Vanity');ac(.31,10.44);roomname(2.3,12.1,'Bedroom 5' if upper else 'Parents suite','4.2 x 4.7 + bath')
 # living furniture
 sofa(5.78,2.2,.90,2.78);sofa(6.69,3.90,1.94,.88);item(7.11,2.82,1.20,.60,.43,wood,'Tea table')
 item(9.10,2.64,.31,2.34,.48,'#5d6969','TV');ac(7.8,5.52);roomname(6.76,2.06,'Family lounge' if not upper else 'Upper lounge','5.4 x 5.8 zone')
 if upper:
  wall(5.5,9.8,4.1);wall(5.5,11.8,4.1);wall(5.5,9.8,2,True,[(.15,1.15,'d')]);item(8.69,10.02,.73,.69,.85,'#e2e5e3','Washer');sink(7.5,10.03);item(6.01,11.06,1.6,.52,.85,wood,'Storage');label(7.48,10.95,'Laundry')
  wall(4.2,11.8,1.3,False,[(.12,1.12,'d')]);item(8.55,12.22,.65,2.15,.62,sage,'Bench');item(4.55,13.75,1.75,.68,.74,wood,'Hobby desk');item(7.02,13.75,.64,1.02,.2,blue,'Mat');roomname(6.82,12.92,'Flex room','5.4 x 3.2');ac(8.4,11.97)
 else:
  # Puja stays northeast, entry and sofa remain accessible.
  wall(7.95,0,1.75,True);wall(7.95,1.75,1.65,False,[(.15,1.1,'d')]);item(8.15,.27,1.13,.44,1.12,wood,'Altar');label(8.77,1.17,'Puja',9)
  item(4.43,.25,.41,1.48,.95,wood,'Shoes')
  # Dining length runs across, chairs north/south; keep access at x5.5 and near east
  table(6.23,10.31,2.1,.88)
  item(8.89,12.08,.55,2.58,.89,wood);item(5.89,14.22,3,.59,.92,wood)
  item(5.83,12.04,.83,.82,1.82,'#c5d8dc','Fridge');item(4.43,13.05,.55,.80,.9,wood,'Prep')
  rect(8.97,12.42,.39,.69,'#4b5554');label(9.17,12.82,'Hob',7)
  rect(7.52,14.29,.8,.4,blue);label(7.92,14.57,'Sink',7)
  roomname(7.43,13.97,'Kitchen','5.4 x 3.2')
 label(4.86,7.18,'Hall',8)
 dim(0,-.58 if not upper else -2.05,W,-.58 if not upper else -2.05,'9.60')
 dim(-.64,0,-.64,D,'15.00');dim(0,15.55,4.2,15.55,'4.20');dim(4.2,15.55,W,15.55,'5.40')
 for a,b in [(0,4.2),(4.2,8.2),(8.2,10.3),(10.3,15)]:dim(-1.68,a,-1.68,b,f'{b-a:.2f}')
 label(W/2,-1.12 if not upper else -2.48,'NORTH / ROAD',9,accent)
 c.showPage()
# exterior elements and roof cover; geometry in metres
box(-.22,-.32,6.42,10.04,15.64,.18,'#e0d9cf',3)
for x,y,w,d in [(0,0,W,.15),(0,D-.15,W,.15),(0,.15,.15,D-.3),(W-.15,.15,.15,D-.3)]:box(x,y,6.6,w,d,.90,'#e6e0d7',3)
box(4.55,-1.86,6.34,5.10,1.86,.20,'#364547',3)
box(4.55,-1.85,3.08,5.10,1.85,.20,'#374345',2)
for x in (4.58,9.47):box(x,-1.8,3.3,.14,.14,3.04,'#675b51',3)
for i in range(7):box(5.85+i*.095,-.14,.0,.07,.12,2.38,'#97734e',1)
title(3,'Street elevation & section',[
 ('Villa character','Warm white finish, charcoal frame to balcony, timber accents, generous window openings and flat roof. Exterior illustration communicates style; the CAD model controls actual openings.'),
 ('Section levels','Concept floor-to-floor height 3.30 m. Parapet and canopy details are schematic. Set actual plinth and ground levels after checking flood history and drainage.'),
 ('Engineer review','Confirm balcony projection, slab capacity and guard design. Assess seismic system, soil conditions and future office occupancy now. No reinforcement or foundation dimensions are implied.'),
 ('Services','Align both ensuite and common baths vertically. Reserve ducts for WC exhaust, AC condensate, electrical conduits and water. Avoid discharge into walkways.')],70)
X=67;Y=41
# diagram using actual facade boxes sorted back to front
for x,y,z,w,d,h,col,g in sorted(boxes,key=lambda b:-b[1]):
 if y<=.10 and g in (1,2,3) and h>.08:rect(x,7.6-z-h,w,h,col,'Elevation')
line(-.4,7.6,W+.4,7.6);label(W/2,8.20,'North elevation')
X=35;Y=171;S=12
for z in [0,3.3,6.6]:rect(0,6.7-z,15,.16,ink,'Section')
for x in [0,5.8,9.8,15]:rect(x,0,.18,6.7,ink,'Section')
label(2.8,1.65,'Upper lounge');label(7.8,1.65,'Stair');label(12.4,1.65,'Flex')
label(2.8,4.95,'Living');label(7.8,4.95,'Stair');label(12.4,4.95,'Kitchen')
dim(15.9,.1,15.9,3.4,'3.30');dim(15.9,3.4,15.9,6.7,'3.30');label(7.5,7.48,'Long section (schematic)')
c.showPage();c.save()
cad.saveas('Villa_Plans.dxf')
assert not ezdxf.readfile('Villa_Plans.dxf').audit().errors
json.dump({'width':W,'depth':D,'rooms':rooms,'boxes':boxes},open('villa_geometry.json','w'),indent=2)
# Editable 3D mesh, Z up, metres
with open('Villa.obj','w') as out,open('Villa.mtl','w') as mat:
 print('mtllib Villa.mtl',file=out)
 for col in sorted(set(b[6] for b in boxes)):
  print('newmtl M'+col[1:],'\nKd',*[int(col[j:j+2],16)/255 for j in (1,3,5)],file=mat)
 for i,(x,y,z,w,d,h,col,g) in enumerate(boxes):
  print('g Level'+str(g)+'\nusemtl M'+col[1:],file=out)
  for a in (0,h):
   for u,v in [(0,0),(0,d),(w,d),(w,0)]:print('v',x+u,-y-v,z+a,file=out)
  for face in [(4,3,2,1),(5,6,7,8),(1,2,6,5),(2,3,7,6),(3,4,8,7),(4,1,5,8)]:print('f',*[8*i+j for j in face],file=out)
