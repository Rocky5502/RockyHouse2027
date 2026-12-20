# Garden house concept

A two-storey study with a separate entrance walk, one ground-floor kitchen and a private bedroom level. All geometry is illustrative. Never set out construction or submit for permit from this study.

Run in a clean directory with Python 3.11+.

```sh
python -m pip install reportlab ezdxf
python house.py
```

The script writes House.pdf (A3, print at actual size), Plans.dxf (metres, site and two plans laid out horizontally), House.html (offline 3D, drag to orbit and scroll to zoom), House.obj and House.mtl (keep together, Z up). Existing outputs of these names are overwritten. In the DXF use zoom extents. The elevation and section are PDF diagrams only. The roof group is a cover, not a third floor.

Coordinates start at the front left. Depth increases toward the rear. North as reported is toward the road. Changing orientation requires a new layout review. Openings have symbolic thresholds. Floor areas are gross envelopes. Stairs, screen, furniture and windows are simplified solids. No survey, engineering, code certification, cost estimate or approval is implied.
