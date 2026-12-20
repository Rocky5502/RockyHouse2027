"""Generate a concept-only garden and utility zoning sheet for Villa V2, in metres."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A3
from reportlab.lib.colors import HexColor
import math
from pathlib import Path
out=Path(__file__).resolve().parent/'Garden_and_Water_Plan.pdf'
W,H=landscape(A3); c=canvas.Canvas(str(out), pagesize=(W,H)); c.setTitle("Rocky Villa | Garden and water concept")
ink='#1a3f40'; muted='#627368'; walnut='#ac8262'; green='#e2ecd8'; grass='#d2e3c4'; mint='#b7c9aa'; blue='#acd5dc'; gray='#e3dfd7'; paper='#fbfaf6'
def setc(col): c.setFillColor(HexColor(col))
def text(x,y,t,size=12,bold=False,col=ink):
 setc(col);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,t)
def center(x,y,t,size=11,bold=False,col=ink):
 setc(col);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawCentredString(x,y,t)
c.setFillColor(HexColor(paper));c.rect(0,0,W,H,fill=1,stroke=0)
text(30,H-29,'ROCKY VILLA 2027     /     LANDSCAPE & WATER SERVICES',12,True)
text(30,H-64,'Garden concept and service zoning',26,True)
text(30,H-83,'North-facing 13 × 26 m assumed plot  |  G+1 concept 02  |  preliminary design',11,col=muted)
X=91;Y=H-143;S=20.5
def pos(x,y):return X+x*S,Y-y*S
def rect(x,y,w,h,col,stroke=ink,lw=.65,dash=None):
 a,b=pos(x,y+h);setc(col);c.setStrokeColor(HexColor(stroke));c.setLineWidth(lw);c.setDash(dash or []);c.rect(a,b,w*S,h*S,fill=1,stroke=1);c.setDash([])
def plabel(x,y,t,size=10,bold=False,col=ink):
 a,b=pos(x,y);center(a,b,t,size,bold,col)
def line(x,y,u,v,col=ink,lw=.75,dash=None):
 c.setStrokeColor(HexColor(col));c.setLineWidth(lw);c.setDash(dash or []);c.line(*pos(x,y),*pos(u,v));c.setDash([])
def plant(x,y,r=.26):
 a,b=pos(x,y);setc('#98b186');c.setStrokeColor(HexColor('#627d60'));c.circle(a,b,r*S,fill=1,stroke=1)
# road shown symbolic
rect(-.15,-1.4,13.3,1.4,gray,'#aaa69d');plabel(6.5,-.54,'NORTH ROAD • approx. 4 m (diagrammatic)',10,True)
rect(0,0,13,26,green)
# Front parking and separate path match previous design.
rect(.45,.3,3.3,5.5,'#ddd8cd');rect(.98,.65,2.24,4.7,'#fcfcfa','#81908a');plabel(2.1,3.16,'CAR',10,True)
rect(6,0,1.4,6,'#cfb095')
for yy in range(0,6):line(6,yy,7.4,yy,'#aa876c',.28)
rect(4.0,.4,1.65,5.25,grass,'#c4d1b5');plabel(4.8,3.25,'GREEN',8);plabel(4.8,3.8,'STRIP',8)
rect(7.65,.4,4.9,5.2,grass,'#c4d1b5')
# Reserved underground tank study zone, explicitly not tank dimension.
rect(9.25,.9,2.6,2.15,blue,'#3e7f8b',1.2,[4,2]);plabel(10.55,1.65,'A • WATER',9,True);plabel(10.55,2.16,'STUDY ZONE',8)
rect(10.35,2.48,.39,.39,'#f5f1e9','#3e7f8b');plabel(10.55,2.9,'',8)
rect(8.0,3.5,3.9,.9,'#dfd3bf','#a99680');plabel(9.95,4.08,'SEATING / LAWN',8)
for x,y in [(4.35,1),(4.9,5),(8.05,.8),(12.25,.8),(12.25,3.5),(8.3,5.05),(11.9,5.05)]:plant(x,y,.21)
# Villa boundary and balcony, side walk strips
rect(1.7,6,9.6,15,'#f1eee7',ink,1.25)
rect(6.3,4.2,5,1.8,'#d0e2de','#4a7772',.9,[3,2]);plabel(8.8,5.23,'BALCONY ABOVE',8,True)
plabel(6.5,11.9,'ROCKY VILLA',16,True);plabel(6.5,12.65,'9.60 × 15.00 m',10);plabel(6.5,13.25,'GROUND + FIRST FLOOR',9)
rect(.35,6.1,1.15,14.7,'#d8d2c5','#acaa99',.35)
rect(11.5,6.1,1.15,14.7,'#d8d2c5','#acaa99',.35)
# covered drainage routes conceptual
line(.21,6.2,.21,20.9,'#428794',.75,[3,3]);line(12.8,6.2,12.8,20.9,'#428794',.75,[3,3])
# rear garden, service zone only; no fixed septic location
rect(.5,21.4,4.4,3.95,grass,'#a9b59c')
for yy in [21.7,22.85,24.0]:rect(.85,yy,3.7,.74,'#b1c39e','#809d71')
plabel(2.7,25.7,'KITCHEN GARDEN',9,True)
rect(5.2,21.4,3.6,3.95,'#dcd1bd','#b6a387')
rect(5.65,21.8,2.7,.62,walnut);plabel(7,23.45,'REAR PATIO',10,True);plabel(7,24.0,'BENCH / TABLE',8)
rect(9.1,21.4,3.45,3.95,'#e2e4dc','#8d9b8e',.7,[5,3]);plabel(10.8,22.32,'C • SERVICE',10,True);plabel(10.8,22.85,'STUDY AREA',9);plabel(10.8,23.55,'DRYING /',9);plabel(10.8,24.06,'UTILITIES',9)
# Candidate overhead zone projected onto roof at SW, diagrammatic.
rect(2.05,17.6,2.6,2.7,'#cadee1','#3e7f8b',1.25,[4,2]);plabel(3.35,18.62,'B • ROOF',9,True);plabel(3.35,19.18,'TANK ZONE',9)
plabel(7.6,20.35,'Ground layout; B is on roof only',9,col=muted)
# plot and N label
line(-.65,0,-.65,26);line(-.85,0,-.45,0);line(-.85,26,-.45,26);c.saveState();a,b=pos(-.95,13);c.translate(a,b);c.rotate(90);center(0,0,'26.00 m',11,True);c.restoreState()
line(0,26.55,13,26.55);line(0,26.35,0,26.75);line(13,26.35,13,26.75);plabel(6.5,27.12,'13.00 m',11,True)
line(14.2,2,14.2,.25,ink,1.5);line(14.2,.25,13.95,.65,ink,1.5);line(14.2,.25,14.45,.65,ink,1.5);plabel(14.2,.02,'N',12,True)
# right column
rx=438; y=H-123
def section(title,body):
 global y
 text(rx,y,title,15,True);y-=20
 import textwrap
 for p in body:
  for l in textwrap.wrap(p,99):text(rx,y,l,11,col=ink);y-=15
  y-=5
 y-=11
section('01  Garden and arrival',[
 'West: one parking bay (3.3 × 5.5 m) with permeable paving. Central 1.4 m pedestrian route. East: small lawn, low planting, seating and utility access.',
 'Rear: kitchen garden, seating patio and service area. Keep both side routes clear for maintenance and drainage. Exact gates, turn, paths and levels need survey.'])
section('02  A — underground storage candidate',[
 'Reserve a northeast study area only, with a secure inspection hatch, pump connection and maintenance access. This is a Vastu preference, subject to civil and plumbing approval.',
 'Confirm municipal road reservation, structural clearances, flood and groundwater levels, sanitary separation, contamination protection, and excavation safety. Relocate if these checks fail.'])
section('03  B — overhead storage alternative',[
 'If gravity storage is preferred, reserve a rear-west / southwest roof study zone, visually screened where permitted. Use only structurally verified support, connections and safe access.',
 'Because a third-floor office is planned, consider a ground-level storage + pressure-pump arrangement as an alternative. Final system and tank capacity depend on supply and demand.'])
section('04  C — rear service and drainage',[
 'Keep the rear service zone accessible for drying and utility equipment. No septic tank, soakaway or sewage route is fixed. Confirm sewer availability and hydrology before selecting sanitation locations.',
 'Route clean roof runoff separately from wastewater, and direct stormwater to an approved discharge point. Engineer grading, rainwater collection and overflow.'])
section('05  Design status',[
 'Blue dashed areas are reservation zones, not tank sizes or construction details. Verify current Nepal NBC 208, local permits and a licensed engineer’s coordinated structural/plumbing design.',
 'Original lot and road dimensions are owner-reported. No excavation, structural work or tank installation should be set out from this concept.'])
text(30,22,'CONCEPT ONLY   /   1:138 APPROX. ON A3 AT ACTUAL SIZE   /   DO NOT SET OUT CONSTRUCTION FROM THIS SHEET',9,True,muted)
c.showPage();c.save()
