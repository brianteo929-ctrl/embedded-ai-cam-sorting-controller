# Private three-category research baseline

## Scope and licensing reassessment — 2026-12-04

This is private, personal, noncommercial educational research. The earlier
requirement for an image-by-image permission manifest was overly restrictive
where an applicable dataset license already permits this use. It is superseded
for this experiment. Personal use alone is not a copyright exception.

Selected material: the `gd_` source subset of [MWCD v1](https://data.mendeley.com/datasets/x863v66fv3/1),
DOI 10.17632/x863v66fv3.1. The upstream [Garbage Dataset (GD)](https://www.kaggle.com/datasets/sumn2u/garbage-classification-v2)
by **Suman Kunwar** declares **MIT** and explicitly describes ML/research uses.
MWCD curators **Israt Jahan, Sanjida Tasneem and Fahmida Rifha** declare **CC BY 4.0**.
Retain both source attributions and license references; MWCD's declaration is
not treated as a replacement for an upstream license. Exact files are pinned
by SHA-256 in [the selection lock](../config/private_research_selection.json).
`gd_10` filenames suggest a source revision, but do not prove its identity with
the current Kaggle v12; the actual acquired version is the pinned MWCD v1 snapshot.

The [GD author paper](https://arxiv.org/html/2602.10500v1) describes original,
community and web-collected photographs. Individual source grants are not
enumerated. This remains a provenance uncertainty, not an automatic prohibition
on all images or a demand for permission letters. No specific conflicting notice
was identified in the selected contact-sheet review. That is not a warranty of
ownership or a high-resolution copyright audit. Keep all images and raw trained
weights private; reassess before commercial use or redistribution. Preserve any
notices supplied with later downloads. No watermark was removed.

Reassessment of other existing candidates, without another broad search:

| Source | Licensing decision | Separate engineering decision |
|---|---|---|
| Mayank/WasteSnap, CC BY 2.5 | Exclude observed stock-watermarked/third-party graphic samples with concrete unresolved conflicts; do not condemn every remaining image solely for missing individual letters. | Not used: the existing sample has substantial label/domain mismatch. |
| Mendeley organic/recyclable v1, CC BY 4.0 | Web collection alone is not a blanket prohibition under the declared research-use basis. | Not needed: no hazardous coverage; selected GD supplies all baseline classes. |
| MWCD `gd_`, MIT upstream + CC BY 4.0 curator | Accepted for this limited private experiment with attribution and recorded residual uncertainty. | Curated and grouped as below. |
| MWCD `garbage_12` | Excluded: the upstream notice distinguishes database licensing from photographs retained by original authors. | Not needed for this experiment. |
| RealWaste, author's CC BY-NC-SA 4.0 | Noncommercial research is compatible in principle; retain attribution and honor share-alike if adapted material is shared. | Not downloaded: landfill domain and absent hazardous coverage do not improve this bounded baseline. |

## Curated data and labels

Reused the cached MWCD archive index and earlier GD samples. Bounded HTTP byte
ranges acquired a deterministic 630-image candidate pool, not the 1.22 GB ZIP.
Decoded images, sizes, CRC32 and SHA-256 were checked. The publisher's whole-ZIP
hash was not verified because the whole archive was not downloaded.

All 630 candidates were reviewed in 21 contact sheets. Before undersampling:
110 hazardous, 63 organic, 91 recyclable, 278 unknown, 88 excluded for quality or
scope. One exact duplicate was removed. Thirty experimental corner crops were
reviewed and discarded because artificial padding/poor coverage made them
unsuitable empty-scene examples. They were never uploaded. Three existing
operator-labelled empty ESP32-CAM photos were reused in training only.

| Output | Visual scope |
|---|---|
| `hazardous` | Reviewed small batteries/cells/packs. Does not establish recognition of electronics, chemicals, bulbs or all hazardous waste. |
| `organic` | A food item or coherent loose-food portion/scrap. Does not infer local compost acceptance. |
| `recyclable` | Reviewed plain paper/cardboard and food/beverage cans, bottles and jars. Does not infer contents, cleanliness, material chemistry or municipal acceptance. |
| `unknown` | Unsupported/ambiguous items and containers, textiles/shoes, multiple separate objects/product views, and the three original empty-camera views. Always a reject output, never a fourth bin. |

No automatic filename-to-bin mapping was accepted without sample review.
Food portions versus multiple discrete objects remain a difficult semantic
boundary. A classifier cannot guarantee object counting; unknown training
examples are not a reliable multi-object safety detector.

| Split | hazardous | organic | recyclable | unknown | Total |
|---|---:|---:|---:|---:|---:|
| Training | 36 | 36 | 36 | 38 | 146 |
| Validation | 12 | 12 | 12 | 13 | 49 |
| Test | 12 | 12 | 12 | 12 | 48 |

Each waste category has 60 images overall. Unknown has 60 balanced non-background
examples plus three camera backgrounds. Manual product/view groups and connected
64-bit dHash clusters (distance <=6) stay in a single split. Nine near-hash pairs
were grouped. Identical hashes and split-group crossings are rejected. This
reduces observable leakage; web-photo provenance cannot prove independence of
every physical object. Product photos, white backgrounds and gray padding are
common. There is no independent empty-camera holdout. Twelve test samples per
class give a coarse estimate, not deployment evidence.

## Reproduction and private storage

Images, review notes, contact sheets and upload folders remain under ignored
`datasets/private-gd-research/`. Only source metadata, hashes, grouping and split
assignments are committed. The lock preserves the original split after evaluation.
Use the existing virtual environment (Pillow **13.0.0**) and cached index:

```bat
.venv\Scripts\python tools\data\research_subset.py replay --root datasets\private-gd-replay --cached-index datasets\private-gd-research\archive-index.json
```

This reuses `datasets/private-gd-research/originals` by default, downloads only
missing locked GD files, and falls back to the three existing private camera
originals in `captures/session01`. Missing originals fail
explicitly; they are not silently replaced or moved into a test split. Each
prepared JPEG is checked against its recorded checksum. An existing prepared
directory is never overwritten. `fetch` / `prepare` support a new, explicitly
reviewed pool; do not resplit this experiment after seeing its test results.

Upload the three prepared folders using Studio's folder uploader and their
`info.labels` files. Category metadata preserves training/validation/testing.
The import was automated through the signed-in browser without API keys.

## Experiment

Private project [1168582, impulse 2](https://studio.edgeimpulse.com/studio/1168582/impulse/2/learning/keras-transfer-image/6),
**Private three-category baseline**, processing block 5, learning block 6.
The old 8 training and 4 validation samples are disabled, preserved in the
project, and excluded from this impulse's four-label training set.

One RGB MobileNetV1 0.25 transfer-learning baseline: 96x96, fit-shortest-axis
(center crop), no final dense hidden layer, dropout 0.1, 20 cycles, learning rate
0.001, standard augmentation enabled, CPU training, int8 profiling enabled.
The recipe includes Edge Impulse's automatic 10-epoch fine-tuning stage; this
is one configured experiment, not a hyperparameter search. RGB retains visible
food/container color; location/counting are not required by the one-item
mechanism, so classification avoids FOMO annotation/runtime complexity.

Training job **57098066** completed in 2m 30s. The independently downloaded
int8 model is **300,992 bytes**; float32 is **858,812 bytes**. Raw artifacts,
source metrics, job logs and preprocessed validation/test tensors are archived
under ignored `build/model-artifacts/ei1168582-impulse2/`. The
[artifact contract](../config/private_research_model.json) pins all hashes,
shape, quantization and label order. No C++ SDK was downloaded or compiled.

| Model | Validation top-1 (49) | Test top-1 (48) |
|---|---:|---:|
| Float32 | 67.35% | 45.83% |
| Int8 | 59.18% | 52.08% |

Independent LiteRT 2.4.1 reference kernels match both Studio validation confusion
matrices and the Studio float32 test confusion matrix. Studio's test view uses
an additional confidence/uncertain rule (35.42% displayed float result); the
numbers above are unthresholded top-1, not that UI score. Studio did not provide
an int8 test run; int8 test metrics above are the actual local LiteRT run on all
48 Studio-exported test tensors. No second model was trained or tuned on test.

Int8 held-out results, **12 samples per class**:

| Label | Precision | Recall | F1 |
|---|---:|---:|---:|
| hazardous | 62.50% | 41.67% (5/12) | 50.00% |
| organic | 81.82% | 75.00% (9/12) | 78.26% |
| recyclable | 38.89% | 58.33% (7/12) | 46.67% |
| unknown | 36.36% | 33.33% (4/12) | 34.78% |

The int8 test confusion rows (true labels), columns hazardous/organic/recyclable/
unknown, are `[5,0,5,2]`, `[0,9,1,2]`, `[1,1,7,3]`, `[2,1,5,4]`.
Five batteries were classified recyclable. Eight of twelve unknown examples
were assigned a waste class by top-1. These are quality failures, not licensing
prohibitions. Quantization hurt validation by 8.16 percentage points but improved
this small test by 6.25 points; that does not establish general superiority.

### Rejection experiment

Before viewing test results, thresholds were derived independently per waste
class: one int8 output step (1/256) above the highest incorrectly predicted
validation top-score. No surviving correct example would disable that class.
This produced hazardous **0.50390625**, organic **0.96875**, recyclable
**0.62109375**. Unknown and tied top scores are always rejected. These thresholds
are diagnostic only and are not installed in firmware.

Validation accepted 10/49, all correct. With the same frozen thresholds, test
accepted 23/48: **10 correct and 13 wrong**, including **6 unknown false accepts**
and **5 batteries routed to a wrong bin**. Only 4/12 batteries were correctly
accepted. The validation-only zero-error result did not generalize. Do not
lower, tune or reinterpret thresholds using this test to manufacture acceptance.
No actuation policy is approved.

### Resources and verification

Studio's **TensorFlow Lite** profile for ESP32 at **240 MHz** estimates **970 ms**,
**123.4K peak RAM** and **350.5K flash** as displayed. These estimates do not
include the entire sorter/camera application and are not measurements on the
user's 160 MHz board. RGB input contains 27,648 bytes at int8 versus the old
9,216-byte grayscale input; actual peak preprocessing/arena allocation requires
an eventual integrated build/device measurement. Model weights alone are only
144 bytes larger than the installed pilot; that is not a verified linked size.

The model fails evaluation, so no firmware replacement/build/flash was performed.
The existing partition and all motor lockouts remain intact. A model fitting
flash does not compensate for unsafe predictions.

Reproduce the host evaluation with the existing environment and private artifacts:

```bat
build\model-smoke-venv\Scripts\python tools\model\evaluate_research.py validation --report build/private-research-validation.json
build\model-smoke-venv\Scripts\python tools\model\evaluate_research.py test --report build/private-research-test.json
.venv\Scripts\python tests/test_research_subset.py
.venv\Scripts\python tests/test_research_evaluation.py
```

The full 243-image locked preparation was reproduced offline: all source hashes,
prepared JPEG hashes and three `info.labels` files matched. Focused tests cover
ZIP integrity, private output paths, deterministic grouping, locked split
leakage, training-only backgrounds and rejection threshold behavior. The
[machine-readable result](reports/private_research_20261204.json) records exact
metrics and resource boundaries; raw predictions remain in ignored build reports.
`npm.cmd test` passed the existing native, metadata, model-tool and USB-observer
regression. Six new focused
tests passed. The normal PowerShell `npm.ps1` launcher misparsed its arguments
(`Unknown command: "pm"`); the explicit installed `npm.cmd` ran the same package
test command successfully. No environment or firmware workaround was installed.

Next engineering step: expand and refine battery-versus-container and reject
examples from the same accepted source, preserving this now-observed test split;
use a new independently grouped final test for any tuned successor. Resolve the
food-portion/multiple-item label boundary. No further model is trained under this
one-baseline request, and no new manual photographs are required. Camera-domain
validation is still necessary before any physical sorting.

## Deployment boundary

Motor actuation remains prohibited. No partition, sdkconfig, installed model or
firmware change is part of data preparation. Raw TFLite models must use the
existing independent Apache-2.0 runtime; restricted generated SDK files remain
unused. The old pilot measured 1,311,392 bytes of the 1,536,000-byte partition,
98,636 bytes arena used and 924 ms live Invoke time. These are **old-model**
measurements, not estimates or measurements for this candidate.

Evaluation rejected this model as a firmware candidate. Any later model
replacement must preserve the
partition, replace rather than append weights, pass known-vector checks and
report actual linked size/arena/device timing. Do not enable motion based on
this small source-photo experiment.
