# Villa concept 02
A conceptual two-storey north-facing house for a rectangular 13 × 26 m plot. The 9.6 × 15 m body includes five bedrooms (three below), four bathrooms, two living rooms, one kitchen, prayer, upstairs laundry/study/flex area, and a 5 × 1.8 m balcony. All dimensions are planning dimensions; verify survey, title, local regulations, structural and MEP design before construction.
## Generate
Python 3.11+ and pip packages reportlab and ezdxf. From this directory run:
```sh
python -m pip install reportlab ezdxf
python villa.py
python build_viewer.py
node test_viewer.cjs
```
Outputs: A3 Villa_Concept.pdf, Villa_Plans.dxf (metres, site/plans/elevation arranged across model space), Villa.obj and Villa.mtl (keep together), villa_geometry.json, offline Villa_3D.html. Test writes SVG render snapshots with a mock canvas. Browser controls require a real browser. The exterior illustration is a style reference only; it does not establish openings, exact materials, dimensions or terrain.
