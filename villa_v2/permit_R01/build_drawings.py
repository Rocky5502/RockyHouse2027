"""Rocky Villa architectural R01. Rebuild from the selected villa.py.
Only architectural pre-submission and service/engineering coordination. Not permit or construction drawings.
Dependencies: reportlab, ezdxf, PyMuPDF (PDF merge), Pillow.
Run python build_drawings.py from any working directory.
"""
import os,sys,json,tempfile,math,re,shutil
from pathlib import Path
from collections import Counter
from textwrap import wrap
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
import ezdxf
import fitz
from PIL import Image
HERE=Path(__file__).resolve().parent; VILLA=HERE.parent
lock=json.loads((HERE/'design_lock.json').read_text())
W,D=9.6,15; BW,BD=13,26; FX,FY=1.7,6; H=3.3; BAL=1.8
assert (W,D,FX,FY,H,BAL)==tuple(lock['building'][k] for k in ('body_width_m','body_depth_m','position_x_m','position_y_m','floor_to_floor_m','upper_balcony_projection_m'))
# Capture semantic wall/opening data directly from the selected plan generator.
with tempfile.TemporaryDirectory() as tmp:
 previous=os.getcwd();os.chdir(tmp)
 src=(VILLA/'villa.py').read_text()
 old="box(4.6,-1.5,Z-.20,5,1.5,.20,'#b3aca0')"
 assert src.count(old)==1
 src=src.replace(old,"box(4.6,-1.8,Z-.20,5,1.8,.20,'#b3aca0')")
 src=src.replace("boxes=[];rooms=[];","boxes=[];rooms=[];wall_records=[];item_records=[];")
 src=src.replace(" t=.20 if ext else .12\n", " wall_records.append(dict(level=N,x=x,y=y,length=L,vertical=v,gaps=gaps,ext=ext))\n t=.20 if ext else .12\n")
 src=src.replace(" rect(x,y,w,d,color);box(x,y,Z,w,d,h,color)", " item_records.append(dict(level=N,x=x,y=y,w=w,d=d,label=t,color=color,h=h))\n rect(x,y,w,d,color);box(x,y,Z,w,d,h,color)")
 ns={'__name__':'__main__'};exec(compile(src,'villa_selected_R01.py','exec'),ns)
 records=ns['wall_records'];items=ns['item_records'];rooms=ns['rooms'];boxes=ns['boxes']
 assert len(records)>20 and len(items)>30
 for name in ['Villa.obj','Villa.mtl','villa_geometry.json']:
  shutil.copyfile(name,HERE/name)
 os.chdir(previous)
# Architectural CAD modelspace in metres. Each view origin listed in sheet index.
cad=ezdxf.new('R2010',setup=True);cad.units=6;ms=cad.modelspace()
for k,color in [('A-WALL',7),('A-OPEN',4),('A-DIMS',8),('A-TEXT',7),('A-FURN',9),('A-SITE',3),('A-ROOF',7),('A-LEVEL',8),('M-ZONE',4)]:
 cad.layers.new(k,dxfattribs={'color':color})
ink='#172f31';grey='#667477';accent='#98563d';blue='#347c8e';fill='#e6e8e3';green='#e1ebd8';pale='#f3f5f3'
c=None; X=0; Y=0; S=10; O=0; export=False
def rgb(col):return HexColor(col)
def text(x,y,t,sz=10,bold=False,col=ink,align='left'):
 c.setFillColor(rgb(col));c.setFont('Helvetica-Bold' if bold else 'Helvetica',sz);f=c.drawString if align=='left' else c.drawCentredString if align=='center' else c.drawRightString;f(x*mm,(297-y)*mm,t)
def content_lines(x,y,paragraph,width=76,sz=10.5,col=ink):
 for s in wrap(paragraph,width):text(x,y,s,sz,col=col);y+=5
 return y
def page(code,title,scale='NTS',subtitle=''):
 text(12,10,'ROCKY VILLA 2027   /   R01 ARCHITECTURAL DESIGN FREEZE',11,True)
 text(12,22,title,21,True)
 if subtitle:text(12,29,subtitle,9.5,col=grey)
 c.setStrokeColor(rgb('#a5aaa6'));c.line(12*mm,(297-33)*mm,408*mm,(297-33)*mm)
 c.setStrokeColor(rgb(ink));c.setLineWidth(.6);c.rect(12*mm,8*mm,396*mm,17*mm)
 for a in [168,264,345]:c.line(a*mm,8*mm,a*mm,25*mm)
 text(15,276,'Kanchanrup-8, Saptari, Nepal',10,True)
 text(15,282,'Plot 13 x 26 m (owner-reported) | G+1 residence',9)
 text(15,287,'PRE-SUBMISSION • NOT PERMIT OR CONSTRUCTION',9,True,accent)
 text(171,276,'OWNER / PARCEL / KITA: TO VERIFY',8.5,True)
 text(171,282,'Designer / NEC no.: pending',8.5)
 text(171,287,'Signature / seal: pending',8.5)
 text(267,276,'REV R01   |   21 DEC 2026',9,True)
 text(267,282,f'Scale: {scale} at A3 (actual size)',9)
 text(267,287,'Units: metres unless noted',8.5)
 text(348,277,code,16,True);text(348,286,'REVIEW ONLY',9,True,accent)
def setview(x,y,scale,origin,do=True):
 global X,Y,S,O,export
 X,Y,S,O,export=x,y,1000/scale,origin,do
def pxy(x,y):return ((X+x*S)*mm,(297-Y-y*S)*mm)
def ln(x,y,u,v,col=ink,lw=.25,layer='A-WALL',dash=None):
 c.setStrokeColor(rgb(col));c.setLineWidth(lw*mm);c.setDash(dash or []);c.line(*pxy(x,y),*pxy(u,v));c.setDash([])
 if export:ms.add_line((O+x,-y),(O+u,-v),dxfattribs={'layer':layer})
def rect(x,y,w,d,col=None,stroke=ink,lw=.22,layer='A-WALL',dash=None):
 c.setStrokeColor(rgb(stroke));c.setLineWidth(lw*mm);c.setDash(dash or []);a,b=pxy(x,y+d)
 if col:c.setFillColor(rgb(col))
 c.rect(a,b,w*S*mm,d*S*mm,stroke=1,fill=bool(col));c.setDash([])
 if export:ms.add_lwpolyline([(O+x,-y),(O+x+w,-y),(O+x+w,-y-d),(O+x,-y-d)],close=True,dxfattribs={'layer':layer})
def lab(x,y,t,sz=9,bold=False,col=ink,layer='A-TEXT',align='center'):
 text(X+x*S,Y+y*S,t,sz,bold,col,align)
 if export:
  ms.add_text(t,height=sz*.25/S,dxfattribs={'layer':layer}).set_placement((O+x,-y),align=ezdxf.enums.TextEntityAlignment.CENTER if align=='center' else ezdxf.enums.TextEntityAlignment.LEFT)
def dim(x,y,u,v,label=None,offset=.13):
 ln(x,y,u,v,grey,.16,'A-DIMS')
 for a,b in [(x,y),(u,v)]:ln(a-.085,b+.085,a+.085,b-.085,grey,.2,'A-DIMS')
 if label is None:label=f'{math.hypot(u-x,v-y):.2f}'
 if y==v:lab((x+u)/2,y-offset,label,8,col=grey,layer='A-DIMS')
 else:
  # rotate vertical dimensions in PDF; CAD text remains readable horizontally.
  c.saveState();a,b=pxy(x-offset,(y+v)/2);c.translate(a,b);c.rotate(90);c.setFillColor(rgb(grey));c.setFont('Helvetica',8);c.drawCentredString(0,0,label);c.restoreState()
  if export:ms.add_text(label,height=.16,dxfattribs={'layer':'A-DIMS','rotation':90}).set_placement((O+x-offset,-(y+v)/2),align=ezdxf.enums.TextEntityAlignment.CENTER)
def ruler(x,y,length=5):
 for i in range(length):rect(x+i,y,1,.16,ink if i%2==0 else '#ffffff',ink,.2,'A-DIMS')
 lab(x,y+.48,'0',8);lab(x+length,y+.48,str(length)+' m',8)
def note_block(x,y,title,vals,width=76):
 text(x,y,title,13,True);y+=8
 for s in vals:y=content_lines(x,y,s,width);y+=4
 return y
def start(name):
 global c;c=Canvas(str(HERE/name),pagesize=landscape(A3));c.setTitle(name.replace('_',' '))
def end():c.showPage();c.save()
# Opening types derived from source intervals; groups use width and function.
opening=[]
for r in records:
 for a,b,k in r['gaps']:
  width=round(b-a,2)
  category='W' if k=='w' else ('E' if r['ext'] else 'D')
  opening.append((r,a,b,k,(category,width)))
groups={}
for typ in ['E','D','W']:
 for i,key in enumerate(sorted({x[4] for x in opening if x[4][0]==typ}),1):groups[key]=f'{typ}{i:02d}'
def draw_site(origin=0):
 setview(67,50,125,origin)
 rect(0,0,BW,BD,green,layer='A-SITE');rect(0,-1.3,BW,1.3,'#e9e6e1',layer='A-SITE');lab(6.5,-.47,'NORTH APPROACH ROAD ~4 m (SYMBOLIC)',9,True)
 rect(.45,.3,3.3,5.5,'#ece9e3',layer='A-SITE');rect(.98,.65,2.24,4.7,'#ffffff',layer='A-FURN');lab(2.1,3.2,'CAR',9,True)
 rect(6,0,1.4,6,'#dbc3ab',layer='A-SITE');rect(FX,FY,W,D,'#ffffff',layer='A-WALL')
 rect(6.3,4.2,5,1.8,'#d7e9e9',blue,.3,'A-ROOF',[3,2]);lab(8.8,5.23,'BALCONY ABOVE',7.8,True)
 rect(.35,6.1,1.15,14.7,fill,layer='A-SITE');rect(11.5,6.1,1.15,14.7,fill,layer='A-SITE')
 for x in [.21,12.8]:ln(x,6.2,x,20.9,blue,.25,'M-ZONE',[2,2])
 rect(4.0,.4,1.65,5.25,green,layer='A-SITE');rect(7.65,.4,4.9,5.2,green,layer='A-SITE')
 rect(9.25,.9,2.6,2.15,None,blue,.35,'M-ZONE',[4,2]);lab(10.55,1.75,'A • WATER',7.5,True,blue);lab(10.55,2.25,'STUDY ONLY',7.0,col=blue)
 rect(8.0,3.45,3.9,.65,'#ddd3c2',layer='A-SITE');lab(9.95,3.89,'SEATING / LAWN',7.3)
 for yy in [21.7,22.85,24.0]:rect(.85,yy,3.7,.74,'#b9cba7',layer='A-SITE')
 lab(2.7,25.5,'KITCHEN GARDEN',7.5,True)
 rect(5.2,21.4,3.6,3.95,'#dfd4c3',layer='A-SITE');lab(7,23.2,'REAR PATIO',8,True)
 rect(9.1,21.4,3.45,3.95,None,blue,.3,'M-ZONE',[3,2]);lab(10.82,22.8,'C • SERVICE',8,True,blue);lab(10.82,23.38,'STUDY',8,col=blue)
 lab(6.5,12.95,'G + 1 VILLA',14,True);lab(6.5,13.75,'9.60 x 15.00 m',10)
 ln(14.3,2,14.3,0,ink,.45,'A-SITE');ln(14.3,0,14,.5);ln(14.3,0,14.6,.5);lab(14.3,-.3,'N',11,True)
 dim(-1,0,-1,26,'26.00');dim(0,26.75,13,26.75,'13.00')
 for a,b in [(0,6),(6,21),(21,26)]:dim(13.7,a,13.7,b)
 dim(0,21.15,1.7,21.15,'1.70');dim(11.3,21.15,13,21.15,'1.70');ruler(0,27.25,5)
start('Map_01_Site_and_Landscape.pdf')
page('S01','Site plan / plot and landscape','1:125','North up • Provisional rectangular boundary • All survey levels, road reservation and kitta details pending')
draw_site()
y=47
y=note_block(222,y,'Area and planning schedule',[
 'Assumed plot: 338.00 m2 (13.00 x 26.00 m). Building body: 144.00 m2 per level (9.60 x 15.00 m).',
 'Ground + first envelope: 288.00 m2 (approx. 3,100 sq ft). Balcony: 9.00 m2 separately. Stair void, projections, plinth and statutory definitions need official measurement.',
 'Footprint / assumed plot: 42.60%. Envelope / plot ratio: 0.852. Including balcony as separate area: 0.879. These are geometric ratios, not verified legal coverage or FAR.',
 'Set body back 6.00 m north, 1.70 m on each side and 5.00 m south. Balcony reaches 4.20 m from north edge. Eaves and canopy may project further. No legal building line established.'
],82)
y=note_block(222,y,'Site controls to confirm',[
 'Obtain official cadastral plan, property ownership and survey: plot shape, north, levels, boundaries and adjacent land. Record actual right-of-way, road class, road widening and setback regulations in writing.',
 'Check access from the narrow approach, gate size, vehicle turning, accessibility, fire access, drainage and flood levels. Parking bay 3.30 x 5.50 m is a study only.',
 'A: candidate underground water storage reservation. C: rear service reservation. Optional roof zone B is shown on A03. No tank, borehole, soakaway or septic location is approved.'
],82)
end()
# Architecture plans. Wall bodies exact at conceptual thickness, door gaps shown but swings not specified.
def draw_plan(level):
 up=level==2; setview(69,68 if up else 51,80,35*level)
 if up:rect(4.6,-1.8,5,1.8,'#edf4f2',blue,.3,'A-ROOF');lab(7.1,-.92,'BALCONY 5.00 x 1.80',9,True,blue)
 # furniture as light linework for circulation indication
 for a in items:
  if a['level']==level:rect(a['x'],a['y'],a['w'],a['d'], '#f2f3f1','#a7afaa',.11,'A-FURN')
 # walls and gaps
 for r in records:
  if r['level']!=level:continue
  x,y,L,v=r['x'],r['y'],r['length'],r['vertical']; t=.20 if r['ext'] else .12
  def wallpart(a,b):
   if b<=a:return
   rect(x-t/2 if v else x+a,y+a if v else y-t/2,t if v else b-a,b-a if v else t,ink,ink,.1,'A-WALL')
  pos=0
  for a,b,k in r['gaps']:
   wallpart(pos,a); x0,y0=(x,y+a) if v else (x+a,y); x1,y1=(x,y+b) if v else (x+b,y)
   if k=='w':
    ln(x0-.035 if v else x0,y0 if v else y0-.035,x1-.035 if v else x1,y1 if v else y1-.035,blue,.35,'A-OPEN')
    ln(x0+.035 if v else x0,y0 if v else y0+.035,x1+.035 if v else x1,y1 if v else y1+.035,blue,.35,'A-OPEN')
   else:ln(x0,y0,x1,y1,accent,.4,'A-OPEN',[2,2])
   key=('W' if k=='w' else ('E' if r['ext'] else 'D'),round(b-a,2)); tag=groups[key]
   # inside offsets for the type label
   if v:
    tx=x+.30 if x< W-.2 else x-.33;ty=(y0+y1)/2
   else:
    tx=(x0+x1)/2;ty=y+.30 if y <D-.2 else y-.24
   lab(tx,ty,tag,6.3,True,blue if k=='w' else accent)
   pos=b
  wallpart(pos,L)
 # stairs
 for i in range(10):
  for j in range(2):ln(7.23+j*1.12,5.96+i*.27,8.30+j*1.12,5.96+i*.27,grey,.17,'A-FURN')
 rect(7.23,8.39,2.19,1.22,None,grey,.2,'A-FURN')
 ln(7.77,6.36,7.77,8.18,accent,.23,'A-FURN');ln(7.77,8.18,7.59,7.94,accent,.23,'A-FURN');ln(7.77,8.18,7.95,7.94,accent,.23,'A-FURN')
 lab(8.31,9.06,'LANDING',6.8,True);lab(8.3,7.31,'DOWN' if up else 'UP',8,True,accent)
 # room labels take positions away from most furniture; planning zones
 labels=[(2.08,1.44,'BEDROOM 4' if up else 'GUEST BEDROOM','4.20 x 4.20'),(2.1,5.45,'STUDY' if up else 'BEDROOM 2','4.20 x 4.00'),(1.05,9.47,'ENSUITE','2.10 x 2.10'),(3.15,9.47,'COMMON BATH','2.10 x 2.10'),(2.15,11.68,'BEDROOM 5' if up else 'PARENTS SUITE','4.20 x 4.70'),(6.78,1.97,'UPPER LOUNGE' if up else 'FAMILY LOUNGE','5.40 x 5.80 zone'),(4.85,7.25,'HALL',''),(6.28,7.63,'PASSAGE',''),(7.55,10.95,'LAUNDRY' if up else 'DINING',''),(7.15,13.76,'FLEX ROOM' if up else 'KITCHEN','5.40 x 3.20')]
 if not up:labels.append((8.77,1.22,'PUJA',''))
 for x,y,name,size in labels:
  # white backing behind label for legibility
  lab(x,y,name,8.5,True)
  if size:lab(x,y+.34,size,7.0,col=grey)
 ytop=-2.25 if up else -.62
 dim(0,ytop,W,ytop,'9.60');dim(-.88,0,-.88,D,'15.00')
 for a,b in [(0,4.2),(4.2,8.2),(8.2,10.3),(10.3,15)]:dim(-.40,a,-.40,b)
 dim(0,15.43,4.2,15.43,'4.20');dim(4.2,15.43,W,15.43,'5.40')
 # section cut markers, no structure
 for y,tag in [(13.5,'B')]:
  ln(-.20,y,0,y,accent,.28,'A-DIMS');ln(W,y,W+.2,y,accent,.28,'A-DIMS');lab(-.09,y-.12,tag,8,True,accent);lab(W+.26,y-.12,tag,8,True,accent)
 for y in [0,D]:lab(8.20,y-.12 if y==0 else y+.30,'A',8,True,accent)
 lab(4.8,ytop-.36,'NORTH / ROAD',8,True)
 # Scale bar drawn as separate graphics only
 setview(241,252,80,35*level,False);ruler(0,0,5)
start('Map_02_Architectural_Plans.pdf')
for lev,code in [(1,'A01'),(2,'A02')]:
 page(code,'Ground floor plan' if lev==1 else 'First floor plan','1:80','Selected layout • Room labels show planning zones, not net clear room measurements • A/B refer to section studies on A06')
 draw_plan(lev)
 y=47
 y=note_block(235,y,'Room and use schedule',[
  'Ground: parents suite with ensuite, guest and bedroom 2, common bath, open family lounge, northeast puja, dining and one southeast kitchen. Rear service exit.',
  'Upper: bedrooms 4 and 5, two baths, lounge, north balcony, study, flex room and laundry. No second kitchen.',
  'Exterior wall plotted 0.20 m and internal wall 0.12 m for architectural coordination only. Final wall system and finished clearances require engineering.'
 ] if lev==1 else [
  'First-floor envelope: 144.00 m2 gross planning rectangle before stair-void and statutory deductions. Balcony: 5.00 x 1.80 m = 9.00 m2.',
  'Upper lounge opens to balcony. Rear bedroom suite, guest bedroom, common bath, study, laundry and flexible room.',
  'A third-floor office is excluded from this permit-stage program. Future use, independent access, structure and local approval must be coordinated before construction.'
 ],76)
 y=note_block(235,y,'Drawing legend and review',[
  'Solid dark = conceptual wall. Blue double line = window. Rust dashed line = unassigned door/threshold opening. Grey linework = furniture and fixtures.',
  'E/D/W tags reference A07 opening schedule. Door leaf, swing/slide, sill, clear opening, locks, egress and accessibility are not yet detailed.',
  'Stair study: 20 nominal rises x 165 mm with 270 mm going, 3.30 m floor-to-floor. Confirm landings, headroom, guards and actual clear flight widths.',
  'Plinth level and external steps/ramp require the survey and flood/drainage study. No legal dimensional compliance is claimed.'
 ],76)
 c.showPage()
# Roof
page('A03','Roof and future expansion coordination','1:80','Flat roof concept; no future third-storey construction authorized')
setview(69,68,80,105)
rect(0,0,W,D,'#f6f6f2',layer='A-ROOF')
rect(-.22,-.32,10.04,15.64,None,grey,.2,'A-ROOF',[3,2])
for x,y,w,d in [(0,0,W,.15),(0,D-.15,W,.15),(0,.15,.15,D-.3),(W-.15,.15,.15,D-.3)]:rect(x,y,w,d,fill,layer='A-ROOF')
rect(4.55,-1.86,5.10,1.86,'#d7e3df',layer='A-ROOF');lab(7.1,-.9,'BALCONY CANOPY',9,True)
rect(7.10,5.8,2.5,4,None,accent,.3,'A-ROOF',[3,2]);lab(8.35,7.3,'STAIR CORE',8,True);lab(8.35,7.76,'ACCESS TBD',8,col=accent)
rect(.35,11.6,2.6,2.7,None,blue,.35,'M-ZONE',[3,2]);lab(1.65,12.67,'B • TANK',8,True,blue);lab(1.65,13.12,'STUDY ZONE',8,col=blue)
lab(4.8,3.1,'ROOF +6.60 m',12,True);lab(4.8,3.65,'relative to assumed ground FFL',8)
lab(4.8,10.6,'DRAINAGE / SLOPES TBD',9,True,col=grey);lab(4.8,11.13,'No drain positions fixed',8,col=grey)
dim(0,-2.28,W,-2.28,'9.60');dim(-.75,0,-.75,D,'15.00');lab(4.8,-2.60,'NORTH',8,True)
y=47
y=note_block(235,y,'Roof program',[
 'Nominal upper roof datum +6.60 m. Concept parapet top +7.50 m (0.90 m nominal). Verify legally required guards, effective heights and safe access.',
 'Roof canopy/eaves are concept geometry only. Floor plan balcony guard zone is 1.80 m from body face; canopy roughly 1.86 m projection. Confirm coverage/projection rules.',
 'B is an optional roof-tank reservation in rear-west zone. Actual support must follow the structural design. No tank loads or platform dimensions approved.'
 ],76)
y=note_block(235,y,'Future third floor',[
 'Current program remains G+1 residential. Assess foundations, columns/walls, seismic lateral system, roof-to-floor conversion, stairs, safe escape, office occupancy, sanitary provision and parking in the future design brief.',
 'Plan all roof slopes, waterproofing, outlets and downpipes, overflows, safe inspection, power and AC routes with the coordinated design. Do not assume a rooftop tank or new floor is permitted.'
 ],76)
c.showPage()
# Four elevations, drawn from actual opening intervals, showing base form with intended balcony.
def elevation(which,origin):
 n=which in ('North','South'); span=W if n else D
 # u coordinate from drawing left: North east->west; South west->east; East south->north; West north->south
 def oriented(p):return span-p if which in ('North','East') else p
 rect(0,0,span,6.60,'#faf9f5',lw=.32,layer='A-WALL')
 # z=0 reference at y=6.6, parapet shown above
 rect(0,-.90,span,.90,'#e9e5dc',lw=.28,layer='A-ROOF')
 for r in records:
  if not r['ext']:continue
  is_target=(which=='North' and not r['vertical'] and r['y']<.2) or (which=='South' and not r['vertical'] and r['y']>D-.2) or (which=='West' and r['vertical'] and r['x']<.2) or (which=='East' and r['vertical'] and r['x']>W-.2)
  if not is_target:continue
  for a,b,k in r['gaps']:
   u,v=sorted((oriented(a),oriented(b)));base=6.6-(r['level']-1)*H
   if k=='w':
    rect(u,base-2.4,v-u,1.6,'#d5e6e8',blue,.26,'A-OPEN')
    ln((u+v)/2,base-2.4,(u+v)/2,base-.8,blue,.16,'A-OPEN')
   else:rect(u,base-2.4,v-u,2.4,'#e1ddd2',ink,.25,'A-OPEN')
 # floor level lines as references rather than structural members
 ln(0,3.3,span,3.3,grey,.23,'A-LEVEL');ln(-.25,6.6,span+.28,6.6,ink,.27,'A-LEVEL')
 # balcony facing north, side projection toward north in side elevations
 if which=='North':
  rect(-.05,-.27,5.10,.20,'#4c5a57',layer='A-ROOF');rect(-.05,3.30,5.10,.22,'#4c5a57',layer='A-ROOF')
  rect(0,2.25,5,1.05,'#c4dfe1',blue,.25,'A-OPEN')
 elif which in ('East','West'):
  x=span if which=='East' else -1.8
  rect(x,3.30,1.8,.22,'#4c5a57',layer='A-ROOF');rect(x,2.25,1.8,1.05,'#c4dfe1',blue,.25,'A-OPEN')
  rect(x,-.27,1.8,.20,'#4c5a57',layer='A-ROOF')
 lab(span/2,7.19,which.upper()+' ELEVATION',11,True)
 dim(0,7.64,span,7.64,f'{span:.2f}')
 for val,name in [(-.9,'+7.50 parapet'),(0,'+6.60 roof'),(3.3,'+3.30 first FFL'),(6.6,'±0.00 ground FFL')]:
  ln(span+.45,val,span+.85,val,grey,.15,'A-LEVEL');lab(span+1.0,val+.08,name,7.4,col=grey,align='left')
for code,a,b in [('A04','North','South'),('A05','East','West')]:
 page(code,'Elevations — '+a.lower()+' and '+b.lower(),'1:100','Projected openings from selected floor layout • finishes and shading indicative • survey ground level pending')
 setview(38,58,100,140 if code=='A04' else 210);elevation(a,140)
 setview(38,174,100,175 if code=='A04' else 245);elevation(b,175)
 y=47
 y=note_block(260,y,'Elevation references',[
 'Relative datum ±0.00 denotes ground-floor finished floor level; absolute plinth and external ground levels to be established.',
 'Storeys shown at +3.30 m and roof at +6.60 m. Parapet top concept +7.50 m. Required height and guard dimensions are pending the municipal/code review.',
 'Window shapes and positions derive from the current floor layout. Window/door operation, framing, head/sill details and weather protection require professional specification.',
 'Facade inspiration: warm off-white plaster, walnut accents and charcoal balcony frame. Color renders are artistic references, not measured elevations.'
 ],64)
 c.showPage()
# A06 sections. Show envelope and room/stair geometry studies, no structural members.
page('A06','Section studies A-A and B-B','1:100','Relative levels and architectural intent only • no foundation depth, slab span, beam or reinforcement specification')
def section(span,cuts,origin,title,stair=False):
 rect(0,0,span,6.6,None,ink,.3,'A-WALL')
 rect(0,-.90,span,.90,None,grey,.2,'A-ROOF')
 for y in [0,3.30,6.60]:ln(0,y,span,y,grey,.3,'A-LEVEL')
 for x0 in cuts:ln(x0,0,x0,6.60,grey,.2,'A-WALL',[3,2])
 if stair:
  # abstract two opposed flights in longitudinal projection; no support design asserted
  for k in range(10):
   a=5.96+k*.27;z=.165*(k+1);ln(a,6.6-z,a+.27,6.6-z,accent,.28,'A-FURN')
   if k<9:ln(a+.27,6.6-z,a+.27,6.6-z-.165,accent,.28,'A-FURN')
  ln(8.39,4.95,9.61,4.95,accent,.28,'A-FURN')
  for k in range(10):
   a=5.96+k*.27;z=3.135-.165*k;ln(a,6.6-z,a+.27,6.6-z,accent,.22,'A-FURN',[2,1])
   if k<9:ln(a+.27,6.6-z,a+.27,6.6-z+.165,accent,.22,'A-FURN',[2,1])
  lab(8.0,4.3,'STAIR STUDY',8,True,accent)
  lab(2.8,5,'LIVING',9,True);lab(2.8,1.7,'LOUNGE',9,True);lab(12.4,5,'KITCHEN',9,True);lab(12.4,1.7,'FLEX',9,True)
 else:
  lab(2.1,5,'PARENTS',9,True);lab(2.1,1.7,'BEDROOM 5',9,True);lab(6.9,5,'KITCHEN',9,True);lab(6.9,1.7,'FLEX ROOM',9,True)
 for a,b in [(0,3.3),(3.3,6.6)]:dim(span+.55,a,span+.55,b,'3.30')
 lab(span/2,7.2,title,10,True);dim(0,7.65,span,7.65)
setview(37,57,100,280);section(D,[5.8,9.8,11.8],280,'A-A   LONGITUDINAL / EAST STAIR',True)
setview(37,173,100,315);section(W,[4.2],315,'B-B   TRANSVERSE / REAR ROOMS')
y=47;y=note_block(260,y,'Level and stair notes',[
 'Section references use the planning envelope. Structural thicknesses and roof build-up have deliberately not been assigned.',
 '20 nominal rises x 165 mm = 3.30 m. Two flights and middle landing concept; confirm the full stair section with actual rise, tread, headroom, handrail, guarding and exits.',
 'Engineer must set foundation and plinth using site soil, flood levels, grading and applicable codes. A survey datum and actual external ground slope are still required.',
 'Check daylight, access, escape, waterproofing and the future stair continuation. Separate approval may be required for future office floor.'
],64)
c.showPage()
# Opening schedule, actual type counts, width/height nominal, not leaves
page('A07','Opening and area schedules','NTS','Type tags refer to A01/A02. Opening sizes are preliminary rough geometry; final door/leaf, swing, sill and ventilation require detailing.')
headers=['TYPE','DESCRIPTION','WIDTH (m)','HEIGHT* (m)','GROUND','FIRST','TOTAL']
xs=[13,35,139,180,226,267,306]; y=45
for x,h in zip(xs,headers):text(x,y,h,9,True)
counts=Counter((r['level'],key) for r,a,b,k,key in opening)
for key,tag in groups.items():
 typ,w=key; y+=7
 if int((y-45)/7)%2==0:c.setFillColor(rgb('#edf0ec'));c.rect(12*mm,(297-y-2)*mm,315*mm,6.5*mm,fill=1,stroke=0)
 desc={'E':'Exterior door/threshold','D':'Internal door/threshold','W':'Window'}[typ]
 vals=[tag,desc,f'{w:.2f}','1.60' if typ=='W' else '2.40',str(counts[1,key]),str(counts[2,key]),str(counts[1,key]+counts[2,key])]
 for x,v in zip(xs,vals):text(x,y,v,9)
y+=10;text(13,y,'*Model height only. Window sill nominal +0.80 m above FFL. Clear sizes, ventilation and exit widths still require review.',9,col=grey)
y+=13
text(13,y,'Area schedule (nominal planning envelopes)',12,True);y+=8
for a,b in [('Plot (owner-reported)','338.00 m2'),('Ground body','144.00 m2'),('First body (before stair void)','144.00 m2'),('Both envelopes','288.00 m2'),('Balcony (separate)','9.00 m2')]:
 text(13,y,a,10);text(139,y,b,10,True);y+=6
text(13,y+4,'Statutory floor area and coverage/FAR must be confirmed by the municipality.',9,col=accent)
c.showPage();c.save()
# Map 03: engineering coordination drawings, not a fabricated design.
start('Map_03_Engineering_Coordination.pdf')
page('C01','Water, sanitary and electrical coordination','1:125','Service reservation plan • supply, safety, load, pipe routes and outlet positions are not approved')
draw_site(350)
# Overlay B on roof candidate only in this coordination view
rect(2.05,17.6,2.6,2.7,None,blue,.35,'M-ZONE',[3,2]);lab(3.35,18.62,'B • ROOF TANK',8,True,blue);lab(3.35,19.18,'STUDY ONLY',8,col=blue)
y=47
y=note_block(222,y,'Plumbing and drainage to complete',[
 'A: candidate underground storage near northeast garden; no tank excavation until the surveyed right-of-way, soil/flood/groundwater, sanitary separation, potable protection and maintenance access are verified.',
 'B: optional roof storage study at rear-west; verify seismic loads and safe access. Alternative pressure-pump system may preserve future office area.',
 'Stacked bathrooms on the west zone of the building support coordinated vertical plumbing. Final shaft, vent, hot/cold water, wastewater and roof rainwater routes require a design.',
 'C: candidate utility/drying area. Do not place a septic tank or soakaway until sewer availability, groundwater and legally required clearances are confirmed. Provide clean-water and sewage separation.'
],82)
y=note_block(222,y,'Electrical and other services',[
 'Prepare load schedule and professional drawings for kitchen, water heater, laundry, pumps, bedroom/living AC, lights, outlets and protective devices. Coordinate panel, meter, earthing and backup supply.',
 'Provide ventilation/exhaust for kitchen and bathrooms, drain AC condensate to suitable points, and coordinate water, power and drainage pathways without weakening structure.'
],82)
end()
# append coordination checklist / structural brief
start('_C02.pdf')
page('C02','Structural and municipal review checklist','NTS','Licensed local professionals must complete these deliverables before a formal application or construction')
def column(x,y,title,rows,w=85):
 text(x,y,title,14,True);y+=9
 for h,b in rows:
  text(x,y,h,10,True);y+=6
  y=content_lines(x,y,b,w,10);y+=6
column(14,46,'Structural engineer — required',[
 ('01 Survey and ground study','Confirm legal boundaries, levels, soil bearing, groundwater, flood history and foundation design parameters.'),
 ('02 Design basis and loads','Determine applicable NBC editions and design residential G+1 with future G+2 office feasibility and occupancy loads explicitly assessed.'),
 ('03 Structural design deliverables','Calculations, seismic system and load paths, foundation, columns/walls, beams, slabs, stair and balcony support, reinforcement and joints, detailing and specifications.'),
 ('04 Safety and coordination','Check structural drift, stability, egress, guard, tank support, openings, service penetrations, roof drainage and construction inspection hold points.'),
 ('05 Design certification','Licensed engineer / NEC registration and signatures/seal as required by municipal process. No engineering calculations or reinforcement schedule supplied here.')
],83)
column(218,46,'Owner and municipal office — required',[
 ('01 Application/ownership','Confirm applicant and actual title-holder; obtain ownership certificate or lawful consent, cadastral map/kitta, official survey, identification, tax/ward documents and required application forms.'),
 ('02 Plot and municipal controls','Written right-of-way/road classification, setback/coverage/FAR, height, projections, parking/turning, drainage, fire/access rules and permissible use. Confirm paper sizes/copies and submission process.'),
 ('03 Submit coordinated design','Ask house-map section for current checklist; provide signed architectural, structural and service drawings/calculations in the required formats. These maps are review drafts.'),
 ('04 Authorizations','Local Government Operation Act 2074, chapter 7, sections 27–29: map approval/application/ownership or consent. Obtain permits before work and for future changes as applicable.'),
 ('05 Official code references','DUDBC code index (NBC 206:2024; NBC 105:2025; NBC 208 sanitary/plumbing, and applicable material/load codes). Verify editions with the authority. https://dudbc.gov.np/pages/building-code/')
],82)
text(14,253,'Municipal source: https://kanchanrupmun.gov.np/  |  Legal source: https://repository.lawcommission.gov.np/',9,col=grey)
text(14,261,'Current road/setback rules, exact submission forms and copy count were not independently verified.',10,True,accent)
end()
f=fitz.open(HERE/'Map_03_Engineering_Coordination.pdf');with2=fitz.open(HERE/'_C02.pdf');f.insert_pdf(with2);f.save(HERE/'_Map03.pdf');f.close();with2.close()
os.replace(HERE/'_Map03.pdf',HERE/'Map_03_Engineering_Coordination.pdf');(HERE/'_C02.pdf').unlink()
# CAD geometry export. Each view uses a separate origin; labels are schematic.
cad.saveas(HERE/'Villa_R01_Architectural.dxf')
audit=ezdxf.readfile(HERE/'Villa_R01_Architectural.dxf').audit()
assert not audit.errors
# Merge all maps into one print package. 3 identical copies are printable only if authority requests.
combo=fitz.open()
for f in ['Map_01_Site_and_Landscape.pdf','Map_02_Architectural_Plans.pdf','Map_03_Engineering_Coordination.pdf']:
 with fitz.open(HERE/f) as a:combo.insert_pdf(a)
combo.save(HERE/'Villa_R01_Municipal_Review.pdf');combo.close()
# Reproducible validation summary
counts_by={f'{lev}:{groups[key]}':v for (lev,key),v in counts.items()}
(HERE/'validation.json').write_text(json.dumps({'status':'geometry/file validation only','plot_area_m2':BW*BD,'body_m2':W*D,'gross_floor_envelope_m2':2*W*D,'balcony_m2':5*BAL,'opening_counts':counts_by,'opening_total':len(opening),'dxf_audit_errors':len(audit.errors),'walls_recorded':len(records),'balcony_slab_corrected_to_m':BAL,'permit_ready':False},indent=2))
print('DONE',len(opening),'openings',len(records),'wall segments')
