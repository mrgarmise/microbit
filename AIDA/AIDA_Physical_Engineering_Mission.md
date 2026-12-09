# AIDA — Complete Physical Engineering and Manufacturing Mission
**Assisted Intelligence Deterioration Apparatus**  
Revision 1.0 · December 9, 2026 · Codex execution brief

## 1. Mission and authority

Independently engineer a complete, printable, working-design prototype of AIDA, Charlie’s comic ventriloquist puppet: a head in a transparent dry laboratory jar, with four mechanically selectable appearances representing the progressive deterioration of the same assistant. Deliver actual editable CAD, manufacturing files, assembly guidance and reproducible digital verification, not merely a proposal or render. Perform as much of the end-to-end workflow as the local tools and evidence permit. Resolve ordinary engineering decisions autonomously and document them. Do not require approval for routine design iterations. Stop short of physical printing, purchases, wiring energized hardware, flashing a connected controller or moving actual actuators without the owner’s explicit authorization.

Use existing qualified local Blender, build123d, parametric manufacturing, mesh QA, mechanism and Bambu Studio skills where suitable. Inspect the local environment and existing reusable eye designs before deciding whether to reuse them. Do not modify Charlie, Print Manager, installed skills or unrelated projects. Preserve pre-existing files and uncommitted changes. Suggested working directory: `~/Projects/PRINTING/AIDA/`; adapt to an existing AIDA project if present. Keep all mission outputs together. Do not assume a remote repository exists or create/publish one without authorization.

## 2. Product definition and design lock

AIDA is a deliberately primitive peripheral, not a second autonomous robot. Charlie supplies personality, dialogue and performance direction. The puppet has exactly one physical set of expressive eyes, one luminous mouth, four passive interchangeable masks and a single powered carousel mechanism. The jar is dry, not a liquid-filled tank or pressure vessel. A stationary transparent outer cover surrounds the moving assembly. Prefer a clear commercially obtainable cylindrical vessel or acrylic tube with removable printed base and top; no expectation that an ordinary FDM print will be optically clear.

### Non-negotiable requirements

- One micro:bit, preferably V2, and the owner's existing edge-connector breakout board.
- Exactly three eye servos: independent left/right horizontal rotation and shared vertical movement. No independent vertical movement, eyelids, moving jaw or neck motor.
- One additional motor for indexed personality changes. No other powered actuators. Prefer a digitally driven geared stepper with an appropriate driver if it meets torque and packaging needs. No PCA9685 or other servo expansion board unless the owner separately changes this constraint.
- The micro:bit’s own red 5×5 LED matrix is the mouth. Make the entire matrix visible through each mask using a suitable fixed aperture/diffuser. Do not add a separate mouth display or LEDs.
- Use the micro:bit V2 speaker if practical; provide acoustic openings and service access. Host audio is an acceptable fallback if the onboard speaker is too quiet or conflicts with servo timing. No mandatory extra audio electronics.
- Electronics, eye/mouth module, and all wires remain stationary relative to the base. Passive mask carousel only; no slip rings or rotating wires. The two yaw servos may move with the limited-travel eye cradle, with appropriate flex wiring.
- Four interchangeable personality shells on a carousel, nominally separated by 90°. Their eye and mouth apertures mate to the same fixed expressive module.
- A single indexing motor powers the entire transformation, including visible mask disengagement, transport, and reengagement, through cams, ramps, followers, springs, levers or equivalent passive mechanisms. No hand intervention during normal changes.
- No camera, independent AI computer, additional decorative electronics, fluid circulation, smoke, or feature creep.
- A1 mini Combo manufacturing compatibility; nominal build envelope 180 × 180 × 180 mm, verified against the installed slicer profile and real usable clearance. Split oversized pieces into mechanically sound modules. Use the existing Print Manager contract without inventing its schema.

## 3. Industrial and character design

Victorian laboratory specimen, retro-futurist automaton, darkly funny rather than gruesome. AIDA is the same person at four stages of occupational burnout, not four unrelated characters. Develop one coherent sculptural identity and four variations with matching eye/mouth locations. Exaggerated eyes are the principal means of expression. Favor ivory/porcelain, brass, dark brown/black and restrained copper/verdigris accents, using the available four-color system or separately printed inserts. Color is secondary to recognizable physical changes; ensure each stage works even in monochrome. Avoid unnecessary multicolor purge and supports.

| ID | Stage | Visual and behavioral direction |
|---|---|---|
| 0 | Factory Fresh | Smooth pristine face, polished fittings, neat hair, innocent accommodating expression; eager attentive eyes. |
| 1 | Overworked | Slight tarnish, crooked spectacles or equivalent safe decoration, worried brow and increasingly nervous expression. |
| 2 | Disillusioned | Cracked-looking but structurally intact shell, disheveled hair, verdigris accents, cynical or weary brow; slow dismissive gaze. |
| 3 | Warranty Expired | Battered shell, missing-looking cosmetic panels, visible imitation machinery; uninhibited, frank, unimpressed expression. |

Include a nameplate: `AIDA — Assisted Intelligence Deterioration Apparatus`, and subtle I–IV identifiers on the shells. All spectacles, hair, eyebrows and trim must clear the complete motion envelope. Cracks and exposed machinery are decorative geometry, not structural defects. Avoid fragile projections. Make face panels removable individually without destroying the apparatus. Keep rear/side views presentable through the transparent vessel; a fixed rear shroud is acceptable only if it does not spoil the visible transformation, maintenance or clearance.

## 4. Engineering architecture

### 4.1 Eye cartridge

Investigate Charlie’s existing nominal 32 mm eyeball geometry if available; otherwise create suitable spherical eyes. Nominal 32 mm diameter and targets of ±35° yaw per eye, ±30° shared pitch are starting points, not validated limits. Design a removable cartridge with two independent yaw pivots on a shared pitch cradle (or mechanically equivalent three-actuator arrangement). Prefer pivots through or close to the globe centers, with the common pitch axis through both globe centers where feasible. Include accessible horn fasteners, bearings/bushings as appropriate, mechanical stops, servo linkage adjustment, and realistic servo dimensions, output spline/horn and screw access. Avoid relying on servo shafts as unsupported load-bearing pivots where unnecessary.

Demonstrate neutral, synchronized left/right, cross-eyed, wall-eyed, side-eye with one eye centered, and shared up/down/eye-roll poses. Evaluate combined yaw/pitch positions; disclose any coupling or restricted gaze envelope, not just the nominal servo angles. Park eyes in a validated neutral pose before a mask change. The passive mask must never strike a globe, linkage, servo horn, wiring or mouth assembly, even accounting for tolerances and misalignment. Consider spherical surfaces and safe aperture edges; the eyes are physically moving globes, not merely rotating pupils in a render.

### 4.2 Mask carousel and transformation

Investigate radial-slide mask carriers driven by a fixed cam track and followers as the preferred concept. Compare with an axial lift, combined radial/axial cam, or other simple mechanism if packaging or torque makes the radial design impractical. Choose the simplest viable design preserving the visible “pop off, rotate away, pop on” effect. The mask currently engaged at the front must first clear the fixed eye/mouth assembly, then travel around it; the next mask must approach without interference and seat repeatably. Do not rely on a mask passing through a solid object or on impossible instantaneous motion.

Develop a continuous, physically realizable cam law with adequate dwell, smooth ramps, positive follower retention or quantified preload, and a repeatable seating interface. Design both directions if feasible; otherwise explicitly lock the protocol to forward-only indexing and demonstrate wraparound from IV to I. Verify all four positions and all permitted transitions, including multi-step selection. Include carrier guides, anti-rotation features, ring support/bearings, retention, backlash management, alignment features, and provisions for maintenance. Avoid overconstraining the carousel with incompatible motor stops and detents. The mechanism must not require a hard stall for normal indexing or force a mask against the eyes. Analyze cam force, motor torque, peak contact loads, friction, wear and resistance to jam. Give the cam and follower a credible printable surface and orientation. Where springs, pins, magnets or fasteners improve reliability, justify a minimal BOM; do not invent an all-printed constraint.

Prefer a small 28BYJ-48-class geared stepper with ULN2003-class driver as an initial candidate, not a fixed selection. Use actual motor variant voltage, gear ratio, measured/verified stepping behavior, available torque at intended speed and representative driver losses. Do not assume exactly 2048 or 4096 steps per output turn for every variant. Alternative geared motors are acceptable only with a credible control/index scheme within the four-actuator budget. Use a home sensor or equivalent absolute index feedback and a repeatable seating mechanism; evaluate whether single home plus relative counting is adequate after a missed step or jam. If necessary add passive markers and a fixed position sensor, not another actuator. Avoid blind position assumptions after resets or faults. Provide a defined manual recovery procedure, safe power-off behavior, and a method of isolating motor drive during maintenance.

### 4.3 Jar, frame and servicing

Create a parametric enclosure interface: internal diameter, clear height, wall/lid geometry, mounting lip, electronics depth, fixed core location, carousel radius, mask travel and service clearance. Determine the minimum credible jar size from the swept envelope, then recommend one practical standard vessel size or size range. Do not claim an unknown existing jar fits. Include stationary base with anti-tip stability, power/USB access, nonblocking ventilation for dry electronics, lid retention, guarded drive and pinch points, and access for removing the vessel and replacing masks/servos. Prevent loose parts falling into the mechanism. No pressure or sealed-liquid features. Ensure a sensible assembly order with tool access and no trapped hardware. Consider wiring strain relief and keep cables away from cams. The clear cover must be installed for normal demonstrations; do not rely on it to carry mechanical loads unless engineered for that purpose.

### 4.4 Electrical design and firmware boundary

Determine exact micro:bit model/runtime and breakout board only from available evidence. If unavailable, model a replaceable breakout mounting tray with an adjustable envelope and label all board-specific connections provisional. The previous discussion assumed V2; V1 lacks onboard speaker and microphone. Prefer standard micro:bit PWM channels P0/P1/P2 for eye servos, and ordinary GPIO for a stepper driver. Initial candidate stepper pins P8/P13/P14/P15, home P16; audit against actual runtime, LED matrix, audio, I2C, SPI, touch and any breakout circuitry. These are candidates, not an approved pinout. Verify three simultaneous servo channels with chosen firmware and display operation. In particular, check P0 audio/speaker conflicts and shared PWM timing. If concurrent onboard audio is unsupported, preserve the 3-servo design and use Charlie-host playback rather than adding a servo board. Do not claim a firmware test was performed unless actually run; this physical mission may build a minimal offline compile/simulation feasibility check but not the full software application.

Use external regulated actuator power sized from credible simultaneous transient/stall loads and driver requirements; include margins, distribution, decoupling, wiring gauge, ground reference, protection and switch/disconnect. Do not power servos from the micro:bit 3V or USB pins. Avoid backfeeding the USB or 3V rail; verify logic voltage compatibility and motor inductive protection. Use separate actuator power and USB controller power if suitable, with common signal ground and explicit wiring. Record supply voltage and estimated/measured current budget separately. Design to prevent uncontrolled motion at boot or reset. Do not energize hardware in this mission.

## 5. Work software handoff — stable shared interface

Produce `interface/AIDA_INTERFACE.md` and machine-readable `interface/aida_hardware.json` with schema version, actual/provisional hardware status, pin assignments, eye sign conventions, normalized range and calibrated limits, index positions, allowed directions, home method, motion times, safe states, and audio strategy. Also provide a simple state-machine diagram and trace examples for each allowed transition. The software Work session will consume this contract; do not implement Charlie dialogue, cloud services or a second AI runtime in this mission.

Suggested logical API (transport details may be refined and versioned): newline-delimited JSON over USB serial, request IDs, finite acknowledgements/completions/errors, timeouts and capability query. Provide `GET_STATUS`, `GET_CAPABILITIES`, `HOME`, `SET_EYES` (left_yaw, right_yaw, common_pitch in normalized -1..+1, positive yaw = audience right, positive pitch = up), `SET_MOUTH` (25 brightness values or documented animation frame), `SELECT_STAGE` (0..3), `STOP` and explicit `RESET_FAULT`. Document whether stop means decelerate/hold or deenergize, and the resulting position uncertainty. No automatic movement on connection or reboot; require explicit home/enable as appropriate. Use states UNHOMED, HOMING, READY, TRANSITIONING, FAULT, STOPPED or equivalents. Mask selection should park eyes and mouth, initiate movement, confirm seating/index, report stage, and only then resume expressive motion. Block unsafe commands while moving. If sensing cannot prove seating, explicitly describe what is inferred and the limitations. Never report a successful selection solely because a command was sent. Preserve stable stage IDs even if visual design changes. Supply a simulated transformation timing profile so software can be tested before hardware exists.

## 6. Digital engineering and iteration

1. **Discover and establish baseline.** Inventory available CAD/slicer tools, skills, local hardware evidence and relevant existing eye assets. Record software versions and constraints. Inspect Print Manager’s real package schema and any validation commands read-only. Write the design assumptions register and identify blocking measurements. Continue using parametric placeholders when safe; do not fabricate physical measurements.
2. **Mechanism concept selection.** Build simplified collision geometry and compare viable carousel mechanisms, drive selection, and jar sizes. Select with explicit criteria: clearance, torque, alignment, manufacturability, serviceability and theatrical effect. Reject mechanisms with unresolved fundamental interference. Develop quantitative tolerance stackups and design margins rather than assuming visually pleasing geometry is viable.
3. **Detailed engineering.** Implement the entire assembly, four distinct mask models, eyes, frame, cam, carriers, gears/drive, controller tray and enclosure interfaces as editable source. Include hardware envelopes and purchased-part references. Separate functional mating geometry from sculptural face meshes. Use consistent millimeters, datum frames and versioned parameters. Rebuild from source without manual reconstruction. Design intentional supports/bridges or use mechanical splits to minimize them.
4. **Motion and interference.** Simulate the assembly using actual part geometry or conservative envelopes, not a decorative animation alone. Test all four seated poses, all legal transitions including wraparound, eye poses and joint limits, full cam/follower motion, jar walls, hardware fasteners, wiring envelopes and tooling access. Sample finely enough to bound missed collisions; use adaptive refinement near minimum clearances or conservative swept volumes. Include tolerance variation and quantify minimum clearance in millimeters. Validate index error, seating repeatability and cam contact/retention. Evaluate combined pitch/yaw eye clearance. Record each intended contact separately from true interference. If a collision exists, revise and rerun. State what the simulation cannot establish, especially real friction, flex, wear and backlash.
5. **Loads and electrical feasibility.** Compute masses, center of gravity, tip stability, servo load, drive torque and supply current with conservative material/friction ranges, and show assumptions/sensitivity and safety margin. Include motor speed/torque curves where known. Evaluate jam and failure behavior, follower load and fatigue-prone features. Audit pin and runtime feasibility using authoritative documentation or local source; if no network access, record that limitation and do not pretend verification occurred.
6. **Manufacturing and slicing.** Export individual printable meshes/3MF and verify watertightness, manifoldness, dimensions, thin walls, print orientation and hardware fit. Use installed Bambu Studio A1 mini profile to actually slice where possible. Verify no bed/height violations and record material, time, support, purge and plate quantities; if the slicer cannot run, report clearly and do not label plates qualified. Prefer separate colored components where lower waste. Use practical PLA/PETG materials according to load and wear, available inventory and printer compatibility; document tradeoffs. Do not schedule prints automatically. Organize plates in a useful assembly/dependency order, with each print contributing to the final apparatus. Avoid disposable test coupons; a reusable functional eye or carrier module can serve as the first mechanical validation.
7. **Review and handoff.** Produce a complete engineering report and concise `START_HERE.md`. Generate an accurate assembly GLB and a playable animation/video of the four stage changes, including close-up of disengagement and reengagement. Include dimensioned drawings, exploded views and views of all four personalities. Use actual design geometry for previews. Explicitly distinguish visually illustrative renders from numerical validation. Package only files that exist and verify archive integrity, units, dependencies and hashes. Report unresolved blockers and recommended first physical assembly sequence.

## 7. Required deliverables

Use the following structure or a clearly documented equivalent. All artifacts must be local and reproducible; no external paid generation service is required.

```text
AIDA/
  START_HERE.md
  README.md
  design/                    # editable parametric CAD, Blender sources, rebuild scripts
  manufacturing/
    parts/                   # named STL or 3MF per printable part
    plates/                  # Bambu Studio projects and slicing reports, where supported
    packages/                # Print Manager-compatible jobs with correct manifests
  assembly/                  # ordered illustrated instructions, dimensions, exploded views
  electronics/               # BOM, wiring schematic, pin audit, power/current calculations
  interface/                 # AIDA_INTERFACE.md, aida_hardware.json, motion/state traces
  verification/              # automated tests, motion data, collision/torque/tolerance reports
  previews/                  # assembly GLB, four-stage views, playable mechanism animation
  release/                   # complete ZIP, SHA256 manifest, release status
```

BOM must distinguish confirmed owner inventory, suggested purchases, printable parts, and unknown items. Include exact dimensions/specifications for all nonprinted components, alternatives when possible, and quantities. Do not assume the owner has MG90S servos, a particular driver, sensor, jar or supply simply because mentioned previously. Provide assembly tooling and fastening guidance. Provide a calibration and physical acceptance checklist: actuator power and idle behavior; independent eye yaw/shared pitch; mouth visibility and speech synchronization (future software); repeatability of all four indexes; clearance throughout changes; recovery after interrupted motion; endurance cycling with inspection; access and safe service. Physical results remain untested until the owner builds it.

For Print Manager, discover and follow the actual `PRINT_MANIFEST.json` schema and qualification rules rather than guessing fields. Keep packages staged inside AIDA and do not write to a watched Inbox or Ready folder unless explicitly authorized. No printer dispatch, even if a package passes digital checks. If Print Manager unavailable, deliver standard manufacturing packages plus an explicit integration blocker.

## 8. Acceptance gates and honest release status

| Gate | Evidence required |
|---|---|
| G0 Scope | Hardware budget and four passive faces respected; assumptions documented. |
| G1 Mechanical | Editable complete assembly; actual intended motion, positive clearances accounting for documented tolerances, compatible jar envelope and repeatable seating. |
| G2 Load/electrical | Credible torque and power margins, safe wiring, provisional vs confirmed runtime/pins distinguished. |
| G3 Manufacturing | Printable meshes pass checks; real slicing/plate validation when possible; full assembly and BOM. |
| G4 Integration | Versioned interface JSON and documentation, safe state transitions and examples, compatible packages or explicit blockers. |
| G5 Delivery | Rebuildable sources, previews, complete checked archive, reports, and first physical validation plan. |

Mark each gate PASS, FAIL, BLOCKED or NOT RUN with evidence paths, numerical results and limitations. A visually successful model alone is not a mechanical pass. A simulated prototype is not hardware-qualified. Do not mark physical, firmware-on-device, print-fit, endurance or audio tests passed without actual authorized execution. If owner-specific dimensions remain unknown, release a parametric **digital prototype pending measurement**, not a manufacturing-approved final. If any essential safety or mechanical gate fails, retain work and provide a clear blocker list; do not silently reduce requirements or hide failed experiments.

## 9. Final response to owner

Report the selected mechanism, hardware budget, jar envelope, measured versus assumed inputs, minimum verified clearance, torque/power margins, total estimated print plates/material/time (where actually sliced), release status and the location of the ZIP and `START_HERE.md`. Identify precisely what the owner must measure, obtain or approve before physical printing. Include what was not verified and any independent design decisions that changed the preliminary concept. Supply the shared interface path for the future Work software mission. End with the most useful next action, not a new feature proposal.

**Definition of success:** a complete digitally engineered, mechanically credible, reproducible AIDA prototype that preserves the joke and the minimal electronics: one puppet, three eye servos, one index motor, 25 mouth pixels, four stages of assistant deterioration.