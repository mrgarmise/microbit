# AIDA · digital prototype D01

AIDA is Charlie’s four-stage laboratory puppet. A single geared stepper carries four passive shells around a fixed eye and mouth cartridge. The cam opens each shell by 16 mm, carries it around the mast, and closes the next shell in front of the same eyes. Exactly three servos provide independent left and right yaw and shared pitch. The micro:bit V2 matrix supplies the 25 red mouth pixels.

**Status: development hold pending hardware measurements and bench qualification.** The supplied CAD and Bambu projects are ready for digital review. The Print Manager package is staged here with approval false.

| Open | What it contains |
|---|---|
| [Motion video](previews/AIDA_D01_motion.mp4) · [Animated assembly GLB](previews/AIDA_D01.glb) · [Blender](previews/AIDA_D01.blend) | Four changes including IV→I, close-up and actual exported geometry. |
| [Assembly STEP](design/AIDA_D01_Assembly.step) · [Parametric source](design/build.py) | Named groups, editable part solids and rebuild scripts. |
| [Assembly sequence](assembly/ASSEMBLY.md) · [Dimensioned views](assembly/dimensioned_views.pdf) | Parts, tool access, clearances, fit-up and physical acceptance. |
| [Slicer report](manufacturing/plates/SLICE_REPORT.md) · [STL files](manufacturing/parts/) | A1 mini plates, print estimates and per-part files in bed coordinates. |
| [Electronics BOM](electronics/BOM.md) · [Wiring](electronics/WIRING.md) | Inventory status, provisional electrical parts and audited pin candidate. |
| [Work contract](interface/AIDA_INTERFACE.md) · [Machine-readable contract](interface/aida_hardware.json) | Commands, stable stage IDs and safety states plus timing traces. |
| [Engineering report](verification/ENGINEERING_REPORT.md) · [Gate status](release/STATUS.md) | Evidence, uncertainty, failure modes and qualification hold. |
| [Complete checked ZIP download](release/ARCHIVE.md) · [SHA-256](release/ZIP.sha256) | All mission outputs in one archive. |

First measure the edge breakout, micro:bit placement and actual servo geometry. Compare the measurements to the [assembly datums](assembly/dimensioned_views.pdf) and close the electrical and fit items for the reusable eye cartridge before authorizing its first physical test.
