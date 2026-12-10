# Engineering baseline · D01

- Mission retrieved through the GitHub connector from `mrgarmise/microbit` default branch. Mission blob SHA `574055a417160b1d516339956b732618c6e61752`. Shell GitHub DNS failed. Work proceeded in the mission's proposed local directory. No remote writes were performed.
- Read Charlie Watchman v23 source report and local eye mesh inventory read-only. The selected Charlie E32 design uses closely integrated eyelid drives, six servos and 75 mm eye centers. The Cogley alternative uses 79 mm centers. Both exceed AIDA's hardware budget as supplied. The 32 mm nominal globe size is the reusable design input. AIDA uses 46 mm centers for a compact face and independently generated pivot sockets.
- CAD toolchain is the qualified SkillLibrary CAD environment. It actually reports build123d 0.14.0 and trimesh 5.2.2. The Bambu analysis environment supplies trimesh 4.12.2, Shapely and NetworkX. Blender 5.2.0 and Bambu Studio 02.09.02.62 are installed. Slicing uses the local CLI wrapper with separate disposable state and the installed system A1 mini 0.4 mm nozzle profile, Textured PEI, 0.20 mm layer height. A1 mini profile bed coordinates and support/filament overrides are included in the archive.
- Initial RAM available was 6.5 GiB, storage available 110 GiB. CAD and rendering run at lower priority, with thread caps and execution time limits. Printer and live owner Blender session were not used.
- Installed Print Manager 0.10.9 supports legacy single-print `PRINT_MANIFEST.json`, assembly and color manifests, and product contract 2.1. One manifest per package is required. The product package uses 2.1 to express quantities and material-specific constraints. Validation is read-only and AIDA-local. All physical release authority remains on hold.

| Input | Status | Impact |
|---|---|---|
| Eye and stage budget, controller family, printable height | Mission-defined | D01 respects the device count and stages. |
| Charlie globe | Digitally evidenced, nominal 32 mm | Starting eye size only; no assumption of existing reusable physical parts. |
| V2 board size, stepper/driver nominal, optical candidate | Vendor evidence | Physical lot, slot position and keepout remain unmeasured. |
| Breakout make, orientation, pin labels, plug depth | Owner measurement required | Tray, mouth support and wire routing need final capture. |
| Actual servo case and spline, horn geometry, idle/stall loads | Owner measurement required | Exact mounts, stops, pulse window and loaded motion are open. |
| Clear cover and lid shape | Nominal 300 OD / 294 ID / 207 tall, top disk 300 × 3 | Measure actual cover, fit clips and assess ventilation. |
| Dry friction, sliding wear, PETG directional stiffness | Modeling assumptions | Require captured motion/force and endurance checks. |
| Optical geometry and motor curve | Candidate/model | Require purchased-part confirmation and full indexing proof. |
