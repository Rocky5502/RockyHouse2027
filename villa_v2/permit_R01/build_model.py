"""Create the R01 offline viewer using the corrected R01 geometry."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
template=(here.parent/'viewer_template.html').read_text()
g=json.loads((here/'villa_geometry.json').read_text())
assert any(b[:6]==[4.6,-1.8,3.0999999999999996,5,1.8,.2] or (b[0]==4.6 and b[1]==-1.8 and b[3]==5 and b[4]==1.8 and abs(b[2]-3.1)<1e-7) for b in g['boxes'])
(here/'Villa_3D_R01.html').write_text(template.replace('__GEOMETRY__',json.dumps(g,separators=(',',':'))))
