# Rocky Villa 2027 | R01 design freeze

**Architectural pre-submission set only. Not a signed permit application, approved design, or construction set.**

The owner selected the Version 2 two-storey, five-bedroom concept. R01 retains the approved planning geometry (13 × 26 m assumed plot, 9.6 × 15 m building, G+1, 5 × 1.8 m balcony). It fixes the balcony model slab depth from 1.5 m to 1.8 m and corrects elevation viewing orientation. The front is north, so east is on the viewer's left when facing the building from the road. Preserve the north-up plan and Vastu zoning. Photorealistic figures convey style only.

## Drawing register

| Set | Drawing ID | Contents |
| --- | --- | --- |
| 01 | S01 | Site, garden and area schedule |
| 02 | A01 | Ground-floor plan |
| 02 | A02 | First-floor plan |
| 02 | A03 | Roof coordination |
| 02 | A04 | North and south elevations |
| 02 | A05 | East and west elevations |
| 02 | A06 | Architectural section studies |
| 02 | A07 | Opening and area schedules |
| 03 | C01 | Water, sanitation and electrical coordination |
| 03 | C02 | Structural design and municipality checklist |

Print the three PDFs at 100% on A3 (specified sheet scales). The combined review PDF includes all ten sheets. Confirm the number of copies, scales and submission procedures with the municipality. All parcel/title, survey, right-of-way, regulatory clearances, structural calculations, engineering signatures and final MEP design are pending. The structural coordination set has no fabricated column/footing/reinforcement design. The first-floor envelope includes the stair void in its geometric area before official deductions. The future office is excluded from the current residential scope. Establish its design loads now if it is intended.

## Rebuild and inspect

From the repository root, using Python with reportlab, ezdxf, PyMuPDF, Pillow and Node.js:
```sh
python villa_v2/permit_R01/build_drawings.py
python villa_v2/permit_R01/build_model.py
cd villa_v2/permit_R01
node test_viewer_R01.cjs
```
The authoritative floor layout remains `../villa.py`; the R01 builder captures the wall records and adjusts only the identified balcony slab mismatch. CAD modelspace uses metres; view origins (x offsets in metres) are S01 0, A01 35, A02 70, A03 105, A04 north 140/south 175, A05 east 210/west 245, A06 A-A 280/B-B 315 and C01 350. No structural dimensions are certified. Window/door tags show nominal openings; swings, clear openings and engineering details are pending.

Validation records file integrity and geometry consistency, not code or regulatory compliance. Browser UI behavior remains subject to a real browser check.

## References
- [Kanchanrup Municipality](https://kanchanrupmun.gov.np/)
- [DUDBC official building-code index](https://dudbc.gov.np/pages/building-code/) (NBC 206:2024, NBC 105:2025, NBC 208 and relevant material/design standards)
- [Local Government Operation Act 2074](https://repository.lawcommission.gov.np/np/category/documents/prevailing-law/statutes-acts/) (sections 27–29, 43)

## Visual figures

`Villa_R01_Design_Figures.pdf` is a nine-page A3 presentation album with corrected north exterior, garden, five interior boards, and three 3D model views. The AI-generated visuals are illustrations, not survey photographs, dimensions, finished selections or construction drawings. Run `python villa_v2/permit_R01/build_figures.py` to regenerate it using the checked-in WebP files and earlier interior gallery.
