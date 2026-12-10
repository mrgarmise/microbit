# Rebuild AIDA D01

All design dimensions are millimeters. The build datum is the center of the stationary mast on the base underside. Positive Z is up, +Y is toward the audience, and the audience’s right is −X. The assembly STEP uses this datum. Plate STL origins are centered on X/Y and sit on Z0. The GLB uses glTF Y-up and meters. It includes the transparent enclosure envelope and an animated rotor plus radial slide nodes. Prints use real structural geometry only.

The qualified environments can be used directly from the AIDA folder. These are the baseline dependencies. Project sources do not need Charlie or Print Manager at runtime, except for the hold-package validator and installed Bambu CLI profiles.

```bash
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
aida_cad="$HOME/Projects/SkillLibrary/environments/cad/bin/python"
aida_mesh="$HOME/Projects/SkillLibrary/environments/bambu/bin/python"
"$aida_cad" design/build.py
"$aida_cad" design/assemble.py
"$aida_cad" design/drawings.py
"$aida_mesh" design/verify.py
"$aida_mesh" design/preview.py
python3 design/traces.py
python3 design/slice.py
"$aida_cad" design/layer_review.py
python3 design/package.py
"$aida_mesh" design/audit_delivery.py
python3 design/package.py --zip
```

Build123d 0.14.0 exports the STEP and both STL coordinate variants. The separate mesh environment uses trimesh 4.12.2, NumPy, SciPy, NetworkX, Shapely and Pillow. Matplotlib generates printable assembly diagrams in the CAD environment. FFmpeg with libx264 produces the 20-second preview. The local Bambu Studio CLI wrapper expects installed A1 mini BBL presets. `design/slice.py optional_job_names` updates a chosen list of jobs. The local Print Manager 0.10.9 product contract and SkillLibrary validation tool inspect the staged package without submitting it. Use a new revision of the staged package if the geometry or manufacturing requirements change.

The native Blender preview was imported from the latest GLB. To reproduce it, run `~/.local/bin/blender-limited -b -noaudio --factory-startup --python design/import_blender.py`.

The ZIP includes individual CAD, actual sliced G-code and 3MF, the unapproved product package, assembly documentation, and numerical evidence. Bambu G-code is supplied as slicing evidence. It has not been dispatched. The motion view omits the clear cover to keep the mechanism visible. The static review drawing and GLB depict the cover. Open the GLB in a glTF viewer to inspect the clear enclosure and the complete assembly.
