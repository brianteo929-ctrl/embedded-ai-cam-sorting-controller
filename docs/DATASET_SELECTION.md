# Dataset selection

## Current private-research decision - 2026-12-04

The [proportionate reassessment](PRIVATE_RESEARCH_MODEL.md) supersedes the blanket
permission-manifest stop conditions in the historical reviews below. A curated
GD-only subset (MIT upstream, CC BY 4.0 MWCD curator) now supplies 60 images per
waste category plus 63 rejection images. Concrete conflicting images/subsets stay
excluded; ordinary domain, label and grouping limitations are tracked separately.
The fixed selection is private and imported into project 1168582, impulse 2.

## New sources reviewed in requested order - 2026-12-04

Continued from `dbb19c7`. This review supersedes the previous next-action request
for a Roboflow license. None of the old rejected sources was downloaded again.
Public ZIP byte ranges allowed inspection of archive listings and **48 images
(11,081,818 extracted bytes)** without downloading the complete 284 MB / 1.22 GB
archives. No images were accepted or uploaded to Edge Impulse.

| Order / source | Actual evidence | Decision |
|---|---|---|
| 1. [Mayank14 WasteSnap](https://huggingface.co/datasets/Mayank14/Multi-Class-Waste-Image-Classification-Dataset), revision `15d819546ba7d849807eaea1c3b85ff7680b527f` | Declared CC BY 2.5. ZIP contains 770 images in nine folders; no provenance files. Reviewed four deterministic samples per class (36 total). Samples include Alamy/Shutterstock watermarks, third-party infographics, hazardous-warning graphics, barrels, landscapes and multi-item piles. Two organic samples visibly repeat a compost scene. | Not accepted. The card's license does not resolve the observed third-party image provenance. Folder labels also do not establish suitable single-item classification targets. |
| 2. [Mendeley waste classification v1](https://data.mendeley.com/datasets/n3gtgm9jxj/1) | Declared CC BY 4.0; published 13,966 organic + 11,111 recyclable images. It restructures the techsash dataset, whose [original author](https://github.com/techSash/Waste-classification) describes web scraping. No image-specific source grants identified. | Not accepted; no image download. Independently lacks hazardous and explicit rejection classes. |
| 3. [Mendeley MWCD v1](https://data.mendeley.com/datasets/x863v66fv3/1) | Declared CC BY 4.0. Inspected all 35,168 ZIP filenames and 12 battery samples. All 1,727 battery files originate from `garbage_12` (954) or `gd` (773) prefixes. No permission/object-group/split manifest is included. | Not accepted. Neither hazardous subset has sufficient upstream permission evidence under the requested provenance requirement. No subsets from this merged source were used. |

For MWCD, the [Garbage Classification author](https://www.kaggle.com/datasets/mostafaabla/garbage-classification)
distinguishes the database license from image copyright retained by original
authors and describes web scraping. [GD declares MIT](https://www.kaggle.com/datasets/sumn2u/garbage-classification-v2),
but its [author paper](https://arxiv.org/html/2602.10500v1) describes a mixture of
original/mobile, community and scraped images. Neither the merged archive nor
inspected public metadata identifies which battery files are original or otherwise
permission-cleared. An overall license declaration does not resolve that specific
gap. These findings are not a claim of infringement.

The 12 battery samples include individual cells, multi-battery arrangements,
phone/laptop packs and automotive batteries; several are unsuitable for a small
single-item plate without curation. ZIP size/CRC32 screening flags **2,463 candidate
duplicate groups involving 4,955 files** in MWCD, including pairs across source
prefixes. These are candidates, not SHA-confirmed duplicates, independent-object
counts or proven cross-split leakage. The archive contains no supplied split;
proper object groups would have to be established before splitting. No full image
quality or near-duplicate audit was justified after the permission blocker.

The [machine-readable review](reports/new_sources_20261204.json) records class and
source-prefix counts, sample filenames/SHA-256/dimensions, source links and exact
acceptance status. Sample decoding and ZIP CRC checks passed. Publisher archive
hashes are recorded separately from locally verified sample hashes: whole-archive
checksums were **not** verified because whole archives were not downloaded.
Images and inspection sheets remain ignored under
`build/new-source-screen-20261204/`; no dataset images are committed.

**Stop before import/training:** accepted counts for recyclable, organic, hazardous
and rejection coverage remain zero. The smallest next evidence is an upstream
GD/MWCD curator manifest identifying original or explicitly permission-cleared
battery images, their applicable license, source version and physical-object or
session groups. A generic repeat of the merged CC BY declaration is insufficient.
If that resolves hazardous coverage, curate and review eligible other-category
and rejection examples before making independent train/validation/test splits.
No manual photographs or individual uploads from the user are requested.

The eventual output contract remains exactly `recyclable`, `organic`, `hazardous`
plus rejection. No label mapping or confidence threshold was approved here.
No training, model replacement, firmware change or flash occurred. The existing
independent TFLite Micro path and actuation prohibition remain intact. Any future
candidate must replace the old weights, preserve the **1,536,000-byte** application
partition and pass size/arena checks; new accuracy, recall and device timing are
unavailable until a qualified model exists and is evaluated.

## Previous three-category bounded rescreen - 2026-12-04

The new request permits public-data training again, but requires verified image
rights and physical-object-independent splits. Existing rejected audits were
reused, not rerun. **No new training dataset is accepted.** Counts accepted for
recyclable, organic and hazardous are each **0**, as are the reject classes.
These are acceptance counts, not claims that source images do not exist.

| Requested source | Evidence and current decision |
|---|---|
| [TrashNet](https://github.com/garythung/trashnet), [author's dataset card](https://huggingface.co/datasets/garythung/trashnet) | Author-collected, declared MIT. 2,527 originals: paper 594, cardboard 403, glass 501, metal 410, plastic 482, trash 137. Promising recyclable subset, but no labelled organic or special waste. The hosted viewer lists 5.05k rows; do not count original/resized representations as independent samples without auditing. No image archive downloaded. |
| [TACO](https://github.com/pedropro/TACO) | Downloaded only official annotation JSON (2,988,946 bytes): 1,500 images / 4,784 annotations. Food waste: 8 annotations in 7 images; battery: 2 in 2; aerosol: 10 in 10. Only 1, 1 and 2 respective images have a single annotation, which does not prove one physical object. Sparse organic/special coverage cannot substantiate the requested model. |
| [Roboflow waste-classification-e2jvj v1](https://universe.roboflow.com/waste-segregation-cxcrv/waste-classification-e2jvj/dataset/1) | CC BY 4.0; 6,152 originals / 14,810 generated, 52 multi-label classes. E-waste and reject labels exist; no explicit food/organic class. Whole-image single-label conversion and physical-object split independence remain unverified. Public headline accuracy is not our measured performance. |
| [Roboflow eight-class v3](https://universe.roboflow.com/waste-classification-bweuv/waste-classification-4j3md/dataset/3) | Relevant food_waste, ewaste and recyclable labels. 15,046 originals / 25,556 generated; split 21,043 / 3,009 / 1,504, 416x416 stretch. Overview, version and authenticated export controls expose no verifiable license. ZIP export is available, but availability is not permission. No download or training. |
| Garbage Classification 3 v2 | Reuse existing audit: stock-image provenance unresolved, component-level labels and split leakage. Removing visible watermarks would not establish rights. Not accepted. |
| Waste-battery-only v12 | Reuse existing audit: chemistry-text boxes, repeated batteries across splits, no test set. A whole-image relabel/object-group review may recover a subset, but the raw export is not accepted. |
| Edge Impulse 676696 / 1181541 | Reuse [completed benchmark](PRETRAINED_CLASSIFIER.md), including the one RGB follow-up. Declared BSD-3-Clause project; upstream image grants and object-independent splits remain unverified. No battery/electronics/light-bulb/reject labels. The existing 56.41% RGB source-test result is not a three-category result. Do not resplit an already-inspected test set and call it untouched. |

TACO's annotation file has an empty license table; image license fields are
715 null, 319 `CC` without a variant, and 466 `ODBL (c) OpenLitterMap & Contributors`.
The repository's MIT code license alone does not resolve these image grants.
No image-rights conclusion is inferred solely from a null field. Sparse class
coverage is already an independent reason not to train this application on TACO.
The [machine-readable screen](reports/three_category_screen_20261204.json) pins
the metadata SHA-256 and exact counts; it is not a full image audit.

A limited author-source cross-check did not resolve all requirements:
[RealWaste](https://github.com/sam-single/realwaste) supplies 411 food-organic
images but landfill material labels, no special-waste class and no established
object grouping here; its author declares CC BY-NC-SA 4.0, while UCI lists CC BY
4.0. [UC Food Waste](https://github.com/CollaborativeRoboticsLab/UC-Food-Waste)
describes 542 multimodal images but supplies no license in its repository.
[TU Wien's domestic-waste dataset](https://researchdata.tuwien.at/records/27k90-dvw73)
contains 119 organic, 324 contaminated and 7 background scenes in a 5.1 GiB archive;
it does not establish a single-item three-category dataset. No extra archive was
downloaded and no additional source was approved.

**Stop before import/training**, following the user's explicit data-quality stop
condition. The most direct input is a dataset-owner image license/permission for
the eight-class Roboflow source, together with provenance/grouping sufficient for
curation; permission alone would not pass its quality audit. A different documented
source can also resolve this. No photographs from the user are requested.
No new experiment, deployment, threshold change or continuous-recognition mode
was performed. The working disarmed pilot remains installed. Future UI outputs
would be exactly three waste destinations plus a separate rejection state;
unfamiliar/empty/multiple scenes must never be forced into a waste destination.

## Previous five-candidate investigation - 2026-11-19

No dataset is approved for final training. Five candidates were screened and
the best two were downloaded through authenticated Roboflow access. Both received
full programmatic audits plus stratified visual sampling; neither passed. They
were not merged or uploaded to Edge Impulse. See DATASET_AUDIT.md and the compact
machine-readable reports under `docs/reports/`. The remaining three were screened
from public project metadata only; the two-candidate audit limit is reached.

| Rank / candidate | License, version and published data | Decision |
|---|---|---|
| 1. [Material Identification / GARBAGE CLASSIFICATION 3](https://universe.roboflow.com/material-identification/garbage-classification-3/dataset/2) | CC BY 4.0; v2, 10,464 bounding-box images; train 7,324 / validation 2,098 / test 1,042; 416×416 stretch. Biodegradable, cardboard, glass, metal, paper, plastic. | Downloaded and audited. Stock-watermarked examples leave upstream rights unresolved. Broad plastic/metal/glass cannot be renamed bottle/aluminum-can; sampled boxes include component-level labels. No verified background or special-waste class. Not accepted for training. |
| 2. [battery detection / Waste-battery-only](https://universe.roboflow.com/battery-detection-yuv0z/waste-battery-only/dataset/12) | CC BY 4.0; v12, 753 bounding-box images; 597 / 156 / **0**; 640×640 with white padding, no augmentation. Alkaline, Alkaline_jp, CR_Lithium, Lithium, Lithium_jp, LR_Alkaline, Manganese, Manganese_jp. | Downloaded and audited. Sampled boxes mark chemistry text, not full batteries. All four sampled zero-box images contain batteries; repeated physical objects cross splits. Whole-image reannotation and object/session resplit are required. Not accepted for training. |
| 3. [Waste segregation / waste classification](https://universe.roboflow.com/waste-segregation-cxcrv/waste-classification-e2jvj/dataset/1) | CC BY 4.0; v1, 6,152 source images → 14,810 generated; 12,988 / 1,210 / 612; 640×640 stretch, flips/rotation and partial grayscale. | 52 multi-label classes include background/empty/multiple, bottles/paper/cans and e-waste, but inconsistent spellings and no clear food coverage. Do not turn multi-label annotations into a single class automatically. |
| 4. [Waste Classification / waste-classification-4j3md](https://universe.roboflow.com/waste-classification-bweuv/waste-classification-4j3md) | v3 advertises 25,556 generated images from 15,046 originals. Eight labels: ewaste, food_waste, leaf_waste, metal_cans, paper_waste, plastic_bags, plastic_bottles, wood_waste. **License not verified on inspected page.** | Relevant visual categories, but excluded until redistribution/training permission is established. No download or use. |
| 5. [waste classification / WasteClassification01](https://universe.roboflow.com/waste-classification-s6ei0/wasteclassification01) | CC BY 4.0; v1, 2,218 originals, 5,325 generated; organic/inorganic classification. | Too broad; inorganic mixes recyclable and special waste. Not a defensible three-destination classifier. |

Actual counts, annotation issues and duplication findings for the first two are in
DATASET_AUDIT.md. Per-class counts, box quality, negative coverage, pose, lighting,
occlusion and leakage remain unverified for candidates 3-5. Published splits do
not establish independent physical objects. None provides verified light-bulb or
aerosol training coverage; a firmware mapping does not imply a trained class.

CC BY 4.0 candidates can be considered together with attribution and a record of
transformations. Keep source author, URL, version, license and archive hash per
source; inspect upstream provenance before distributing derived data. A project's
declared license is not a visual or annotation-quality guarantee. No incompatible
or unknown-license dataset has been combined.

The two downloaded COCO archives remain under ignored `datasets/`, with checksums
in `tools/data/sources.json`. Download used **Download dataset > COCO JSON >
Download zip to computer**; no token-bearing URL or API snippet was retained.
Do not import the raw exports. The next defensible input is original, authorized
plate imagery with reject cases and object/session identity (DATA_COLLECTION.md).
Watermarks alone do not prove infringement, but a project-level CC BY declaration
without an upstream grant does not resolve the observed provenance concern under
the requirement to avoid unclear licenses. No questionable images were trained on.
