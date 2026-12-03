# First camera pilot review - 2026-12-02

**Capture workflow complete; suitable for a workflow-only training experiment,
not deployment acceptance.** All 12 original
JPEGs are saved locally in `captures/session01/`. The user confirmed that the
camera was held or moved between photos. The collection proves capture,
incremental saves and resume after interruptions, not model accuracy or sustained
Wi-Fi reliability.

The [integrity report](reports/camera_pilot_session01.json) records each file's
checksum, decoded-pixel checksum, dimensions, label, object IDs and split.
All 12 decode at 320x240 and match the capture manifest. There are no exact or
decoded duplicate groups and no dHash-distance <=4 pairs. This does not make the
views independent: they depict one paper item and one cup in one session.
All original review flags remain false; validation and test each have zero images.

All 12 originals were visually inspected, without changing their pixels or CSV:

| Declared scene | Count | Findings |
|---|---:|---|
| Background | 3 | Empty tabletop is visible; camera angle, framing and visible room/laptop vary. |
| Paper | 3 | White paper blends with the pale surface; edges are indistinct or outside the frame. The final paper view cannot be confidently identified from its outline. |
| Unknown (paper cup) | 3 | Cup is visible; viewpoints range from side to overhead and some cup edges are clipped. |
| Multiple items | 3 | Cup is on/overlapping the paper; paper is low contrast or partly hidden. Some cup edges are clipped, including the left side in the final view. |

Images are dim and soft overall. Several objects also intersect the eventual
central 240x240 crop (horizontal pixels 40-279), so a visible object in the full
frame may be incomplete in model input. No object boxes were invented.

These are original, user-directed ESP32-CAM captures. No public redistribution
license has been assigned; originals remain ignored. At the user's direction to
move beyond framing checks, all 12 were imported into private Studio project
1168582 with `purpose=pipeline_pilot_only` and `deployment_accepted=false`.
This permits testing the import/training/export workflow without accepting the
images as a deployment dataset. Handheld variation alone is not a reason to block
that experiment. The pilot also lacks organic
and hazardous examples, varied physical objects and independent held-out groups.
Do not report generalization accuracy from these views. A correlated internal
split is allowed only for the explicitly documented workflow experiment in
[MODEL_PILOT.md](MODEL_PILOT.md); deployment validation still requires independent
objects and sessions.

## Later deployment-data collection (not a prerequisite for the pilot)

Secure the camera on a stable support above the collection surface, pointing
down. Keep the surface, camera and lighting fixed; move only the objects. Use
brighter even lighting and enough surface contrast to see the paper's edges.
Place the flat paper and cup **beside each other**, both fully within the central
view, rather than placing the cup on the paper. Keep hands out of the frame.
Keep motors/VMOT disconnected and all motion controls untouched.

Capture and labeling workflow are already demonstrated; do not repeat setup
checks merely to perfect framing. The pending session02 collector was stopped
without saving any new images. A later changed mounting arrangement uses a new
session ID; preserve this pilot as workflow evidence. A deployment dataset still
needs separate physical examples and held-out sessions.

For direct visual feedback while offline, use `tools\framing-preview.cmd` instead
of returning to chat after every adjustment. Its yellow box shows the central
square used by the current input pipeline; each button click saves one original
diagnostic JPEG. Click Finish before any collector is started. See
DATA_COLLECTION.md for limits and the saved-reference label.

## Reproduce the integrity audit

```bat
.venv\Scripts\python tools\data\audit_captures.py captures --session session01 --output docs\reports\camera_pilot_session01.json
.venv\Scripts\python tests\test_audit_captures.py
```

Run after collection stops. The audit excludes concurrent capture through the
existing lock, verifies the manifest and JPEGs, and reports file/pixel duplicates
and dHash candidates. It never edits review flags, labels, splits or images and
refuses report output inside the original capture directory. It is an integrity
check, not a replacement for visual review or model evaluation.
