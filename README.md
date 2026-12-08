# Forecasting Reservoir Storage and Drought States in the Tajo, Guadiana and Júcar Basins

Data Mining course project (Minería de Datos, Universidad de Castilla-La Mancha, 2026), following the KDD process.

**Team:** Ayça Görgülü, Mina Özdoğan, Beyza Nur Balota

## Problem

Spain's official drought indicators only describe the *current* situation. This project uses data mining to **predict** reservoir storage and the official drought and Tajo-Segura transfer states several months ahead, for the 114 reservoirs of the Tajo, Guadiana and Júcar basins. The key reservoirs are Entrepeñas, Buendía, Alarcón and Contreras.

- **O1, regression:** forecast monthly % full 1, 3 and 6 months ahead.
- **O2, classification:** predict the drought state (Normal / Pre-alert / Alert / Emergency) and the transfer level (1-4).
- **O3, clustering:** group reservoirs by behaviour (seasonal vs. hyperannual).

These reservoirs are *hyperannual*: storage changes much more between years than within a year. The closest published model (Baron et al. 2026) performs poorly on this kind of reservoir. See [docs/PROJECT_SUMMARY.md](docs/PROJECT_SUMMARY.md) for details and [docs/literature_review.md](docs/literature_review.md) for related work.

## Repository structure

```
├── data/
│   ├── raw/          original downloads, never edited (not in git, see data/README.md)
│   ├── interim/      converted and cleaned intermediate files (not in git)
│   └── processed/    final modelling tables
├── src/              pipeline: numbered steps + shared modules (see below)
│   └── paths.py      shared paths used by every script
├── notebooks/        exploration and results; they only read data/processed (see notebooks/README.md)
├── run_pipeline.py   runs every step in order
├── figures/          figures produced by the scripts
├── reports/
│   ├── deliverable_1/  problem definition (PDF + script that generated its first draft)
│   ├── deliverable_2/  data selection, preprocessing and transformation
│   └── final/          final report (ACM), report script, result tables, BigML evaluation
├── docs/             project summary and literature review
└── requirements.txt
```

## Setup

Requires Python 3.11.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Reading the original `.mdb` file needs the **Microsoft Access ODBC driver** (Windows, "Microsoft Access Database Engine 2016 Redistributable"). It is only needed for step 01.

## Getting the data

The raw data is not stored in this repository because it is too large for GitHub. See [data/README.md](data/README.md) for how to download it.

## Running the pipeline

One command reproduces everything:

```bash
python run_pipeline.py              # all steps
python run_pipeline.py --list       # show the steps
python run_pipeline.py --from 10    # start at a given step
python run_pipeline.py --only 03    # one step
```

### How `src/` is organized

- **Numbered scripts** (`NN_name.py`) are the pipeline steps. Each one is short: it reads its input, calls functions, and writes its output. The first digit is the KDD phase:

  | Range | KDD phase |
  |---|---|
  | `0x` | Data selection and understanding |
  | `1x` | Preprocessing (cleaning, monthly aggregation) |
  | `2x` | Integration of other sources (rainfall, climate indices) |
  | `3x` | Transformation (labels, features) |
  | `4x` | Data mining (models, clustering) |
  | `5x` | Evaluation |

- **Modules without a number** (`paths.py`, and later e.g. `drought_rules.py`, `features.py`) hold reusable code. They are imported by the steps and notebooks, so every formula is written only once.

### Current steps

| Step | Script | Output |
|---|---|---|
| 00 | `python src/00_inspect_mdb.py` | Prints tables, columns and sample rows of the Access database |
| 01 | `python src/01_convert_to_csv.py` | `data/interim/reservoirs_spain_weekly.csv` (English column names, numeric values, `pct_full`) |
| 02 | `python src/02_basic_stats.py` | Prints dataset statistics |
| 03 | `python src/03_make_plots.py` | Exploratory figures `figures/fig1-5_*.png` |
| 04 | `python src/04_make_acm_figures.py` | Column-width figures for the ACM reports |
| 10 | `python src/10_clean.py` | `data/interim/reservoirs_weekly_clean.csv` (study + reference basins, cleaned and flagged), `data/processed/reservoirs.csv` (one row per reservoir), `reports/deliverable_2/tables/cleaning_log.csv` |
| 11 | `python src/11_monthly.py` | `data/interim/reservoirs_monthly.csv` (monthly first / mean / last storage per reservoir, plus the Entrepeñas + Buendía and Alarcón + Contreras systems), `reports/deliverable_2/tables/monthly_summary.csv` |
| 20 | `python src/20_catchments.py` | `data/processed/catchments.csv`: 4 basins (Spanish parts) and 4 key-reservoir headwaters built from HydroBASINS level 8; map `figures/fig_d2_catchments.png` |
| 21 | `python src/21_chirps.py` | `data/processed/rainfall_monthly.csv`: CHIRPS monthly rainfall per catchment (1981 onwards) and SPI over 3-36 months (fitted on 1981-2016); `rainfall_summary.csv` |
| 22 | `python src/22_climate_indices.py` | `data/processed/climate_indices.csv`: monthly NAO (NOAA) and WeMO (computed from NCEP-NCAR sea-level pressure) |
| 30 | `python src/30_labels.py` | `data/interim/labels_monthly.csv`: State Index and drought state for every reservoir-month, transfer level for Entrepeñas + Buendía; `class_balance.csv`, `transfer_levels.csv` |
| 31 | `python src/31_features.py` | `data/interim/features_monthly.csv`: storage lags, changes, rolling means, monthly averages, targets 1/3/6 months ahead; `seasonal_share.csv` |
| 32 | `python src/32_build_dataset.py` | `data/processed/model_table.csv.gz` (final table with train/validation/test split, rainfall and climate columns when available) and `data_card.csv` |

Shared modules: `paths.py` (file locations), `study_area.py` (basins, key reservoirs, combined systems, split dates), `drought_rules.py` (State Index, drought states, transfer levels) and `features.py` (feature functions).

Everything fitted on the data (State Index reference values, monthly averages, seasonal share) uses only the training years (1988-2016), so the validation and test periods never leak into the features or labels.

## Data sources

| Source | Use | License |
|---|---|---|
| MITECO, *Base de datos del Boletín Hidrológico* (BD-Embalses) | Weekly reservoir storage, 1988-2026 | Open data, Spanish Government |

| CHIRPS v2.0 monthly rainfall, 0.05° (via IRI Data Library) | Rainfall per catchment, SPI | Public domain (CHC, UCSB) |
| HydroBASINS v1c, Europe, level 8 (HydroSHEDS) | Catchment outlines | Free for non-commercial use |
| NOAA CPC monthly NAO index | Climate pattern | Public domain |
| NCEP-NCAR reanalysis sea-level pressure (via IRI) | WeMO index (San Fernando minus Padua) | Public domain |

## Deliverables

| Deliverable | Due | Files |
|---|---|---|
| 1. Problem definition | 30 Oct 2026 | [reports/deliverable_1/Deliverable1.pdf](reports/deliverable_1/Deliverable1.pdf) |
| 2. Data selection, preprocessing and transformation | 27 Nov 2026 | `reports/deliverable_2/` |
| 3. Final report and presentation | 16 Dec 2026 | [reports/final/FinalReport.pdf](reports/final/FinalReport.pdf), notebook [notebooks/2.0-model-results.ipynb](notebooks/2.0-model-results.ipynb) ([open in Colab](https://colab.research.google.com/github/aycagorgulu0/reservoir-drought-forecasting/blob/main/notebooks/2.0-model-results.ipynb)), BigML evaluation in `reports/final/bigml/` |

## Final results (test years 2021-2026)

All models are trained on 1988-2020 and tested once on 2021-2026. Full numbers are in [reports/final/FinalReport.pdf](reports/final/FinalReport.pdf) and `reports/final/tables/`.

- **O1 storage forecast:** random forest and gradient boosting beat the three baselines at every horizon (median NSE at 3 months: random forest 0.49, best baseline 0.39); hyperannual reservoirs are as predictable as seasonal ones at 1-3 months but harder at 6 months.
- **O2 transfer level:** forecasting storage and applying the official rules predicts the Tajo-Segura transfer level better than a direct classifier.
- **O3 clusters:** one model per reservoir cluster gives the lowest error at 6 months.
- **BigML check:** a BigML Decision Forest on the same rows reaches RMSE 11.10 and R² 0.83 at 3 months (Python random forest: RMSE 10.32, R² 0.85).
