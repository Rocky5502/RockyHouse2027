from pathlib import Path
import json
g=json.loads(Path('villa_geometry.json').read_text())
Path('Villa_3D.html').write_text(Path('viewer_template.html').read_text().replace('__GEOMETRY__',json.dumps(g,separators=(',',':'))))
