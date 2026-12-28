# Public image datasets for freshwater and aquaculture fish diseases

Research date: 27 December 2026. Pages were opened live unless a gap says otherwise. FishCare already used MatsyaDx-BD, Freshwater Fish Disease Aquaculture in South Asia, and two Roboflow fish-disease exports from workspace `amasj`; those are named here only to flag duplicates. Image-hash identity between public copies was not tested unless a source page itself reported hashes.

---

## Which Kaggle, Mendeley Data, Zenodo, figshare, IEEE DataPort, Harvard Dataverse, and university repository datasets contain labelled fish disease photos?

### Takeaway
A student can download several labelled fish-disease photo sets beyond the four FishCare already used, mainly on Kaggle, Mendeley Data, Roboflow Universe, Hugging Face, Zenodo, and one figshare wound set. IEEE DataPort and Harvard Dataverse did not yield a downloadable labelled fish-disease photo dataset. Many Kaggle and Hugging Face “new” sets are re-uploads of the South Asia seven-class collection FishCare already used.

### Cited Findings

#### Already used by FishCare (duplicate flags only)

- MatsyaDx-BD Version 2 is on Mendeley Data at https://data.mendeley.com/datasets/sxkynv9t7n/2, published 6 April 2026, CC BY 4.0, 2,137 RGB images of Grass Carp, Rohu, and Silver Carp from Rajshahi Division farms, classes Bacterial Gill 275, Bacterial Red 653, EUS 332, Healthy 877. — [Mendeley MatsyaDx-BD v2](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- Freshwater Fish Disease Aquaculture in South Asia is on Kaggle at https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia, CC0, seven classes, Version 4, 25.99 MB. The Kaggle prose still lists 250 images per class. The IEEE Access 2024 paper describes about 2,450 images and 350 per class, collected from a university department, an Odisha farm, and website portals. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [IEEE Access paper extract](https://ieeexplore.ieee.org/document/10759657)
- FishCare’s Roboflow 9,011-image export used classes `1`, Aeromoniasis, branchitis, healthy, ichthyophthiriasis, keratitis, lymphocystis, object, saprolegniasis. Public Universe copies with the same class list and about 9k images remain under other workspaces, including https://universe.roboflow.com/custom-g8bzl/fish-disease-fqkyc-j4qes. The original `amasj` URLs returned 404 on 27 December 2026. — FishCare `reports/stage1_inspection_20261129_195155.txt`; [custom Universe copy](https://universe.roboflow.com/custom-g8bzl/fish-disease-fqkyc-j4qes); companion notes `current_fishcare_sources.md`
- FishCare’s multiclass export had 1,067 images and classes cloudy-eye, hemorrhage-skin, pop-eye, skin-ulcer. A related public page is https://universe.roboflow.com/balti-vywwp/balti_disease, 962 images, CC BY 4.0, object detection, classes cloudy_eye, deformity_body, fin_rot, hemorrhage_skin, pop_eye, ulcer_skin. Class spelling and count differ from FishCare’s export. — FishCare `reports/stage1_inspection_20261129_195155.txt`; [balti_disease](https://universe.roboflow.com/balti-vywwp/balti_disease)

#### New freshwater / aquaculture candidates a student can download

- Kaggle `utpoldas/freshwater-fish-disease-dataset`: https://www.kaggle.com/datasets/utpoldas/freshwater-fish-disease-dataset. Title “Freshwater Fish Disease Dataset”; subtitle “Kaptai Lake and Tangaor Hoar Fish disease dataset”; licence Unknown; Version 1, 4.4 MB, 93 files; explorer preview said the selected directory was empty; no description. — [Kaggle utpoldas](https://www.kaggle.com/datasets/utpoldas/freshwater-fish-disease-dataset)
- A 2024 paper cites a different Kaggle URL, https://www.kaggle.com/datasets/utpolkantidas/fresh-water-fish-disease-dataset, and describes 133 images from Tangor Haor and Kaptai Lake: Argulus 23, Broken Antennae and Rostrum 7, EUS 23, Healthy Fish 31, Red Spot 31, Tail and Fin Rot 9, Bacterial Gill Rot 6. Fetch of `https://www.kaggle.com/datasets/utpolkantidas/freshwater-fish-disease-dataset` returned HTTP 404. — paper extract citing the utpolkantidas URL; live 404 on the hyphenated URL attempted on 27 December 2026
- Kaggle `irfanulhuda/fish-disease-detection-dataset`: https://www.kaggle.com/datasets/irfanulhuda/fish-disease-detection-dataset. MIT licence; “8 classes”; no description; Version 4, 106.37 MB, 3,504 files; `test_split` 303 files; `train_split` 8 directories; `test.csv`. Folder names inside `train_split` were not expanded on the live explorer. — [Kaggle irfanulhuda](https://www.kaggle.com/datasets/irfanulhuda/fish-disease-detection-dataset)
- A July 2026 paper cites that same irfanulhuda URL and reports 2,400 images, 300 per class: Bacterial Red disease, Aeromoniasis, Bacterial gill disease, EUS Disease, Fungal diseases Saprolegniasis, Parasitic diseases, White tail disease, Healthy Fish. — [Sinkron 2026 paper](https://doi.org/10.33395/sinkron.v10i3.16246)
- Kaggle `jihad080/fish-disease-dataset`: https://www.kaggle.com/datasets/jihad080/fish-disease-dataset. Licence Unknown; no description; “eight fish disease categories”; Version 1, 34.04 MB, 2,400 files; explorer showed `Fish Disease Dataset` with `train` and `test`. Class folder names were not opened. — [Kaggle jihad080](https://www.kaggle.com/datasets/jihad080/fish-disease-dataset)
- An October 2026 paper cites the jihad080 URL and reports the same eight classes and 300 images per class as the irfanulhuda paper. — [Journal of Information Systems and Informatics 2026](https://doi.org/10.63158/journalisi.v8i5.1798)
- Kaggle `djragadio/tilapia-dataset`: https://www.kaggle.com/datasets/djragadio/tilapia-dataset. CC0; no description; Version 1, 97.53 MB. A live explorer pass on 27 December 2026 listed Columnaris Disease 357, Motile Aeromonad Septicemia 318, Normal Tilapia 408, Parasitic Diseases 414, Streptococcosis 559, Tilapia Lake Virus 418. A later fetch of the same page showed the directory preview as empty and did not reprint those counts. — [Kaggle djragadio](https://www.kaggle.com/datasets/djragadio/tilapia-dataset)
- Kaggle `engineeringubu/enhancing-disease-detection-in-nile-tilapia`: https://www.kaggle.com/datasets/engineeringubu/enhancing-disease-detection-in-nile-tilapia. CC0; updated 2 years ago; Version 5, 474.67 MB, 3,054 files. Description: “Nile Tilapia Disease-1 (NTD-1)” and “Nile Tilapia Disease-2 (NTD-2)”, collaboration with a local aquaculture farm near Sirinthorn Dam, images of normal and diseased Nile tilapia. The explorer listed an `archive` folder and the selected directory preview said “This directory is empty.” Class names were not visible. — [Kaggle NTD](https://www.kaggle.com/datasets/engineeringubu/enhancing-disease-detection-in-nile-tilapia)
- Kaggle `shuvoalok/nile-telapia-dataset`: https://www.kaggle.com/datasets/shuvoalok/nile-telapia-dataset. Apache 2.0; Version 2, 379.52 MB; folders Col, MAS, NN, Prd, STr, TiLV; Col preview “475 files”; filenames include both `.jpg` and `.png` copies such as `3rt 1 (1).jpg` and `3rt 1 (1).png`. The about text repeats the NTD-1/NTD-2 Sirinthorn Dam wording and says “Original Dataset is HERE”. — [Kaggle shuvoalok](https://www.kaggle.com/datasets/shuvoalok/nile-telapia-dataset)
- Mendeley “Nile Tilapia (Oreochromis niloticus) Disease Classification Dataset”: https://data.mendeley.com/datasets/rd6jjfsfjc/1, DOI 10.17632/rd6jjfsfjc.1, published 4 December 2026, CC BY 4.0, download 93.2 MB. It releases 748 distinct photographs in classes Eye, Fin, Skin, and Healthy, compiled from Kaggle NTD and Roboflow Balti plus extra Healthy photos, after deduplication. — [Mendeley tilapia symptoms](https://data.mendeley.com/datasets/rd6jjfsfjc/1)
- Roboflow `ai-in-aquatic-disease-management/tilapia-disease-23jvw-v70kv`: https://universe.roboflow.com/ai-in-aquatic-disease-management/tilapia-disease-23jvw-v70kv. CC BY 4.0; object detection; 900 images; classes Columnaris Disease, Motile Aeromonad Septicemia, Normal Nile Tilapia, Parasitic Diseases, Streptococcosis, and a sixth class implied by the six-class count; no description. — [Roboflow tilapia 900](https://universe.roboflow.com/ai-in-aquatic-disease-management/tilapia-disease-23jvw-v70kv)
- Roboflow `cutaneous-tilapia-disease`: https://universe.roboflow.com/ai-in-aquatic-disease-management/cutaneous-tilapia-disease. CC BY 4.0; classification; page shows 2.5k images; model page states dataset version `cutaneous-tilapia-disease/1 (6109 images)`; classes Columnaris Disease, Fin Rot, Fungal Infection, Hemorrhagic Septicemia, Ichthyophthirius, Motile Aeromonad Septicemia, Normal Tilapia, Parasitic Infestation, Streptococcosis, Unlabeled; no description. — [Roboflow cutaneous tilapia](https://universe.roboflow.com/ai-in-aquatic-disease-management/cutaneous-tilapia-disease)
- Roboflow `mrkkenth/oreochrom-diseases-hdpq7`: https://universe.roboflow.com/mrkkenth/oreochrom-diseases-hdpq7. CC BY 4.0; classification; 14k images; classes Columnaris Disease, Motile Aeromonad Septicemia, Normal Nile Tilapia, Parasitic Diseases, Streptococcosis, Tilapia Lake Virus; no description; 0 dataset versions shown. — [Roboflow Oreochrom](https://universe.roboflow.com/mrkkenth/oreochrom-diseases-hdpq7)
- Roboflow `karls-workspace-mgmzh/catfish_2`: https://universe.roboflow.com/karls-workspace-mgmzh/catfish_2. CC BY 4.0; instance segmentation; page shows 1.2k images; model page states `catfish_2/8 (7357 images)`; classes named in the inference snippet: Bacterial Gill Disease, Columnaris Disease, Healthy_Catfish, Motile Aeromonas Septicemia, Saprolegniasis, plus a sixth class not printed in the truncated snippet; no description. — [Roboflow catfish_2](https://universe.roboflow.com/karls-workspace-mgmzh/catfish_2)
- Roboflow `jogies-workspace/catfishcare`: https://universe.roboflow.com/jogies-workspace/catfishcare. CC BY 4.0; classification; 685 images; classes healthy, bacterial, fungal, parasitic; no description. — [Roboflow catfishcare](https://universe.roboflow.com/jogies-workspace/catfishcare)
- Roboflow `SUPTECH/fish_diseases_1`: https://universe.roboflow.com/SUPTECH/fish_diseases_1. CC BY 4.0; object detection; 249 images; classes Fish, ARGULUS, EUS, ICHTHYOPHTHIRIUS; no description. — [Roboflow SUPTECH](https://universe.roboflow.com/SUPTECH/fish_diseases_1)
- Roboflow `myworkplace-nwyck/multiple-fish-disease-hmk1o`: https://universe.roboflow.com/myworkplace-nwyck/multiple-fish-disease-hmk1o. CC BY 4.0; object detection; page shows 7.9k images; model page states `multiple-fish-disease-hmk1o/3 (12115 images)`; classes healthy, Dropsy, Eye disease, Fin lesions, ichthyophthiriasis, lymphocystis, Rotten gills, saprolegniasis, Ulcerative disease; species not stated; no description. — [Roboflow multiple fish disease](https://universe.roboflow.com/myworkplace-nwyck/multiple-fish-disease-hmk1o)
- Roboflow `fish-fxgra/fish-disease-object-detect-xwxen`: https://universe.roboflow.com/fish-fxgra/fish-disease-object-detect-xwxen. CC BY 4.0; object detection; 8.5k images; classes EUS, Eye Disease, Fin Lesions, Rotten Gills; no description. — [Roboflow fish-fxgra](https://universe.roboflow.com/fish-fxgra/fish-disease-object-detect-xwxen)
- Roboflow `saia-tbbth/fish-skin-diseases-detection-2`: https://universe.roboflow.com/saia-tbbth/fish-skin-diseases-detection-2. CC BY 4.0; object detection; 1.5k images; classes Columnaris Disease, EUS Disease, Gill Disease, Healthy Fish, streptococcus Disease; no description. — [Roboflow Saia](https://universe.roboflow.com/saia-tbbth/fish-skin-diseases-detection-2)
- Hugging Face `jero98772/CuraPeces_Background`: https://huggingface.co/datasets/jero98772/CuraPeces_Background. 413 rows; 14 classes: attacked_tumour_and_deformity, bad_eye, burn_bagre, fungi, gill_disease, giroctilo, healthy_fishes, hidropecia, holes_in_the head, ich, lernaea_worm, not_pez, parasite_in_the_mouth, rot_fin. Dataset card says images were collected by manual internet search in 2017 and that the purpose is domestic-fish disease identification. Hugging Face licence badge: cc-by-4.0. The card licence paragraph is a placeholder, and the card also says the set is for non-commercial research and education. — [CuraPeces_Background](https://huggingface.co/datasets/jero98772/CuraPeces_Background); [HF datasets-server info](https://datasets-server.huggingface.co/info?dataset=jero98772/CuraPeces_Background)
- Hugging Face `jero98772/CuraPeces_Removed_background`: 321 rows; same internet-collection description; class names differ slightly, including hydropecia_and_swimming_veggie and girodactilo. — [CuraPeces_Removed_background](https://huggingface.co/datasets/jero98772/CuraPeces_Removed_background); [HF info](https://datasets-server.huggingface.co/info?dataset=jero98772/CuraPeces_Removed_background)
- GitHub `fabiogarcia1991/Peixes_infectados_Ictio`: https://github.com/fabiogarcia1991/Peixes_infectados_Ictio. Created 21 November 2023; description says images of fish infected with Ichthyophthirius for transfer learning; licence field null. Contents API listed 113 files with extensions avif, jpeg, jpg, png, and webp, collapsing to 94 filename stems. — [GitHub repo API](https://api.github.com/repos/fabiogarcia1991/Peixes_infectados_Ictio); [contents API](https://api.github.com/repos/fabiogarcia1991/Peixes_infectados_Ictio/contents)

#### Quality / spoilage sets, not disease-class labels

- Mendeley Pona fish: https://data.mendeley.com/datasets/s49pfyhjmr, 20 August 2024, Rohu good/bad, over 500 images, Xiaomi 11i, black background; licence not shown on the fetched page; download 574 MB. — [Mendeley Pona](https://data.mendeley.com/datasets/s49pfyhjmr)
- Mendeley RULI FISH: https://data.mendeley.com/datasets/vndvyddp9g, 27 January 2025, Labeo rohita good/bad, over 500 images, Samsung F62; licence not shown; download 1.47 GB. — [Mendeley RULI](https://data.mendeley.com/datasets/vndvyddp9g)
- Mendeley MOYA FISH: https://data.mendeley.com/datasets/jfcz7gh7yc/1, 27 August 2024, Mola good/bad, over 500 images; licence not shown; download 350 MB. — [Mendeley MOYA](https://data.mendeley.com/datasets/jfcz7gh7yc/1)
- Mendeley Puti freshness set: https://data.mendeley.com/datasets/vhjrd2hhhk, Version 2 published 5 January 2026, good/fresh versus bad/spoiled Puntius sophore from Malda markets; licence not shown; download 1.99 GB. — [Mendeley Puti](https://data.mendeley.com/datasets/vhjrd2hhhk)

#### Salmonid, trout, and marine contrast sets

- SalmonScan Mendeley Version 3: https://data.mendeley.com/datasets/x3fz2nfm4w/3, published 2 April 2024, salmon, classes Fresh and Infected. Raw: 24 fresh and 91 infected, with a note that some raw files were deleted. Augmented: 456 fresh and 752 infected. Licence was not displayed on the fetched Mendeley page. Download 268 MB. — [Mendeley SalmonScan v3](https://data.mendeley.com/datasets/x3fz2nfm4w/3)
- SalmonScan Zenodo records list CC BY 4.0: https://zenodo.org/records/10645229 and https://zenodo.org/records/10645222. The Data in Brief paper is CC BY-NC 4.0 and says images came from online sources and salmon firms. — [Zenodo 10645229](https://zenodo.org/records/10645229); [PMC SalmonScan paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11033148/)
- Zenodo RMS rainbow trout Version 2: https://zenodo.org/records/23767410, published 29 October 2026. 1,502 photographs, 780 photographic annotation files, six classes Early RMS, Fins, Healing, Late RMS, Other, Snout/lower jaw; 1,991 underwater frames with nine-class YOLO boxes; control tank of non-exposed fish; PIT IDs. The saved Version 2 page lists Version 1 as Creative Commons Zero v1.0 Universal. A search snippet for Version 1 had previously shown CC BY 4.0. — [Zenodo RMS v2 page text](https://zenodo.org/records/23767410); [Zenodo RMS v1](https://zenodo.org/records/17090764)
- FlatIMG paper: 164 diseased flatfish from 10 fisheries in Jeollanam-do; 1,861 disease images; lesion boxes; pathogens including VHSV and Streptococcus parauberis; GAN-generated images 4,773. The arXiv v1 page said datasets would be available later. — [arXiv 2407.11348](https://arxiv.org/html/2407.11348v2)
- Search snippets still describe a CVL download page at https://sites.google.com/view/cvl-jnu/publication/FishDisease/fishdisease_dataset with images.zip, annos.zip, and pathogens.zip. Live browser and fetch of that URL on 27 December 2026 returned a Google Sites 404. — live 404; search snippet of the same URL
- Kaggle mirror `aadharshramachandran/flatfishimagedataset`: https://www.kaggle.com/datasets/aadharshramachandran/flatfishimagedataset. No description; licence Unknown; Version 1, 760.42 MB, 3,592 files; folders annos, images, pathogens. — [Kaggle FlatfishImageDataset](https://www.kaggle.com/datasets/aadharshramachandran/flatfishimagedataset)
- Roboflow `chonnam-national-university-zzahu/fish_disease`: https://universe.roboflow.com/chonnam-national-university-zzahu/fish_disease. CC BY 4.0; object detection; 54 images; classes shown as 1, 12, 13, 4, 6; no description. — [Roboflow CNU fish_disease](https://universe.roboflow.com/chonnam-national-university-zzahu/fish_disease)
- Korea AI-Hub olive flounder disease set 71345: https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=realm&dataSetSn=71345. Built 2022; RGB 60,956 images with JSON labels; bounding boxes on RGB and polygons on images; 21 disease codes including viral haemorrhagic septicaemia, lymphocystis, white spot, streptococcosis, and vibriosis. The page states that only Korean nationals may apply. Size shown as 853.66 GB. — [AI-Hub 71345](https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=realm&dataSetSn=71345)
- figshare 28262540, Paralichthys olivaceus internal and external disease images: public metadata, files under embargo, “used upon request”, licence null, size about 3.96 GB. — [figshare API 28262540](https://api.figshare.com/v2/articles/28262540)
- Kaggle `moonburntcat/fish-disease-image-datasets`: https://www.kaggle.com/datasets/moonburntcat/fish-disease-image-datasets. CC BY-SA 4.0; Version 1, 1.12 GB; folders 1–5; description lists 11 species including marine, freshwater, and ornamental fish, and disease groups EUS, bacterial, fungal, parasitic, and viral. Image count and per-class counts were not shown. — [Kaggle moonburntcat fish disease](https://www.kaggle.com/datasets/moonburntcat/fish-disease-image-datasets)
- Kaggle `moonburntcat/belangeri-croaker-dataset`: https://www.kaggle.com/datasets/moonburntcat/belangeri-croaker-dataset. CC BY-SA 4.0; Version 6, 822.11 MB, 1,304 files; folders 1–5 plus labels; “healthy and disease”. The companion GitHub README says images were collected from an underwater camera on a semi-submersible cage near Guishan Island, China, starting 19 March 2024. — [Kaggle belangeri](https://www.kaggle.com/datasets/moonburntcat/belangeri-croaker-dataset); [DMYOLO README](https://github.com/moonburntcat/DMYOLO)

#### Hosts with no labelled fish-disease photo download found

- IEEE DataPort search returned a keypoint fish-image set and a fresh/rotten mackerel embedding set, not a labelled disease photo set. — [IEEE DataPort KPCRN fish](https://ieee-dataport.org/documents/key-point-coordinate-regression-network-kpcrn-based-fish-dataset); [IEEE DataPort Decapterus](https://ieee-dataport.org/documents/decapterus-macarellus-rott-and-fresh-model)
- Harvard Dataverse search returned fish epidemiology and health-economics survey tables for Kenya and Nigeria, not disease photographs. — [Kenya survey DOI](https://doi.org/10.7910/dvn/arvecr); [Nigeria survey](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi%3A10.7910%2FDVN%2FRGG7OW)
- Papers with Code search for fish disease redirected to trending papers; a fish-detection dataset listing showed DeepFish and Fishnet Open Images, not disease sets. — [Papers with Code fish-detection](https://paperswithcode.com/datasets?task=fish-detection)
- Google Dataset Search for “fish disease image” and “freshwater fish disease” mainly returned the South Asia Kaggle set, MatsyaDx-BD, SalmonScan, CuraPeces, Pona, and Roboflow copies. — [Google Dataset Search fish disease image](https://datasetsearch.research.google.com/search?query=fish%20disease%20image)

#### Papers or records without a student-downloadable image release

- FDR-Net 2026 describes an NTD-1 collection of 10,910 Nile tilapia images from three farms near Sirinthorn Dam, with lesion boxes. The data-availability statement says the datasets are available from the corresponding author upon reasonable request. That count and access statement do not match the public Kaggle NTD page’s 3,054 files and CC0 download button. — [FDR-Net paper](https://www.mdpi.com/2073-8994/18/4/598); [Kaggle NTD](https://www.kaggle.com/datasets/engineeringubu/enhancing-disease-detection-in-nile-tilapia)
- Koi herpesvirus: no bulk machine-learning photo dataset was found. Wikimedia Commons category “Koi herpes virus (KHV)” listed one file, Khvinfectedkoi.png. Other hits were histology slides, CDC figures, and paper supplements. — [Commons KHV category](https://commons.wikimedia.org/wiki/Category:Koi_herpes_virus_(KHV)); [CDC figure](https://wwwnc.cdc.gov/eid/article/16/12/10-0593-f1)
- figshare CuchiaWoundDB 31641904 is downloadable, 752 MB zip, but it is wound-healing photography of Monopterus cuchia, not infectious-disease class labels; licence null. — [figshare API 31641904](https://api.figshare.com/v2/articles/31641904)
- Kaggle `engineeringubu/identifying-disease-in-nile-tilapia` is described in search results as short video clips of infected versus healthy Nile tilapia, not still-image disease folders. The live Kaggle page returned 403 to the fetch tool on the later pass. — search snippet of the Kaggle video page
- Kaggle `florisvanrijn/nile-tilapia-healthy-and-sick-images` was previously identified as healthy-tank photos versus a 3D-printed sick-fish mimic. The later fetch returned 403, so that page was not re-opened in the final pass.

### Inferences
- The highest-value new freshwater downloads for FishCare are the Kaptai/Tanguar haor set if the 93-file Kaggle copy can be opened, the NTD tilapia farm set after the archive is inspected, the December 2026 Mendeley tilapia symptom compilation, catfish Roboflow sets, and CuraPeces only as a hobby/domestic contrast set.
- irfanulhuda and jihad080 look like the same eight-class collection because papers report identical class names and 2,400 / 300-per-class counts, but the live Kaggle explorers were not opened far enough to confirm folder names or image hashes.
- Roboflow tilapia pages with the same six disease names and very different image counts are likely re-uploads or augmented copies of one another. The December 2026 Mendeley audit is the only source that measured that overlap with hashes.
- AI-Hub, figshare flounder, and the FDR-Net 10,910-image NTD-1 description are not student-downloadable as of this research date.

### Gaps
- Live Kaggle explorers for utpoldas, NTD, jihad080, and irfanulhuda did not show class-folder names in the final pass.
- The utpolkantidas 133-image URL cited by papers was not opened; a close URL variant returned 404.
- Mendeley licence lines for Pona, RULI, MOYA, Puti, and SalmonScan were not visible in the fetched HTML.
- Zenodo HTML was blocked by a bot check in the browser; RMS and SalmonScan Zenodo facts come from previously saved page text and search extracts.
- IEEE DataPort and Harvard Dataverse were searched, not exhaustively crawled.
- Byte-level overlap among Roboflow tilapia, catfish, and South Asia copies was not measured.

---

## Which datasets cover the named diseases, include healthy fish from the same farms, and match FishCare’s freshwater species rather than salmon, trout, or marine sets?

### Takeaway
Public freshwater sets cover aeromonas, saprolegnia, gill disease, EUS, white tail, columnaris, streptococcosis, TiLV, ich, dropsy, fin rot, and popeye in scattered collections. No downloadable labelled photo dataset for koi herpesvirus was found. Healthy fish photographed with the diseased fish are documented for MatsyaDx-BD, the South Asia set, NTD/tilapia sets that include a Normal class, catfish_2, Saia, CuraPeces, and the RMS trout control tank. Most salmon, trout, and flounder sets are the wrong species group for FishCare’s freshwater carp, tilapia, and catfish focus.

### Cited Findings

#### Disease coverage

- Aeromonas / aeromoniasis / MAS / bacterial red: South Asia classes include Aeromoniasis and Bacterial Red disease. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia). MatsyaDx-BD includes Bacterial Red Disease. — [Mendeley MatsyaDx-BD](https://data.mendeley.com/datasets/sxkynv9t7n/2). Tilapia sets include Motile Aeromonad Septicemia. — [Kaggle djragadio](https://www.kaggle.com/datasets/djragadio/tilapia-dataset); [Roboflow tilapia 900](https://universe.roboflow.com/ai-in-aquatic-disease-management/tilapia-disease-23jvw-v70kv). catfish_2 lists Motile Aeromonas Septicemia. — [Roboflow catfish_2](https://universe.roboflow.com/karls-workspace-mgmzh/catfish_2)
- Saprolegnia / fungal: South Asia includes Saprolegniasis. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia). FishCare’s Roboflow 9k set includes saprolegniasis. — FishCare Stage 1 report. catfish_2 lists Saprolegniasis. — [Roboflow catfish_2](https://universe.roboflow.com/karls-workspace-mgmzh/catfish_2). CuraPeces includes fungi. — [HF CuraPeces info](https://datasets-server.huggingface.co/info?dataset=jero98772/CuraPeces_Background). Cutaneous tilapia includes Fungal Infection. — [Roboflow cutaneous tilapia](https://universe.roboflow.com/ai-in-aquatic-disease-management/cutaneous-tilapia-disease)
- Gill disease: South Asia Bacterial gill disease; MatsyaDx-BD Bacterial Gill Disease; catfish_2 Bacterial Gill Disease; Saia Gill Disease; CuraPeces gill_disease; multiple-fish-disease Rotten gills; fish-fxgra Rotten Gills. — sources cited above
- EUS: MatsyaDx-BD has 332 EUS images. — [Mendeley MatsyaDx-BD](https://data.mendeley.com/datasets/sxkynv9t7n/2). Papers describing the Kaptai set list EUS. — paper extract citing utpolkantidas. SUPTECH lists EUS. — [Roboflow SUPTECH](https://universe.roboflow.com/SUPTECH/fish_diseases_1). Saia lists EUS Disease. — [Roboflow Saia](https://universe.roboflow.com/saia-tbbth/fish-skin-diseases-detection-2). fish-fxgra lists EUS. — [Roboflow fish-fxgra](https://universe.roboflow.com/fish-fxgra/fish-disease-object-detect-xwxen). The irfanulhuda paper lists EUS Disease. — [Sinkron 2026](https://doi.org/10.33395/sinkron.v10i3.16246)
- Ich / white spot: FishCare’s Roboflow 9k set includes ichthyophthiriasis. — FishCare Stage 1 report. Cutaneous tilapia lists Ichthyophthirius. — [Roboflow cutaneous tilapia](https://universe.roboflow.com/ai-in-aquatic-disease-management/cutaneous-tilapia-disease). SUPTECH lists ICHTHYOPHTHIRIUS. — [Roboflow SUPTECH](https://universe.roboflow.com/SUPTECH/fish_diseases_1). CuraPeces lists ich. — [HF CuraPeces info](https://datasets-server.huggingface.co/info?dataset=jero98772/CuraPeces_Background). The GitHub Ichthyophthirius repo contains infected-fish images. — [GitHub Ichthyophthirius](https://github.com/fabiogarcia1991/Peixes_infectados_Ictio). AI-Hub lists white-spot disease (백점병) on olive flounder. — [AI-Hub 71345](https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=realm&dataSetSn=71345)
- Columnaris: djragadio, shuvoalok Col folder, Roboflow tilapia sets, cutaneous tilapia, catfish_2, and Saia all use a Columnaris class or Col folder. — sources cited above
- Streptococcosis: djragadio Streptococcosis 559 files; Roboflow tilapia and Oreochrom sets; cutaneous tilapia; Saia streptococcus Disease; AI-Hub streptococcosis codes on flounder. — sources cited above
- TiLV: djragadio Tilapia Lake Virus 418 files; shuvoalok TiLV folder; Roboflow Oreochrom Tilapia Lake Virus. — [Kaggle djragadio](https://www.kaggle.com/datasets/djragadio/tilapia-dataset); [Kaggle shuvoalok](https://www.kaggle.com/datasets/shuvoalok/nile-telapia-dataset); [Roboflow Oreochrom](https://universe.roboflow.com/mrkkenth/oreochrom-diseases-hdpq7)
- Dropsy: CuraPeces hidropecia; Roboflow multiple-fish-disease Dropsy. — [HF CuraPeces info](https://datasets-server.huggingface.co/info?dataset=jero98772/CuraPeces_Background); [Roboflow multiple fish disease](https://universe.roboflow.com/myworkplace-nwyck/multiple-fish-disease-hmk1o)
- Fin rot: Kaptai papers list Tail and Fin Rot; Balti lists fin_rot; cutaneous tilapia lists Fin Rot; CuraPeces lists rot_fin; multiple-fish-disease lists Fin lesions. — sources cited above
- Popeye / eye disease: Balti pop_eye and cloudy_eye; FishCare multiclass pop-eye and cloudy-eye; CuraPeces bad_eye; multiple-fish-disease Eye disease; fish-fxgra Eye Disease. — sources cited above
- Lymphocystis: FishCare’s Roboflow 9k set; multiple-fish-disease lymphocystis; AI-Hub lymphocystis on flounder. — FishCare Stage 1 report; [Roboflow multiple fish disease](https://universe.roboflow.com/myworkplace-nwyck/multiple-fish-disease-hmk1o); [AI-Hub 71345](https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=realm&dataSetSn=71345)
- Viral haemorrhagic septicaemia: AI-Hub lists 바이러스성출혈성패혈증 on olive flounder. — [AI-Hub 71345](https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=realm&dataSetSn=71345). FlatIMG paper lists VHSV among recorded pathogens. — [arXiv FlatIMG](https://arxiv.org/html/2407.11348v2). No freshwater VHS photo dataset was found.
- Koi herpesvirus: Commons category listed one file; no labelled bulk dataset. — [Commons KHV](https://commons.wikimedia.org/wiki/Category:Koi_herpes_virus_(KHV))
- White tail disease: South Asia Viral diseases White tail disease; ornamental Roboflow White Tail Diseases. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [Roboflow ornamental fish diseases](https://universe.roboflow.com/ornamental-fish/fish-diseases)

#### Healthy fish from the same collection

- MatsyaDx-BD includes Healthy Fish 877 from the same Rajshahi farm photography. — [Mendeley MatsyaDx-BD](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- South Asia includes Healthy Fish; the paper says images came from mixed sources, so healthy and diseased photos are not documented as one farm camera. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia); [IEEE Access extract](https://ieeexplore.ieee.org/document/10759657)
- NTD Kaggle description says the sets include normal conditions and specific diseases from a farm near Sirinthorn Dam. — [Kaggle NTD](https://www.kaggle.com/datasets/engineeringubu/enhancing-disease-detection-in-nile-tilapia)
- djragadio includes Normal Tilapia 408 files. — live Kaggle explorer, 27 December 2026
- Roboflow tilapia and Oreochrom sets include Normal Nile Tilapia or Normal Tilapia. — [Roboflow tilapia 900](https://universe.roboflow.com/ai-in-aquatic-disease-management/tilapia-disease-23jvw-v70kv); [Roboflow Oreochrom](https://universe.roboflow.com/mrkkenth/oreochrom-diseases-hdpq7)
- catfish_2 includes Healthy_Catfish. — [Roboflow catfish_2](https://universe.roboflow.com/karls-workspace-mgmzh/catfish_2)
- catfishcare includes healthy. — [Roboflow catfishcare](https://universe.roboflow.com/jogies-workspace/catfishcare)
- Saia includes Healthy Fish. — [Roboflow Saia](https://universe.roboflow.com/saia-tbbth/fish-skin-diseases-detection-2)
- CuraPeces includes healthy_fishes, but the card says the images were scraped from the internet, so healthy and diseased photos are not a same-farm pair. — [CuraPeces_Background](https://huggingface.co/datasets/jero98772/CuraPeces_Background)
- The Mendeley tilapia compilation added 138 above-water Healthy photographs after screening. — [Mendeley tilapia symptoms](https://data.mendeley.com/datasets/rd6jjfsfjc/1)
- RMS Version 2 documents a non-exposed control group in TANK_20 photographed in the same chamber as exposed trout. — [Zenodo RMS v2](https://zenodo.org/records/23767410)
- SalmonScan includes Fresh salmon as the healthy class. — [Mendeley SalmonScan](https://data.mendeley.com/datasets/x3fz2nfm4w/3)
- Kaptai papers list Healthy Fish 31 images from Tangor Haor and Kaptai Lake. — paper extract citing utpolkantidas. The live utpoldas page did not show that class list.

#### Freshwater aquaculture versus salmonid, marine, and ornamental

- Freshwater South Asian carp species: MatsyaDx-BD is Grass Carp, Rohu, and Silver Carp. — [Mendeley MatsyaDx-BD](https://data.mendeley.com/datasets/sxkynv9t7n/2). South Asia is described as south Asian freshwater fish, without a species list on the Kaggle prose. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- Freshwater tilapia: NTD, djragadio, shuvoalok, Roboflow tilapia sets, and the Mendeley tilapia compilation. — sources cited above
- Freshwater catfish: catfish_2 and catfishcare. Species binomials are not stated on those Universe pages. — [Roboflow catfish_2](https://universe.roboflow.com/karls-workspace-mgmzh/catfish_2); [Roboflow catfishcare](https://universe.roboflow.com/jogies-workspace/catfishcare)
- Kaptai / haor set is Bangladesh freshwater capture, species not named on the live Kaggle subtitle. — [Kaggle utpoldas](https://www.kaggle.com/datasets/utpoldas/freshwater-fish-disease-dataset)
- Salmon: SalmonScan. — [Mendeley SalmonScan](https://data.mendeley.com/datasets/x3fz2nfm4w/3)
- Rainbow trout: RMS. RMS is a freshwater trout disease, but the species is outside FishCare’s carp/tilapia/catfish set. — [Zenodo RMS v2](https://zenodo.org/records/23767410)
- Marine: FlatIMG olive flounder / flatfish; AI-Hub olive flounder; figshare Paralichthys; belangeri croaker cage images. — sources cited above
- Ornamental / domestic: CuraPeces purpose is domestic fishes and internet photos. — [CuraPeces_Background](https://huggingface.co/datasets/jero98772/CuraPeces_Background). Roboflow ornamental-fish/fish-diseases has 914 images and classes Bacterial, Fungal, Healthy, Parasitic, White Tail; no description. — [Roboflow ornamental](https://universe.roboflow.com/ornamental-fish/fish-diseases)
- moonburntcat’s 11-species list mixes marine, freshwater, and ornamental fish. — [Kaggle moonburntcat fish disease](https://www.kaggle.com/datasets/moonburntcat/fish-disease-image-datasets)
- Pona, RULI, MOYA, and Puti are freshwater South Asian market fish, but labels are good/bad quality or spoilage, not named diseases. — Mendeley pages cited above

### Inferences
- For FishCare’s missing or weak classes, the most relevant new public labels are TiLV, columnaris, and streptococcosis on tilapia sets; ich and dropsy on CuraPeces and some Roboflow sets; EUS on Kaptai, SUPTECH, Saia, and fish-fxgra; and fin rot / popeye on Balti and CuraPeces.
- A fair healthy class should come from the same farm and camera as the diseased class. NTD, djragadio, catfish_2, and RMS document that pairing more clearly than internet scrapes or mixed-source South Asia photos.
- Marine white-spot on flounder and shrimp white-spot syndrome must not be merged into freshwater ich.
- KHV remains a collection gap: public images are single figures, not a training set.

### Gaps
- Live NTD and utpoldas pages did not show class counts, so healthy-image counts for those downloads are unconfirmed.
- Roboflow pages do not say whether Normal/Healthy photos were taken on the same farm as diseased photos.
- Species names are missing on most Roboflow disease sets.
- No public labelled photo set for KHV was found.
- Freshwater VHS photos were not found; VHS labels found here are marine flounder or pathogen lists.

---

## Which datasets provide bounding boxes or segmentation, and are there multi-farm or multi-country sets that could help FishCare’s cross-dataset failure?

### Takeaway
Most student-downloadable freshwater sets are image-level folder labels. Bounding boxes appear on Balti, several Roboflow tilapia/catfish/EUS sets, RMS, FlatIMG, and AI-Hub; instance segmentation appears on catfish_2 and AI-Hub polygons. Multi-farm or multi-source collections exist, but many public copies are re-uploads or augmentations of the same photos, which is the same failure mode FishCare already hit.

### Cited Findings

#### Annotation type

- Image-level class folders: MatsyaDx-BD; South Asia; djragadio; shuvoalok; irfanulhuda; jihad080; CuraPeces; SalmonScan; catfishcare; cutaneous tilapia; Oreochrom. — dataset pages cited above
- Object-detection boxes: Balti 962 images; Roboflow tilapia 900; SUPTECH; multiple-fish-disease; fish-fxgra; Saia; ornamental fish diseases; CNU fish_disease 54 images. — Universe pages cited above
- Instance segmentation: catfish_2. — [Roboflow catfish_2](https://universe.roboflow.com/karls-workspace-mgmzh/catfish_2)
- RMS Version 2: YOLO boxes on 780 photographic annotation files and 1,991 underwater frames; the record states boxes are not segmentation masks. — [Zenodo RMS v2](https://zenodo.org/records/23767410)
- FlatIMG paper and Kaggle mirror: lesion annotations plus pathogen labels. — [arXiv FlatIMG](https://arxiv.org/html/2407.11348v2); [Kaggle FlatfishImageDataset](https://www.kaggle.com/datasets/aadharshramachandran/flatfishimagedataset)
- AI-Hub: RGB bounding boxes and polygon labels in JSON. — [AI-Hub 71345](https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=realm&dataSetSn=71345)
- FDR-Net paper: Pascal VOC lesion boxes on the 10,910-image NTD-1 description; that full release was not found as a public download. — [FDR-Net paper](https://www.mdpi.com/2073-8994/18/4/598)
- Belangeri Kaggle set includes a labels folder. — [Kaggle belangeri](https://www.kaggle.com/datasets/moonburntcat/belangeri-croaker-dataset)
- Mendeley tilapia compilation is anatomical symptom classification, not a box release, although upstream Balti used boxes. — [Mendeley tilapia symptoms](https://data.mendeley.com/datasets/rd6jjfsfjc/1)

#### Independently photographed versus augmented or copied

- MatsyaDx-BD Version 2 says images were captured on farms with a Samsung Galaxy S25 Ultra and that raw content was not changed. — [Mendeley MatsyaDx-BD](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- South Asia images came from a university department, an Odisha farm, and website portals. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- rukesh17/cleaned-fish-disease-dataset uses the same seven South Asia class names, MIT licence, 23.8k files, and a Train_Augmented folder. — [Kaggle rukesh17](https://www.kaggle.com/datasets/rukesh17/cleaned-fish-disease-dataset)
- Hugging Face panda992/fish_disease_datasets has 2,450 rows and the same seven South Asia labels. — [HF panda992](https://huggingface.co/datasets/panda992/fish_disease_datasets)
- Hugging Face Saon110/bd-fish-disease-dataset says its seven fish classes came from panda992/fish_disease_datasets and adds shrimp classes; licence CC BY-NC-SA 4.0. — [HF Saon110](https://huggingface.co/datasets/Saon110/bd-fish-disease-dataset)
- Roboflow project-house FishDiseaseDetection shows 1.7k images and the South Asia seven class names. — search extract of [Roboflow project-house](https://universe.roboflow.com/project-house-vmrjj/fishdiseasedetection)
- SalmonScan raw count is 24 fresh + 91 infected; the public 1,208-image set is augmented by flips, rotation, crop, noise, shear, and contrast. — [Mendeley SalmonScan](https://data.mendeley.com/datasets/x3fz2nfm4w/3)
- shuvoalok Col folder contains paired jpg and png files with the same stem, which is consistent with converted or copied files. — [Kaggle shuvoalok](https://www.kaggle.com/datasets/shuvoalok/nile-telapia-dataset)
- The Mendeley tilapia page states that public aquaculture repositories contain offline augmentations and cross-repository re-uploads. It reports that 2,306 Balti images plus 168 expert NTD images collapsed to 625 distinct photographs, with 23 photographs shared between those two sources. It also reports an earlier pool covering NTD and 15 Roboflow tilapia repositories. — [Mendeley tilapia symptoms](https://data.mendeley.com/datasets/rd6jjfsfjc/1)
- Balti’s current Universe page shows 962 images, while the Mendeley compilation cites 2,306 Balti images. — [balti_disease](https://universe.roboflow.com/balti-vywwp/balti_disease); [Mendeley tilapia symptoms](https://data.mendeley.com/datasets/rd6jjfsfjc/1)
- catfish_2 page shows 1.2k images, while the trained-model line shows 7,357 images. Cutaneous tilapia shows 2.5k on the dataset card and 6,109 on the model line. Multiple-fish-disease shows 7.9k on the card and 12,115 on the model line. — Universe pages cited above
- FlatIMG paper includes GAN-generated disease images; the search-snippet lab page also offers generation images and says backgrounds were removed with a generation model. — [arXiv FlatIMG](https://arxiv.org/html/2407.11348v2)
- CuraPeces images were collected from Facebook, Google, DuckDuckGo, and similar sites in 2017. — [CuraPeces_Background](https://huggingface.co/datasets/jero98772/CuraPeces_Background)
- GitHub Ichthyophthirius files include the same stem in several formats, so 113 files are not 113 independent photographs. — contents API count above
- RMS photographs are original experimental images of PIT-tagged trout, with repeated dates for the same fish. — [Zenodo RMS v2](https://zenodo.org/records/23767410)

#### Multi-farm, multi-source, and multi-country coverage

- MatsyaDx-BD: aquaculture farms in Rajshahi Division, Bangladesh; one country. — [Mendeley MatsyaDx-BD](https://data.mendeley.com/datasets/sxkynv9t7n/2)
- South Asia: university department, Odisha farm, and website portals; mixed sources, not a documented multi-farm protocol. — [Kaggle South Asia](https://www.kaggle.com/datasets/subirbiswas19/freshwater-fish-disease-aquaculture-in-south-asia)
- Kaptai set: Tangor/Tanguar Haor and Kaptai Lake, Bangladesh. — [Kaggle utpoldas](https://www.kaggle.com/datasets/utpoldas/freshwater-fish-disease-dataset); paper extract
- NTD Kaggle text: one local farm near Sirinthorn Dam. — [Kaggle NTD](https://www.kaggle.com/datasets/engineeringubu/enhancing-disease-detection-in-nile-tilapia)
- FDR-Net paper: three commercial farms near Sirinthorn Dam, Thailand, March–June 2024. That paper’s images were not confirmed as the public Kaggle download. — [FDR-Net paper](https://www.mdpi.com/2073-8994/18/4/598)
- FlatIMG paper: 10 fisheries in Jeollanam-do, South Korea; marine flatfish. — [arXiv FlatIMG](https://arxiv.org/html/2407.11348v2)
- SalmonScan paper: online sources plus salmon firms; data-source location listed as Dhaka, Bangladesh. — [PMC SalmonScan](https://pmc.ncbi.nlm.nih.gov/articles/PMC11033148/)
- moonburntcat fish-disease set claims 11 species across marine, freshwater, tropical, temperate, economic, and ornamental groups; farms and countries are not named. — [Kaggle moonburntcat fish disease](https://www.kaggle.com/datasets/moonburntcat/fish-disease-image-datasets)
- RMS: one experimental facility, three tanks, Denmark/Czech collaboration, repeated photographs of the same PIT-tagged trout. — [Zenodo RMS v2](https://zenodo.org/records/23767410)
- AI-Hub: olive flounder farms in Jeju; Korean-national access only. — [AI-Hub 71345](https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=realm&dataSetSn=71345)
- Mendeley tilapia compilation mixes Kaggle NTD and Roboflow Balti plus extra Healthy photos; it is multi-repository, not a documented multi-farm field collection. — [Mendeley tilapia symptoms](https://data.mendeley.com/datasets/rd6jjfsfjc/1)

### Inferences
- Adding another Roboflow or Kaggle copy of South Asia, Balti, or the six-class tilapia set is unlikely to fix FishCare’s cross-dataset drop, because those pages are widely re-hosted and often augmented.
- The December 2026 Mendeley tilapia release is useful as a deduplicated evaluation set, not as a new farm camera.
- RMS is the clearest public example of same-camera healthy and diseased fish with boxes, but it is trout RMS, not carp or tilapia disease.
- A multi-country freshwater disease photo set with farm IDs was not found. The closest multi-source freshwater sets are MatsyaDx-BD farms, the Kaptai/haor pair, South Asia’s mixed sources, and the unverified three-farm NTD-1 paper description.
- For detection rather than classification, Balti, catfish_2, Saia, SUPTECH, and fish-fxgra are the downloadable box/segmentation options; provenance is unpublished on those Universe pages.

### Gaps
- No hash audit was run between FishCare’s local files and the new public candidates.
- NTD Kaggle archive contents were not visible, so it is unknown whether the public download contains boxes or only class folders.
- FDR-Net’s 10,910-image NTD-1 set was not found as a public download.
- The official FlatIMG lab page returned 404; the Kaggle mirror has an Unknown licence.
- Image counts on Roboflow cards and model-version lines conflict; independent photo counts are unknown without download.
- moonburntcat’s 1.12 GB set was not opened at file level, so farm identity and duplication are unknown.
- Access rules for a non-Korean student on AI-Hub were taken from the Korean page text “내국인만 데이터 신청이 가능합니다”; no English access page was checked.
