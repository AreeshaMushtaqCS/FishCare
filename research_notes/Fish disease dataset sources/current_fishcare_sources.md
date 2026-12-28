# Current FishCare dataset sources

Research date: 27 December 2026. Primary pages were fetched live. Local FishCare inspection reports and `config/label_mapping.csv` were used only to compare FishCare’s downloaded copies with the public pages. URLs that could not be verified are listed as gaps.

The four used/usable fish datasets covered here are: (1) MatsyaDx-BD, (2) Freshwater Fish Disease Aquaculture in South Asia, (3) the Roboflow 9,011-image “fish disease” YOLOv8 export, and (4) the Roboflow “Fish disease 9911” export. The excluded multiclass Roboflow set and the unused shrimp set are covered where the key questions ask about them.

---

## What is the exact public URL, paper, authors, year, licence, and download method for each of the 4 used/usable fish datasets?

### Takeaway
MatsyaDx-BD is still on Mendeley Data under CC BY 4.0 (version 2, April 2026). The South Asia set is still on Kaggle under CC0, with an IEEE Access 2024 paper to cite. The two amasj Roboflow exports FishCare downloaded are no longer public at the workspace/project IDs in their `data.yaml` files; matching public Universe copies exist under other workspaces, all marked CC BY 4.0. No journal paper was found that introduces the 9,011-image or 9911 Roboflow sets.

### Cited Findings

#### 1. MatsyaDx-BD (used)

- Canonical current page: https://data.mendeley.com/datasets/sxkynv9t7n/2 — title “MatsyaDx-BD: An image dataset of freshwater fish diseases from aquaculture farms in Bangladesh”; Version 2; published 6 April 2026; DOI 10.17632/sxkynv9t7n.2. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- Version 1 remains available at https://data.mendeley.com/datasets/sxkynv9t7n/1 (published 25 March 2026; DOI 10.17632/sxkynv9t7n.1). The unversioned DOI https://doi.org/10.17632/sxkynv9t7n resolves to the dataset record. — [Mendeley Data v1](https://data.mendeley.com/datasets/sxkynv9t7n/1); [DOI 10.17632/sxkynv9t7n](https://doi.org/10.17632/sxkynv9t7n)
- Authors listed on the DOI record: Md Abdus Salam, Rahat Khan, F. M. Javed Mehedi Shamrat, Farhana Akter, and MD. Asraf Ali, all affiliated with Khwaja Yunus Ali University. Institution on the Mendeley page: Khwaja Yunus Ali University, Rajshahi Division, Chauháli. — [DOI 10.17632/sxkynv9t7n](https://doi.org/10.17632/sxkynv9t7n); [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- Version 1 Mendeley HTML showed contributors Md Abdus Salam and F M Javed Mehedi Shamrat. Version 2 HTML did not render the contributor list in the fetch. — [Mendeley Data v1](https://data.mendeley.com/datasets/sxkynv9t7n/1); [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0), stated on both version pages and on the version-comparison page. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2); [Mendeley comparison](https://data.mendeley.com/datasets/compare/sxkynv9t7n)
- Source-page counts and classes: 2,137 RGB images; Bacterial Gill Disease 275; Bacterial Red Disease 653; Epizootic Ulcerative Syndrome (EUS) 332; Healthy Fish 877. Species: Grass Carp (*Ctenopharyngodon idella*), Rohu (*Labeo rohita*), Silver Carp (*Hypophthalmichthys molitrix*). Capture device: Samsung Galaxy S25 Ultra, Rajshahi Division aquaculture farms. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- Version 2 description: specimen-wise folders for 86 specimens; images resized to 4000 × 3000; “no changes have been made to the original raw data content.” Version 1 description: class-wise folder structure. Download size on both pages: 4.97 GB zip (“Download All”). — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2); [Mendeley Data v1](https://data.mendeley.com/datasets/sxkynv9t7n/1)
- Download method: Mendeley Data “Download All” zip from the dataset page. No login requirement was stated on the fetched page. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- FishCare local counts match the source page: 275 + 653 + 332 + 877 = 2,137 images extracted from four class-named `.7z` archives. Local archive layout is class-wise then species-wise (`Bacterial Gill Diseases/Grass_carp_...`), which matches the Version 1 “class-wise folder structure” description more closely than the Version 2 specimen-wise layout. FishCare’s README cites the Version 2 URL. — FishCare `reports/stage2c_clean_dataset_20261204_233515.txt`; `reports/stage1b_deep_inspection_20261129_200306.json`; [Mendeley Data v1](https://data.mendeley.com/datasets/sxkynv9t7n/1); [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- No separate Data in Brief or other journal article introducing MatsyaDx-BD was found. Search hits were the Mendeley record, the DOI, and author profile pages. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2); [DOI 10.17632/sxkynv9t7n.2](https://doi.org/10.17632/sxkynv9t7n.2)
- Suggested citation form from the public record: Salam, Md Abdus; Khan, Rahat; Shamrat, F. M. Javed Mehedi; Akter, Farhana; Ali, MD. Asraf. MatsyaDx-BD: An image dataset of freshwater fish diseases from aquaculture farms in Bangladesh. Mendeley Data, V2, 2026. doi:10.17632/sxkynv9t7n.2. Author order follows the DOI author list; the Version 2 page itself did not display that list in the fetch. — [DOI 10.17632/sxkynv9t7n](https://doi.org/10.17632/sxkynv9t7n)
- Still usable: the Version 2 page was live on 27 December 2026 and still offers the 4.97 GB download under CC BY 4.0. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)

#### 2. Freshwater Fish Disease Aquaculture in South Asia (used)

- Canonical current page: https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia — title “Freshwater Fish Disease Aquaculture in south asia”; uploader shown as SUBIR BISWAS; “Updated 3 years ago”; Version 4 (25.99 MB). — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- Kaggle DOI recorded by search: https://doi.org/10.34740/kaggle/dsv/7944185, corresponding author Subir Biswas. — [Kaggle DOI](https://doi.org/10.34740/kaggle/dsv/7944185)
- Licence on the Kaggle page: CC0: Public Domain. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- Paper the Kaggle page asks users to cite: Biswas, Subir, et al. “Empirical Evaluation of Deep Learning Techniques for Fish Disease Detection in Aquaculture Systems: A Transfer Learning and Fusion-Based Approach.” IEEE Access (2024). IEEE Xplore: published 20 November 2024, Volume 12; DOI 10.1109/ACCESS.2024.3504283. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657); [DOI 10.1109/ACCESS.2024.3504283](https://doi.org/10.1109/access.2024.3504283)
- IEEE Xplore author list on the fetched page: Subir Biswas, Debendra Muduli, Md Ariful Islam, Anuradha Shantanu Kanade, Abu Taha Zamani, Shantanu Pandurang Kanade. A library catalog listing also names Nikhat Parveen; that extra name was not on the IEEE Xplore HTML extract. — [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657); [Kabale University catalog](https://library.kab.ac.ug/Record/doaj-art-7a54dfb003c34cc780e93fc69f3887c1)
- Paper description of this set (called Dataset-3): about 2,450 images; seven classes; 350 images per class; collected from a university agricultural department, an agricultural farm in Odisha, India, and agricultural website portals. Classes named in the paper: Aeromoniasis, Bacterial Gill Disease, Bacterial Red Disease, Saprolegniasis, Healthy Fish, Parasitic Diseases, White Tail Disease. — [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657)
- Kaggle description counts: 250 images per class for the same seven classes (1,750 if those figures are added). The live file explorer shows Version 4 with folders `Train`, `Test`, and file `Train.csv`. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- FishCare local copy: 2,450 images; Train 250 per class (1,750) plus Test 100 per class (700); class folder names match Kaggle. This matches the paper’s 350-per-class figure and the Kaggle Version 4 Train/Test layout, and it differs from the Kaggle prose that still says 250 per class. — FishCare `reports/stage1_inspection_20261129_195155.txt`; [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657)
- Collection caveat on both Kaggle and the paper: images came from mixed sources, including website portals, so the uploader may not hold copyright in every photograph even though Kaggle lists CC0. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657)
- Download method: Kaggle dataset Download on the canonical page. A later Kaggle fetch in this research returned HTTP 403, so the live Download button was not re-checked after the first successful page fetch. Kaggle dataset downloads commonly require a signed-in Kaggle account; that requirement was not confirmed on the fetched HTML. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- Still usable: the Kaggle page was live on the first fetch of 27 December 2026. Cite both the Kaggle record and the IEEE Access paper, as the dataset page requests. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)

#### 3. Roboflow “fish disease” YOLOv8 set, 9,011 images (used)

- FishCare local export metadata (`data.yaml`): workspace `amasj`; project `fish-disease-fqkyc-5cs9a`; version 1; license CC BY 4.0; 9 classes `['1', 'Aeromoniasis', 'branchitis', 'healthy', 'ichthyophthiriasis', 'keratitis', 'lymphocystis', 'object', 'saprolegniasis']`; 9,011 images, all in `train`. — FishCare `reports/stage1_inspection_20261129_195155.txt`
- Attempted Universe URLs for that exact export returned HTTP 404 on 27 December 2026: https://universe.roboflow.com/amasj/fish-disease-fqkyc-5cs9a and workspace page https://universe.roboflow.com/amasj. — live fetch, 27 December 2026
- Public Universe copies that share the `fish-disease-fqkyc` project stem, the same nine class names, about 9k images, and CC BY 4.0:
  - https://universe.roboflow.com/zllllll/fish-disease-fqkyc-pzqos — author ZLLLlll; Object Detection; License CC BY 4.0; Images 9k; Dataset versions 1; classes listed include 1, Aeromoniasis, branchitis, ichthyophthiriasis, keratitis, lymphocystis, saprolegniasis; inference snippet also names healthy and object. Citation year in the page BibTeX: 2026. — [ZLLLlll Universe](https://universe.roboflow.com/zllllll/fish-disease-fqkyc-pzqos)
  - https://universe.roboflow.com/custom-g8bzl/fish-disease-fqkyc-j4qes — author custom; License CC BY 4.0; Images 9k; Dataset versions 2; same class names. — [custom Universe](https://universe.roboflow.com/custom-g8bzl/fish-disease-fqkyc-j4qes)
  - https://universe.roboflow.com/billboard-xzrwa/fish-disease-fqkyc-yn2ju — author BillBoard; License CC BY 4.0; Images 9k; Dataset versions 2; page states “Dataset: fish-disease-fqkyc-yn2ju/2 (9011 images)”. — [BillBoard Universe](https://universe.roboflow.com/billboard-xzrwa/fish-disease-fqkyc-yn2ju)
- None of those public pages publishes a dataset description, photographer list, or paper. — [ZLLLlll Universe](https://universe.roboflow.com/zllllll/fish-disease-fqkyc-pzqos); [custom Universe](https://universe.roboflow.com/custom-g8bzl/fish-disease-fqkyc-j4qes); [BillBoard Universe](https://universe.roboflow.com/billboard-xzrwa/fish-disease-fqkyc-yn2ju)
- FishCare quality counts from the local export: 9,011 Roboflow-named images collapsing to 3,172 unique source-name groups; 269 images with empty labels; 1,657 multi-class images. After mapping, Branchitis had 1,290 kept images in 86 name-groups / 70 similarity groups; Keratitis 899 images in 60 / 59 groups; Lymphocystis 975 images in 65 / 57 groups. — FishCare `reports/stage1b_deep_inspection_20261129_200306.json`; `reports/stage2b_mapping_20261129_211810.txt`; `reports/stage2d_groups_20261205_205441.txt`
- Download method: Roboflow Universe dataset export (YOLOv8). The original amasj version-1 export is the copy FishCare already has; a new download would have to come from a still-public fork, and that fork should be checked against the local `data.yaml` before treating it as the same files. — FishCare `reports/stage1_inspection_20261129_195155.txt`; [BillBoard Universe](https://universe.roboflow.com/billboard-xzrwa/fish-disease-fqkyc-yn2ju)
- No introducing paper or named original photographer was verified.

#### 4. Roboflow “Fish disease 9911” YOLOv8 set, 634 images (downloaded, not used as labelled disease data)

- FishCare local export metadata: workspace `amasj`; project `fish-disease-9911-tgoeh`; version 1; license CC BY 4.0; `nc: 10`; names `['Bighead', 'Carp', 'EUS', 'Eye Disease', 'Fin Lesions', 'Grass Carp', 'Rotten Gills', 'Skin disease', 'Snakehead', 'Tilapia']`; 634 images in `test/images`; 0 YOLO label files. FishCare excluded it because no label files were present. — FishCare `reports/stage1_inspection_20261129_195155.txt`; `src/stage2a_build_inventory.py`
- Attempted Universe URL https://universe.roboflow.com/amasj/fish-disease-9911-tgoeh returned HTTP 404 on 27 December 2026. — live fetch, 27 December 2026
- Public Universe pages with the same title and the same ten class names, both CC BY 4.0, both showing 13k images and 0 dataset versions:
  - https://universe.roboflow.com/fishv41/fish-disease-9911 — author Fishv41; Object Detection; License CC BY 4.0; Images 13k; classes Bighead, Carp, EUS, Eye Disease, Fin Lesions, Grass Carp, Rotten Gills, Skin disease, Snakehead, Tilapia; no published description. — [Fishv41 Universe](https://universe.roboflow.com/fishv41/fish-disease-9911)
  - https://universe.roboflow.com/myworkplace-nwyck/fish-disease-9911-ml4fv — author myworkplace; same title, licence, 13k images, and ten classes. — [myworkplace Universe](https://universe.roboflow.com/myworkplace-nwyck/fish-disease-9911-ml4fv)
- The public 13k figure does not match FishCare’s 634-image version-1 test export. These pages are related by title and class list; they were not shown to be the same files as the amasj v1 download. — [Fishv41 Universe](https://universe.roboflow.com/fishv41/fish-disease-9911); FishCare `reports/stage1_inspection_20261129_195155.txt`
- No introducing paper was found. Mixed species labels and disease labels match FishCare’s decision not to use this export as labelled disease data.

#### Downloaded but not used (for completeness)

- Multiclass Roboflow folder `fishdisease.v1i.multiclass`: 1,067 images; classes cloudy-eye, hemorrhage-skin, pop-eye, skin-ulcer. FishCare excluded every class with note “photos overlap other datasets.” — FishCare `config/label_mapping.csv`; `reports/stage1_inspection_20261129_195155.txt`
- ShrimpDiseaseImageBD: Mendeley Data https://data.mendeley.com/datasets/jhrtdj9txm/3 ; Version 3 published 22 January 2025; DOI 10.17632/jhrtdj9txm.3; contributors shown as Mohammad Manzurul Islam and Ahmed Abdal Shafi Rasel Rasel; East West University; raw images 1,149 (Healthy 403, BG 198, WSSV 328, BG_WSSV 220); page says the dataset “is released to the public domain.” FishCare correctly did not use it because it is shrimp. — [Mendeley ShrimpDiseaseImageBD](https://data.mendeley.com/datasets/jhrtdj9txm/3); FishCare `src/stage2a_build_inventory.py`

### Inferences
- FishCare’s MatsyaDx download is most likely Version 1 (class/species `.7z` layout), even though the project README cites the Version 2 URL. Image counts are the same in both versions; folder structure is not.
- The South Asia Kaggle prose count of 250 per class describes only the Train split. The downloadable Version 4 Train+Test folders match FishCare’s 2,450 images and the IEEE paper’s 350 per class.
- The 9,011-image and 9911 amasj projects appear to have been unpublished, renamed, or made private. Public Universe pages with the same class lists can be cited as current public copies, with the caveat that they are not the exact amasj URLs in FishCare’s `data.yaml`.

### Gaps
- Version 2 MatsyaDx contributor names were not visible in the Mendeley HTML fetch; the five-author list comes from the DOI landing-page search extract, not from the Version 2 page body.
- No journal paper for MatsyaDx-BD was found.
- The IEEE Access HTML extract says only “Under a Creative Commons License” and does not name CC BY versus CC BY-NC-ND for that article.
- The exact current download URL for the amasj 9,011-image and 9911 exports could not be verified; those Universe URLs 404.
- Whether any still-public `fish-disease-fqkyc-*` fork is byte-identical to FishCare’s amasj v1 export was not tested.
- Local `README.roboflow.txt` files were not on this machine; workspace/project IDs come from FishCare’s Stage 1 report of `data.yaml`.

---

## Is 'Freshwater Fish Disease Aquaculture in South Asia' on Kaggle, Mendeley, IEEE DataPort, or elsewhere? Give the canonical page.

### Takeaway
The canonical page is Kaggle: https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia. It was not found on Mendeley Data or IEEE DataPort. Hugging Face and Ultralytics host copies or derivatives, not the original deposit.

### Cited Findings
- Live Kaggle page title, uploader, CC0 licence, seven classes, Train/Test layout, and Version 4 files match FishCare’s `archive (5)` folder. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); FishCare `reports/stage1_inspection_20261129_195155.txt`
- The IEEE Access 2024 paper describes the same named Dataset-3 and the same collection story, but the paper’s fetched HTML does not give a repository URL. The Kaggle page is the page that asks users to cite that paper. — [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657); [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- A 2025 Aquaculture Journal paper cites the Kaggle URL as the data source and reports 2,444 images from that repository. — [Tamut et al., Aquac. J. 2025](https://www.mdpi.com/2673-9496/5/1/6)
- Search for this dataset on Mendeley Data returned MatsyaDx-BD and unrelated aquaculture records, not a Mendeley deposit of the South Asia seven-class set. — [Mendeley MatsyaDx-BD](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- Search for this dataset on IEEE DataPort returned an unrelated Bangladesh IoT water-quality dataset, not this image set. — [IEEE DataPort IoT aquaculture](https://ieee-dataport.org/documents/dataset-extensive-and-intensive-aqua-fisheries-environment-using-iot-devices)
- Secondary copies exist: Hugging Face `dhevadharsan-d/fish_disease_datasets` (2,450 rows; duplicated from `TuVH/fish_disease_datasets`) and an Ultralytics listing. These are not the canonical source. — [Hugging Face copy](https://huggingface.co/datasets/dhevadharsan-d/fish_disease_datasets); [Ultralytics listing](https://platform.ultralytics.com/jjn114514/datasets/freshwater-fish-disease-aquaculture-in-south-asia)
- An older Kaggle query-string URL appears in a 2025 IJAR paper: `https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia?select=SB-FishDisease`. The current canonical page no longer needs that `select=` parameter; Version 4 explorer shows `Freshwater Fish Disease Aquaculture in south asia` with Train, Test, and Train.csv. — [IJAR BF-1946](https://arccjournals.com/journal/indian-journal-of-animal-research/BF-1946); [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)

### Inferences
- Cite the Kaggle page as the download source and the IEEE Access paper as the academic citation requested by the uploader.
- Do not cite Hugging Face, Ultralytics, or later “cleaned” Kaggle re-uploads as the original source.

### Gaps
- The IEEE Access paper’s reference list entries [46] and [47] (the earlier public seven-class and two-class sets) were not present in the fetched HTML, so those precursor URLs were not verified.
- Whether Kaggle Version 4 is exactly the file FishCare downloaded as `archive (5)` was inferred from matching folder names, Train.csv, and 2,450-image Train/Test counts, not from a fresh download.

---

## Are the two amasj Roboflow projects still public? Give Universe URLs.

### Takeaway
The two amasj Universe URLs reconstructed from FishCare’s `data.yaml` are not public as of 27 December 2026 (HTTP 404). Public Universe pages with the same project-name stems, class lists, and CC BY 4.0 labels still exist under other workspaces.

### Cited Findings
- FishCare 9,011-image export: workspace `amasj`, project `fish-disease-fqkyc-5cs9a`, version 1, CC BY 4.0. — FishCare `reports/stage1_inspection_20261129_195155.txt`
- https://universe.roboflow.com/amasj/fish-disease-fqkyc-5cs9a returned 404. https://universe.roboflow.com/amasj returned 404. — live fetch, 27 December 2026
- Still-public 9k / 9,011-image copies with the same nine classes:
  - https://universe.roboflow.com/zllllll/fish-disease-fqkyc-pzqos
  - https://universe.roboflow.com/custom-g8bzl/fish-disease-fqkyc-j4qes
  - https://universe.roboflow.com/billboard-xzrwa/fish-disease-fqkyc-yn2ju (page states 9011 images)
  — [ZLLLlll](https://universe.roboflow.com/zllllll/fish-disease-fqkyc-pzqos); [custom](https://universe.roboflow.com/custom-g8bzl/fish-disease-fqkyc-j4qes); [BillBoard](https://universe.roboflow.com/billboard-xzrwa/fish-disease-fqkyc-yn2ju)
- FishCare 9911 export: workspace `amasj`, project `fish-disease-9911-tgoeh`, version 1, CC BY 4.0, 634 images, no labels. — FishCare `reports/stage1_inspection_20261129_195155.txt`
- https://universe.roboflow.com/amasj/fish-disease-9911-tgoeh returned 404. — live fetch, 27 December 2026
- Still-public “Fish disease 9911” pages with the same ten classes and CC BY 4.0, but 13k images:
  - https://universe.roboflow.com/fishv41/fish-disease-9911
  - https://universe.roboflow.com/myworkplace-nwyck/fish-disease-9911-ml4fv
  — [Fishv41](https://universe.roboflow.com/fishv41/fish-disease-9911); [myworkplace](https://universe.roboflow.com/myworkplace-nwyck/fish-disease-9911-ml4fv)
- Search for workspace `amasj` plus these project slugs did not return a live amasj Universe page. — web search, 27 December 2026

### Inferences
- For a thesis citation, record the original export IDs from FishCare’s `data.yaml` (`amasj/fish-disease-fqkyc-5cs9a` v1 and `amasj/fish-disease-9911-tgoeh` v1) and state that those Universe URLs were not public on 27 December 2026. Also cite one live public copy with the same class list, and note that the live copy may be a fork.
- The shared slug stem `fish-disease-fqkyc` across several workspaces is consistent with Roboflow forks of one original project. That is an inference from URL structure plus matching class lists and image counts, not a Roboflow statement that they are forks.

### Gaps
- Roboflow did not provide a public “this project was unpublished” notice; 404 is the only live evidence.
- No live Universe page was found whose URL contains `5cs9a` or `tgoeh`.
- Image-level identity between FishCare’s amasj exports and the live forks was not checked.

---

## What is the Roboflow URL for the multiclass cloudy-eye / hemorrhage / pop-eye / skin-ulcer set?

### Takeaway
The public Universe page that matches FishCare’s four class names and about 1.1k images is https://universe.roboflow.com/custom-yolov8-dzqub/fishdisease-deyby (CC BY 4.0). FishCare’s local `README.roboflow.txt` was not available here, so the original download workspace was not confirmed from the export itself.

### Cited Findings
- FishCare local folder `fishdisease.v1i.multiclass`: 1,067 images; train 801 + validation 266; `_classes.csv` header `filename,cloudy-eye,hemorrhage-skin,pop-eye,skin-ulcer`. Stage 1 listed `README.roboflow.txt` but the report did not print workspace/project/licence for this folder. — FishCare `reports/stage1_inspection_20261129_195155.txt`
- Per-class local counts: train hemorrhage-skin 150, pop-eye 169, cloudy-eye 252, skin-ulcer 230; valid cloudy-eye 84, skin-ulcer 77, hemorrhage-skin 50, pop-eye 55. Totals: cloudy-eye 336, hemorrhage-skin 200, pop-eye 224, skin-ulcer 307. — FishCare `reports/stage1b_deep_inspection_20261129_200306.json`; `config/label_mapping.csv`
- Matching public page: https://universe.roboflow.com/custom-yolov8-dzqub/fishdisease-deyby — “fishdisease Classification Dataset by custom yolov8”; Classification; License CC BY 4.0; Images 1.1k; Dataset versions 3; Classes (4) cloudy-eye, hemorrhage-skin, pop-eye, skin-ulcer; no published description. Page BibTeX year 2025, month jun. — [custom yolov8 Universe](https://universe.roboflow.com/custom-yolov8-dzqub/fishdisease-deyby)
- A related public set with underscore class names is https://universe.roboflow.com/balti-vywwp/balti_disease — 962 images; classes cloudy_eye, deformity_body, fin_rot, hemorrhage_skin, pop_eye, ulcer_skin; CC BY 4.0. Class spelling and image count differ from FishCare’s multiclass export, so this is a related source, not the same download. — [balti_disease Universe](https://universe.roboflow.com/balti-vywwp/balti_disease)
- A December 2026 Mendeley tilapia dataset describes Balti (`balti-vywwp/balti_disease`) as containing pop_eye, cloudy_eye, ulcer_skin, and hemorrhage_skin images, and states that public aquaculture repositories often re-upload the same photographs. — [DOI 10.17632/rd6jjfsfjc](https://doi.org/10.17632/rd6jjfsfjc)

### Inferences
- Cite https://universe.roboflow.com/custom-yolov8-dzqub/fishdisease-deyby as the current public URL for a set with these four hyphenated class names, unless the original `README.roboflow.txt` names a different workspace.
- FishCare’s exclusion reason remains valid independently of the exact Universe slug: the local mapping file records photo overlap with other datasets.

### Gaps
- FishCare’s multiclass `README.roboflow.txt` / workspace / project / version / licence were not recovered from this machine.
- Byte-identity between FishCare’s 1,067-image export and Universe version of `fishdisease-deyby` was not tested. Universe shows 1.1k images and 3 versions; FishCare has 1,067 images in a v1 multiclass export.

---

## Do any of these datasets copy images from each other or from the same Kaggle/Mendeley originals?

### Takeaway
Yes, overlap is documented. FishCare excluded the multiclass set because photos overlap other datasets. The 9,011-image Roboflow set reuses South Asia class imagery for Aeromoniasis and Parasitic/ichthyophthiriasis, and FishCare’s similarity check found mixed-dataset groups. MatsyaDx-BD did not mix with the other used sets in that similarity check. Several public pages are forks or re-uploads of the same Roboflow projects.

### Cited Findings
- FishCare mapping file excludes all four multiclass labels with the note “photos overlap other datasets.” — FishCare `config/label_mapping.csv`
- Multiclass filenames in the Stage 1 sample include `Bacterial-Red-disease-4-_png.rf....jpg`, which matches the South Asia Kaggle class-file naming pattern `Bacterial Red disease (n)`. — FishCare `reports/stage1_inspection_20261129_195155.txt`; [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- FishCare mapping note for Roboflow `ichthyophthiriasis`: “file names say parasitic diseases.” That class was mapped to Parasitic Disease. — FishCare `config/label_mapping.csv`
- After cleaning, FishCare similarity grouping found groups mixing 2+ datasets: Aeromoniasis 1 group; Parasitic Disease 12 groups. Bacterial Gill, Bacterial Red, Healthy, Branchitis, EUS, Fungal, Keratitis, Lymphocystis, and Viral White Tail had 0 mixed-dataset groups at the 0.97 threshold. — FishCare `reports/stage2d_groups_20261205_205441.txt`
- The 9,011-image export is heavily augmented: 9,011 files, 3,172 unique Roboflow source-name groups. Largest similarity groups include 101 Healthy images and several 30-image Aeromoniasis / Branchitis / Lymphocystis groups, all inside the YOLOv8 set. — FishCare `reports/stage1b_deep_inspection_20261129_200306.json`; `reports/stage2d_groups_20261205_205441.txt`
- South Asia Train and Test folders contain byte-identical files with the same class filenames, for example `Bacterial Red disease (1).jpeg` in both Test and Train. One identical file appears under Bacterial Gill Disease and Parasitic diseases. — FishCare `reports/stage2b_mapping_20261129_211810.txt`
- Kaggle and the IEEE paper both say South Asia images were collected from mixed sources, including agricultural website portals. The paper also says a smaller public seven-class “Fresh Water Fish Disease” set already existed and that Dataset-3 was built because public sets had too few images. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657)
- MatsyaDx-BD describes original farm photography in Rajshahi. FishCare similarity grouping found 0 mixed-dataset groups for Bacterial Gill, Bacterial Red, and Healthy, the three classes MatsyaDx shares with South Asia. EUS appears only in MatsyaDx among the used sets. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2); FishCare `reports/stage2d_groups_20261205_205441.txt`; `reports/stage2b_mapping_20261129_211810.txt`
- Multiple live Roboflow pages share the `fish-disease-fqkyc` stem and the same nine classes / ~9k images, which is copy-or-fork behaviour on Universe. Multiple live pages share the title “Fish disease 9911” and the same ten classes. — Universe pages cited above
- Hugging Face `Saon110/bd-fish-disease-dataset` reuses the same seven South Asia class names and says its fish portion came from Hugging Face `panda992/fish_disease_datasets`, not from MatsyaDx-BD. — [Hugging Face BD Fish & Shrimp](https://huggingface.co/datasets/Saon110/bd-fish-disease-dataset)
- A 2026 Mendeley tilapia audit states that public aquaculture repositories contain cross-repository re-uploads and that Balti images overlap other tilapia sets. — [DOI 10.17632/rd6jjfsfjc](https://doi.org/10.17632/rd6jjfsfjc)

### Inferences
- The 9,011-image Roboflow set is not an independent photograph collection for Aeromoniasis and Parasitic Disease; FishCare’s own grouping already treats some of those photos as shared with the South Asia Kaggle set.
- MatsyaDx-BD can still be treated as a separate Bangladesh farm collection for citation purposes, with the usual caution that similarity search is not a guarantee of zero overlap.
- The multiclass set should stay excluded if the thesis combines datasets, because FishCare already recorded overlap and because sample filenames match South Asia naming.
- CC BY 4.0 on a Roboflow fork does not prove the uploader photographed the fish; several of these Universe projects have empty descriptions.

### Gaps
- No public paper was found that publishes a hash-level overlap audit among MatsyaDx-BD, the South Asia Kaggle set, and the Roboflow 9k set.
- The original pre-Roboflow source of the 9,011-image collection was not identified.
- Whether 9911 images overlap the other FishCare downloads was not tested; FishCare never inventoried 9911 because labels were missing.
- The IEEE paper’s precursor dataset [46] URL was not recovered, so any overlap between Dataset-3 and that earlier seven-class public set was not checked.

---

## What licence restrictions apply if the student republishes a model or thesis?

### Takeaway
MatsyaDx-BD and the Roboflow fish-disease exports used by FishCare are CC BY 4.0: reuse, including in a thesis or model, is allowed if the student credits the creators, links the licence, and says if the material was changed. The South Asia Kaggle page is CC0, but the collectors say some images came from websites, so CC0 on Kaggle is not proof that every photograph is copyright-free. Republishing the raw images is a different act from publishing a thesis or trained model; image redistribution needs the source licence, and CC BY 4.0 also forbids adding extra legal restrictions on the licensed material.

### Cited Findings
- CC BY 4.0 allows sharing and adapting for any purpose, including commercial use, if the user gives appropriate credit, provides a link to the licence, and indicates if changes were made. The user may not apply legal terms or technological measures that restrict others from doing what the licence permits. The licence may not cover publicity, privacy, or moral rights. — [CC BY 4.0 deed](https://creativecommons.org/licenses/by/4.0/)
- CC0 lets the dedicating party waive copyright so others can copy, modify, and distribute without asking permission. CC0 does not affect patent, trademark, publicity, or privacy rights. Creative Commons states that it has not verified the copyright status of any work to which CC0 has been applied. — [CC0 1.0 deed](https://creativecommons.org/publicdomain/zero/1.0/)
- MatsyaDx-BD Version 1 and Version 2 are CC BY 4.0 and expressly allow reuse and distribution with attribution. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2); [Mendeley comparison](https://data.mendeley.com/datasets/compare/sxkynv9t7n)
- South Asia Kaggle page licence: CC0: Public Domain. The same page and the IEEE paper say images were collected from mixed sources, including website portals. — [Kaggle dataset](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657)
- FishCare Roboflow exports state CC BY 4.0 in `data.yaml`. Live Universe copies of the 9k, 9911, and multiclass sets also state CC BY 4.0. — FishCare `reports/stage1_inspection_20261129_195155.txt`; Universe pages cited above
- IEEE Access articles are published under either CC BY or CC BY-NC-ND; the fetched IEEE Xplore page for the Biswas paper says only “Under a Creative Commons License.” — [IEEE Access post-acceptance guide](https://ieeeaccess.ieee.org/authors/post-acceptance-guide/); [IEEE Xplore](https://ieeexplore.ieee.org/document/10759657)
- Mendeley Data pages state that Elsevier reserves text-and-data-mining / AI-training rights for site content, and that Creative Commons terms apply to open-access dataset content. — [Mendeley Data v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- FishCare’s own README already says the datasets are not included in the repository and that exact source and licence still need to be added before publishing. — FishCare `README.md`
- ShrimpDiseaseImageBD says it is released to the public domain; FishCare did not use it. — [Mendeley ShrimpDiseaseImageBD](https://data.mendeley.com/datasets/jhrtdj9txm/3)

### Inferences
- A thesis can still use all four fish sources if each is cited. For CC BY 4.0 sets, the thesis should name the creators or Universe authors, give the dataset URL and DOI where one exists, link https://creativecommons.org/licenses/by/4.0/, and state that images were resized, filtered, remapped, or otherwise changed.
- Publishing the trained FishCare model is not the same as republishing the photographs. If the student later shares example training images, a public demo gallery of source photos, or a rebuilt dataset, MatsyaDx-BD and the Roboflow sets require CC BY 4.0 attribution, and the South Asia images should be treated cautiously because of third-party website collection.
- The student should not relicense CC BY 4.0 images as “all rights reserved” or as CC0.
- Because the original amasj Universe pages 404, the thesis should cite both the local export identifiers and a still-public Universe copy, and should not invent a working amasj URL.
- This is a licence summary from the public deeds and dataset pages, not legal advice.

### Gaps
- The exact Creative Commons variant on the Biswas IEEE Access article was not confirmed from the article page.
- Whether Kaggle’s CC0 dedication is valid for every South Asia photograph was not established; the collectors themselves describe website-portal images.
- University thesis rules on third-party images were not researched.
- Roboflow’s own terms of service, beyond the CC BY 4.0 label on each Universe page, were not reviewed.

---

## Suggested citations the student can paste after checking the live pages

1. MatsyaDx-BD: Md Abdus Salam, Rahat Khan, F. M. Javed Mehedi Shamrat, Farhana Akter, MD. Asraf Ali. MatsyaDx-BD: An image dataset of freshwater fish diseases from aquaculture farms in Bangladesh. Mendeley Data, V2, 2026. https://data.mendeley.com/datasets/sxkynv9t7n/2. DOI: 10.17632/sxkynv9t7n.2. Licence: CC BY 4.0. If the local files are Version 1, also cite V1: https://data.mendeley.com/datasets/sxkynv9t7n/1.
2. South Asia set: Subir Biswas. Freshwater Fish Disease Aquaculture in south asia. Kaggle, Version 4. https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia. Licence on Kaggle: CC0. Paper: Subir Biswas et al. Empirical Evaluation of Deep Learning Techniques for Fish Disease Detection in Aquaculture Systems: A Transfer Learning and Fusion-Based Approach. IEEE Access, vol. 12, 20 Nov. 2024. DOI: 10.1109/ACCESS.2024.3504283.
3. Roboflow 9,011-image set: cite the FishCare export IDs workspace `amasj`, project `fish-disease-fqkyc-5cs9a`, version 1, CC BY 4.0, and a live public copy such as https://universe.roboflow.com/billboard-xzrwa/fish-disease-fqkyc-yn2ju or https://universe.roboflow.com/zllllll/fish-disease-fqkyc-pzqos. State that the amasj Universe URL returned 404 on 27 December 2026.
4. Roboflow 9911 set (downloaded, unused as labels): cite workspace `amasj`, project `fish-disease-9911-tgoeh`, version 1, CC BY 4.0, and a live public copy such as https://universe.roboflow.com/fishv41/fish-disease-9911. State that the amasj URL returned 404 and that public pages currently show 13k images versus FishCare’s 634-image export.
5. Multiclass set (excluded): https://universe.roboflow.com/custom-yolov8-dzqub/fishdisease-deyby, CC BY 4.0, unless the original export README names another workspace.
