# AIDA host contract 1.0.0 · hardware D01

Send one UTF-8 JSON object per line over USB CDC at 115200, with unique string `id` and string `cmd`. Limit requests to 512 bytes. The target returns a single `ack` within 250 ms for accepted requests, then one `done` or `error` with the same ID. A rejected request returns an `error` directly. Host must use a new connection epoch after reconnect. A repeated ID in an epoch replays the cached terminal response/pending ack and never restarts motion. In-progress mechanical commands are exclusive. Report `state`, `stage` (0–3 or null), `fault` (code or null), `armed` and `seat_evidence` in status. The latest verified stage is published only in READY.

| Command | Input and completion |
|---|---|
| GET_STATUS | Any state. Immediate state snapshot. |
| GET_CAPABILITIES | Any state. Return contract revision, stage map, axes, media and calibrated status. |
| HOME | UNHOMED or READY. Park, then seek stable Gray 00 edges and reapproach its calibrated center forward (CCW when viewed from above). Entire operation ≤40 s or FAULT. |
| SELECT_STAGE | READY. Required integer `stage`. Same stage is an immediate no-op. For any other stage, blank the matrix, command neutral eyes and wait ≥450 ms. Advance forward through each intermediate strobe. Stop on a verified target. Budget 450 ms plus 6 s per index. |
| SET_EYES | READY. Three finite scalars `left_yaw`, `right_yaw`, `common_pitch` in [−1,+1]. Left/right are audience view. Reject out-of-range inputs. Return when target signals have been written. |
| SET_MOUTH | READY. `pixels` array of exactly 25 integers 0–255, row-major, top-left first. Return after updating the frame. |
| STOP | Any state. Cancel active request with `STOPPED`, cease pulses, disable driver and servo signal buffer, blank mouth. Then return `done`, `state:STOPPED`, `stage:null`. Position is now unknown. |
| RESET_FAULT | FAULT/STOPPED. Clear software latch and enter UNHOMED with drives disabled. Require an explicit HOME. |

`SELECT_STAGE` errors include BAD_ARGUMENT, BUSY, NOT_READY, WRONG_INDEX, INDEX_MISSING, INDEX_UNSTABLE and TIMEOUT. Integrated loss of a powered electrical link calls for STOP via host watchdog where available. Neither USB connection nor reboot homes or enables motion. A physical actuator switch is the maintenance isolation. The first powered servo command may cause the eyes to settle or jump. Establish and verify the horn center and reset/boot behavior during physical commissioning. The mask geometry is screened with the full simulated gaze envelope because eye parking is open-loop.

The controller accepts index only after several consistent samples with strobe active and expected Gray code. Between strobes the stage is unknown. On HOME find Gray 00 leading and trailing edges at creep speed, estimate the center, then reacquire the leading edge on the next forward circuit and advance to the calibrated center. On later changes seek the next expected coded strobe, creep to center, and stay within the dwell. A valid index proves rotor angle within the optical window. It infers radial seating via the captive cam, so it does not detect a disconnected follower or missing mask. Disabled/STOP, timeout, jam or unexpected code invalidates position. Keep a low-current or qualified hold strategy while READY; driver thermal characterization is pending.

```mermaid
stateDiagram-v2
  [*] --> UNHOMED
  UNHOMED --> HOMING: HOME
  READY --> HOMING: HOME
  HOMING --> READY: verify Gray 00
  READY --> TRANSITIONING: SELECT_STAGE
  TRANSITIONING --> READY: verify target
  HOMING --> FAULT: timeout or bad code
  TRANSITIONING --> FAULT: timeout or bad code
  HOMING --> STOPPED: STOP
  READY --> STOPPED: STOP
  TRANSITIONING --> STOPPED: STOP
  UNHOMED --> STOPPED: STOP
  FAULT --> UNHOMED: RESET_FAULT
  STOPPED --> UNHOMED: RESET_FAULT
```

Example request `{"id":"s7","cmd":"SELECT_STAGE","stage":0}`. If starting in READY stage 3, example replies are `{"id":"s7","type":"ack","state":"TRANSITIONING"}` and `{"id":"s7","type":"done","state":"READY","stage":0,"seat_evidence":"index_and_gray"}`. All source/target cases and negative examples are in `motion_traces.json`. Hardware times remain provisional.
