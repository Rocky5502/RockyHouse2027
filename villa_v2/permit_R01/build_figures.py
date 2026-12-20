from pathlib import Path
from io import BytesIO
from PIL import Image, ImageChops
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A3
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
p=Path(__file__).resolve().parent
out=p/'Villa_R01_Design_Figures.pdf'
W,H=landscape(A3)
c=canvas.Canvas(str(out),pagesize=(W,H))
c.setTitle('Rocky Villa R01 | Design figures')
rows=[
('01 | North approach — approximately 50 m','Front_50m_R01.webp','Illustrative distant street view. Actual road and surroundings must be surveyed.'),
('02 | North-facing villa','Villa_Exterior_R01.webp','East balcony on the left, west parking on the right, as seen from the north.'),
('03 | Garden and outdoor living','Garden_Design_R01.webp','Landscape mood reference. Site drawing S01 governs placement and clearances.'),
('04 | Ground-floor bedrooms','../gallery/Ground_Sleeping.webp','Parents’ suite and other bedrooms — material and furniture inspiration.'),
('05 | Ground-floor family spaces','../gallery/Ground_Family.webp','Living, single kitchen and dining — furniture and lighting inspiration.'),
('06 | Circulation and utilities','../gallery/Circulation_and_Utility.webp','Bathroom, worship, staircase and service-space visual references.'),
('07 | Upper-floor bedrooms','../gallery/Upper_Sleeping.webp','Sleeping and private spaces — illustrative finishes.'),
('08 | Upper-floor family spaces','../gallery/Upper_Family.webp','Upper living and balcony — illustrative finishes.')]
def header(title,n,desc):
    c.setFillColor(HexColor('#f6f4ee'));c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(HexColor('#21382e'));c.setFont('Helvetica-Bold',25);c.drawString(36,H-44,title)
    c.setFont('Helvetica',11);c.drawString(37,H-65,desc)
    c.setStrokeColor(HexColor('#a4b5a4'));c.line(36,H-77,W-36,H-77)
    c.setFont('Helvetica',10);c.drawString(36,18,'ROCKY VILLA 2027  |  R01  |  CONCEPT VISUALS ONLY — NOT FOR CONSTRUCTION')
    c.drawRightString(W-36,18,f'{n:02d} / 09')
def put(path,x,y,w,h):
    im=Image.open(path).convert('RGB')
    if path.name.startswith("Model_"):
        bg=Image.new("RGB",im.size,im.getpixel((0,0)))
        box=ImageChops.difference(im,bg).convert("L").point(lambda v: 255 if v>15 else 0).getbbox()
        if box:
            x0,y0,x1,y1=box;im=im.crop((max(0,x0-20),max(0,y0-20),min(im.width,x1+20),min(im.height,y1+20)))
    im.thumbnail((1400,1400))
    iw,ih=im.size
    s=min(w/iw,h/ih)
    b=BytesIO();im.save(b,format='JPEG',quality=70,optimize=True);b.seek(0)
    c.drawImage(ImageReader(b),x+(w-iw*s)/2,y+(h-ih*s)/2,iw*s,ih*s)
for i,(title,path,desc) in enumerate(rows,1):
    header(title,i,desc)
    put(p/path,36,42,W-72,H-129)
    c.showPage()
header('09 | Coordinated 3D model',9,'Concept cutaways generated from R01 geometry; the measured architectural drawings govern.')
gap=16;w=(W-72-2*gap)/3
for j,(name,label) in enumerate([('Model_all_R01.png','Whole villa'),('Model_ground_R01.png','Ground floor'),('Model_upper_R01.png','First floor')]):
    x=36+j*(w+gap)
    c.setFillColor(HexColor('#21382e'));c.setFont('Helvetica-Bold',15);c.drawCentredString(x+w/2,H-115,label)
    put(p/name,x,60,w,H-200)
c.showPage();c.save()
