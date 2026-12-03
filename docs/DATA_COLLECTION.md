# Camera-domain dataset for deployment validation

The 12-image camera pilot is now being used for a limited
[training-workflow experiment](MODEL_PILOT.md). Repeated framing checks are not
required to proceed with that experiment. The independent-data requirements below
apply to model validation and deployment; handheld pilot images do not satisfy
them merely by passing an upload or training job.

The next external input is a local folder of original, authorized photographs of
the sorting plate. The two audited public sources do not supply a defensible
training package with independent splits and genuine rejection examples. Do not
replace missing negatives with unannotated battery images, blank generated images,
or crops assumed to be empty. No additional public dataset audit is scheduled;
the requested two-candidate audit limit has been reached.

## Collect with the current firmware

1. Keep VMOT disconnected and motor simulation enabled. Use the mock-inference
   build; a trained model is not required for camera capture. Follow BRING_UP.md
   for logic power, board identification and flashing at the observed COM port.
2. Mount the camera over the actual plate. Fix its height, focus, plate background
   and expected item position. Record the setup and lighting in a session note.
3. Save original JPEGs from `http://192.168.4.1/capture` into ignored
   `captures/SESSION/`. Keep the full frame; firmware applies the center crop.
   A phone mounted in a comparable position can supply preliminary images if the
   board is unavailable, but those are not ESP32-CAM validation images.
4. Start with visual classes actually needed and distinguishable in this setup,
   covering each destination. For example: `paper`, `cardboard`, `plastic_bottle`,
   `food_scraps`, and `battery`. Use intact, harmless examples; do not handle
   damaged batteries, pressurized cans or broken lamps for this collection.
   Replicas must be identified as replicas and cannot establish real-item recall.
5. Capture `background` (empty plate), `unknown` (unmapped harmless objects), and
   `multiple_items` (two or more objects, including same-category pairs).
   A single known object with uncertain identity is not automatically `unknown`;
   resolve its label or exclude it. Reject classes do not prove exhaustive unknown
   or multiple-object recognition.
6. Include multiple distinct physical examples, views, placements, normal lighting
   changes and partial occlusion. Avoid collecting hundreds of nearly identical
   frames of one object. More frames do not create independent test examples.

## Record ownership and split identity

The capture tool maintains `captures/metadata.csv` across all session folders.
Its required columns are:

```text
path,label,object_ids,session_id,split,reviewed,notes
session03/paper-017.jpg,paper,object017,session03,training,false,
```

It additionally records `sha256,width,height,captured_at_utc`. The example above
illustrates the required fields, not a complete row to append manually.

Record the photographer/rights holder and permission for training and model
distribution. Do not assume downloaded product images are owned. Dataset images
stay outside Git. Collection filenames alone do not prove physical identity.

Assign whole physical objects and collection sessions to training, validation or
test before augmentation. Keep paired-object scenes in the same split as their
constituent objects. Reserve genuinely new objects/sessions for test and never
tune thresholds on that split. Every trained class needs examples in all three
sets; the tool's minimum coverage check is not a claim that one image is enough.
Sample sufficiency must be evaluated through per-class results and error counts.

Review every image, normalize labels against `components/fsm/waste_labels.def`,
and create the classification manifest described in DATASET_AUDIT.md. For
classification, `annotations` may be omitted; do not invent bounding boxes.
Archive the approved originals, record its SHA-256 and retain group/ownership
records. Run audit and prepare, then upload the three explicit splits to existing
Edge Impulse project 1168582. No project clone or API key is needed.

## Host capture utility

Use the existing Pillow environment, separate from the ESP-IDF environment:

```bat
.venv\Scripts\python tools\data\capture.py --help
.venv\Scripts\python tests\test_capture.py
```

The computer running this utility must reach the ESP32 AP. Phone verification
does not give the development computer a route to `192.168.4.1`. Prefer a second
network adapter if available, or explicitly connect the capture computer to the
ESP32 AP when ready; its internet connection may be interrupted. No tool changes
Windows networking automatically. No AP password is supplied to this script.

Default endpoint: `http://192.168.4.1/capture`. The tool follows up to two redirects
on the same host/scheme, including the firmware's port-81 image server. Override
with `--endpoint http://ADDRESS:81/capture` when appropriate. Credentials, queries
and fragments in URLs are rejected. HTTP status/content type, bounded body size,
JPEG start/end markers, actual decoding and expected 320x240 dimensions are
checked before saving. `--width`/`--height` are explicit expectations for a
deliberately different camera configuration, not resizing options.

Only the eight initial labels are allowed, checked against `waste_labels.def`:
paper, cardboard, plastic_bottle, food_scraps, battery, background, unknown and
multiple_items. IDs must be lowercase and path-safe. Background takes no
`--object-id`; a single item takes one; multiple_items takes repeated options for
at least two physical objects. Session and split are mandatory. The tool rejects
reuse of an object or session in another split within the same collection root;
it cannot verify whether the operator assigned truthful physical identities.

Images are retained byte-for-byte at
`captures/SESSION/LABEL.SHA256.jpg`. No crop, resize or augmentation is applied.
Exact duplicates are skipped across the entire collection. `--count` is a bounded
number of attempts (1-100), not a promise to manufacture distinct frames. Exit 2
means some attempts were duplicates; other errors stop without automatic retry.
The default interval is 3 seconds and network timeout is 5 seconds (max 30).
Use `--notes` for provenance/scene details, never credentials. Images start with
`reviewed=false` and require manual acceptance before dataset conversion.

`--output-dir` changes the collection root. Inside this repository it must remain
under ignored `captures/`; external folders are allowed. Use one root for all
splits so checks can see all object/session assignments. Separate roots cannot
detect leakage between each other.

CSV updates use a flushed/fsynced temporary file and atomic replacement while a
collection lock excludes other writers. Existing JPEGs are opened exclusively;
filename collisions never overwrite data. Keep Excel or other CSV editors closed
while capturing. Windows sharing/lock violations get at most three atomic-replace
attempts with short delays; persistent locks stop collection without replacing the
old CSV. On interruption, previously committed rows remain intact. A hard
crash may leave `.capture.lock`, a temporary CSV, or an unindexed JPEG. After
confirming no collector is running, inspect these files; preserve the committed
CSV and quarantine unindexed images outside active session folders until reviewed.
Remove only the stale lock after checking its PID. The next run detects partial
CSV records, checksum changes and unindexed images and stops rather than silently
relabeling or deleting them. Filesystem/power-loss guarantees still depend on the
underlying disk; retain backups of accepted data.

## Diagnose a failed host capture

Run `tools\diagnose-camera.cmd` once while the laptop itself is on ESP32-CAM-MB.
Close all ESP32 preview/stream tabs on both laptop and phone. Keep motors/VMOT
disconnected and leave the board running; do not reset or reflash it for this test.
Press Enter in the diagnostic window. No browser page needs to be opened.

The tool requests only `/api/status` and, if the current mock/simulated,
disarmed/unhomed JPEG-camera status matches, one `/capture` operation. Each
operation has a five-second deadline; the capture deadline includes its redirect
from port 80 to 81. There are no automatic retries or network-setting changes.
It records connect/headers/body stages, HTTP status, port, local connection
address and elapsed time, with an allowlist of status fields. It never requests
the control-page HTML or stores command tokens. A validated 320x240 JPEG, if
received, is diagnostic evidence only and is not added to the training manifest.

Results remain in ignored `build/camera-diagnostics/UTC_TIMESTAMP/report.json`
and optionally `snapshot.jpg`. Reconnect normal Wi-Fi after the tool finishes so
the saved evidence can be reviewed. Do not repeat a failed run unchanged.

`RemoteDisconnected` alone is inconclusive: the old downloader could report that
exception after its own timer shut down the socket. The downloader now reports
local deadline expiry separately, with the port and stage. A status success on
80 followed by no headers from 81 narrows the problem to the image-server path;
it does not by itself prove a sensor failure. An active MJPEG stream occupies
the synchronous image server, but the latest user-reported failure persisted
after previews were closed. Subsequent paired Python/curl checks both returned
HTTP 200 with `camera_ready=false`, matching a serial-observed I2C initialization
failure. A full USB power cycle restored readiness and one valid host snapshot.
The initial immediate HTTP disconnect's cause remains unproven; do not conflate
it with the later camera failure. See PROJECT_STATUS.md for the evidence chain.

The later pilot saved three background and two paper JPEGs before another
connect-stage failure. Windows logged its AX201 adapter stopping/reinitializing
and a subsequent temporary disconnect; automatic switching was already disabled.
Collection is on hold for host recovery. Preserve those originals and do not
repeat requests while the AP link is down. Errors now include numeric `errno`
and Windows `winerror` where supplied by the OS; these supplement the request
stage and port rather than assigning an unproven cause. No automatic retries or
network changes were added.

## Pilot, after HTTP/JPEG verification

### Offline framing preview

Run `tools\framing-preview.cmd` while preparing the fixed camera setup. Connect
the laptop to ESP32-CAM-MB and close browser streams. The window makes no request
until **Take snapshot** is clicked; each click performs the existing bounded
status check and one JPEG operation. It stays responsive during the request and
prevents overlapping requests. Each result is saved under ignored
`build/camera-diagnostics/UTC_TIMESTAMP-framing/`, outside the training manifest.
If a request fails, any remaining image is explicitly labeled as an earlier
snapshot. No automatic retry, stream, serial reset, network change or motion
command is performed.

The yellow square shows the current square-input center crop of the 320x240
camera frame: x=40..279, y=0..239. The gray side strips are excluded from model
input. Keep whole objects inside the yellow box with some margin, and keep the
camera fixed. This guide matches the current 96x96 mock input and square model
plan; update it if a future export uses a different input aspect ratio. The
overlay is display-only and is never written into original JPEGs.

Optional saved reference (clearly labeled and never treated as a fresh capture):

```bat
tools\framing-preview.cmd --reference build\camera-diagnostics\EXISTING_RUN\snapshot.jpg
```

Click **Finish** when framing is satisfactory, reconnect normal Wi-Fi and report
completion so the latest saved frame can be reviewed. Closing is deferred only
while a bounded request is running. The window holds the existing collection
lock throughout its lifetime; other collectors/audits must wait until it closes.
Native GUI tests use fake diagnostics, not a board or private credentials; they
skip with an explicit reason on systems with no GUI display.

Session01 is complete with all 12 photos. The user confirmed handheld/moving
camera use; integrity checks pass, but visual training acceptance does not.
See CAMERA_PILOT_REVIEW.md. Keep those originals and first secure the camera
over the surface before starting session02. In multiple-item scenes put the
paper beside the cup, with both outlines visible in the central crop. Check one
snapshot before another batch. A stable setup is required for this fixed-plate
model; a completed photo count alone does not establish dataset suitability.

### Guided collection with one Wi-Fi adapter

The user confirmed that `/capture` changes when paper is placed and removed,
and a host diagnostic has now saved and validated a JPEG. Windows can reach the
camera while joined to the ESP32 AP; it must return to normal Wi-Fi for internet
access. A short offline collection avoids requiring a second adapter. All
required Python packages are already local. The diagnostic image looked dim and
soft: improve even lighting and review actual object detail before accepting data.

1. Keep USB logic power only and VMOT disconnected. Fix the camera above the
   plate. Prepare one flat piece of paper and a paper cup. Close the
   phone preview/stream so the image server is available for snapshots.
2. On Windows, join `ESP32-CAM-MB` with `sorter1234`. Keep the connection despite
   the no-internet notice. If a VPN blocks local access, pause it for collection.
   This chat and Studio may be unavailable until normal Wi-Fi is restored.
3. Double-click `tools\capture-pilot.cmd`, or run it from this repository. Follow
   prompts for empty plate, flat paper, paper cup, and both objects together. Press
   Enter for each photo once the scene settles. There are three photos per scene;
   slightly vary placement or normal lighting without moving the camera. Keep
   objects in the central 240x240 square (horizontal pixels 40-279 of 320x240).
   The console fetches `/capture` and saves each photo automatically; no browser
   controls are needed. The paper cup is `unknown`, while the flat paper is `paper`.
4. Images go to ignored `captures/session01/`, with `captures/metadata.csv`.
   They are all `training`, `reviewed=false`; IDs are `paper01` and `unknown01`.
   The wizard does not upload, train, send motion commands, change networks or
   assign a public dataset license.
5. Reconnect normal Wi-Fi and report the result. Images stay on this computer
   for review; no chat attachment is needed. Do not upload to Studio before review.

`q` or Ctrl+C preserves committed images. Rerun using the same physical objects,
IDs and setup to fill missing scenes; completed scenes are skipped. Each run
makes at most 12 operator-confirmed snapshot attempts, with five-second request
timeouts and no automatic network retry. Exit 0 means 12 saved images, 2 means
incomplete after duplicate skips, 130 an operator stop, and 1 an error. Completion
does not mean visual acceptance. Existing integrity, lock and split checks apply.

Offline tests: `.venv\Scripts\python tests\test_pilot.py`. Synthetic test fixtures
never become training data. A complete pilot still lacks the classes and held-out
groups needed for the intended sorter.

### Individual capture commands

No pilot photos have been collected yet. `captures/` was absent at the start of
this stage, so `session01` is the proposed first session; recheck before use.
Use **training** for every pilot image. The pilot is a workflow check, not an
independent validation or test set. Keep VMOT and all external wiring disconnected.

Run only the command for the scene currently placed on the plate:

| Scene | Label | Object IDs | Session / split |
|---|---|---|---|
| Empty actual plate | background | none | session01 / training |
| One clean sheet or scrap of paper | paper | paper01 | session01 / training |
| One paper cup | unknown | unknown01 | session01 / training |
| That flat paper and paper cup together | multiple_items | paper01;unknown01 | session01 / training |

```bat
.venv\Scripts\python tools\data\capture.py --label background --session session01 --split training --count 3 --interval 3
.venv\Scripts\python tools\data\capture.py --label paper --object-id paper01 --session session01 --split training --count 3 --interval 3
.venv\Scripts\python tools\data\capture.py --label unknown --object-id unknown01 --session session01 --split training --count 3 --interval 3
.venv\Scripts\python tools\data\capture.py --label multiple_items --object-id paper01 --object-id unknown01 --session session01 --split training --count 3 --interval 3
```

These are four separate, operator-assisted groups, not a batch to run before
changing the scene. Aim for 2-3 useful images per group; vary placement or normal
lighting between frames and allow the scene to settle. Duplicate skips reduce
the saved count. Keep notes about the photographer, plate, camera mounting and
lighting. Do not use hazardous examples for this pilot.

Before further collection, inspect all 8-12 resulting images and metadata:
decoding/dimensions, label spelling, exact IDs/split, duplicates, sharpness,
exposure and orientation. Confirm the full frame is retained and the item is in
the model's center crop: for 320x240 input this is the central 240x240 square
(horizontal pixels 40-279). Confirm the framing represents the intended plate.
Do not upload to Edge Impulse until the pilot passes this review.

## Bounded expansion, gated on pilot acceptance

For each of the five known classes, start with 6-8 physically distinct examples
and 10-20 varied frames each. Prefer eight objects split 4 training / 2 validation
/ 2 test, with separate sessions assigned before capture. Six objects with a
4/1/1 split provide especially weak per-class generalization evidence. For each
reject class, initially target about 100 useful images across independent
training/validation/test sessions (for example 60/20/20). Unknown objects and
constituent objects in paired scenes must stay in their assigned splits.

This is approximately 700-1,100 useful images, not hundreds of nearly identical
frames of one item. Use different orientations, positions and ordinary lighting.
An intact battery class still needs appropriate handling and original data;
damaged batteries and other hazardous objects are excluded from this stage.
Counts are starting targets only; validation and held-out error counts determine
sufficiency. Full collection and model training remain pending pilot acceptance.

## Acceptance before physical inference

After training, freeze confidence/margin thresholds using validation predictions;
report held-out per-class metrics, hazardous misroutes, false actuation on empty
and unknown scenes, and rejection coverage. Keep model validation and physical
motors disabled until actual camera-domain tests and the separate power/mechanical
checks pass. The one-item loading assumption must still be enforced physically.
