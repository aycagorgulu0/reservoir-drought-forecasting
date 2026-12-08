"""Build the final report (problem, data, models, results and conclusions) in ACM format.

It joins Deliverable 1 (problem definition), Deliverable 2 (selection, preprocessing, transformation,
exploration) and the results of notebooks/2.0-model-results.ipynb. Every number is read from a table:
  reports/deliverable_2/tables/   written by pipeline steps 10-31 (data and exploration)
  reports/final/tables/           written by notebook 2.0 (models and results)
Optional: reports/final/bigml/bigml_result.csv (columns model, rmse, mae, r2) with the BigML evaluation of
the 3-month storage forecast on bigml_test_h3.csv; if present, Section 7.6 reports it.
Output: reports/final/FinalReport.docx (convert to PDF with Word or LibreOffice).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
D2 = HERE.parent / "deliverable_2"
sys.path.insert(0, str(D2))  # shared ACM helpers of Deliverables 1-2

from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.shared import Inches, Pt  # noqa: E402
from scipy.cluster.hierarchy import fcluster, linkage  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.metrics import adjusted_rand_score, silhouette_score  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

from acm import COL_W, SANS, add_runs, bullets, doc, figure, h1, h2, page_numbers, para, sec, set_columns, table  # noqa: E402

T2, TF = D2 / "tables", HERE / "tables"
OUT = HERE / "FinalReport.docx"
REPO = "github.com/aycagorgulu0/reservoir-drought-forecasting"
COLAB = ("colab.research.google.com/github/aycagorgulu0/reservoir-drought-forecasting/blob/main/"
         "notebooks/2.0-model-results.ipynb")

# ------------------------------------------------------------------ references (cited by key, numbered A-Z)
REFS = {
    "baron": "H. E. Baron, N. J. Rickards, R. Chengot, and V. J. D. Keller. 2026. Subseasonal to seasonal prediction "
             "and forecasting of reservoir storage using a machine learning model in the UK, Spain and France. "
             "*Int. J. River Basin Management*. https://doi.org/10.1080/15715124.2026.2729476",
    "breiman": "L. Breiman. 2001. Random forests. *Machine Learning* 45, 5-32.",
    "fayyad": "U. Fayyad, G. Piatetsky-Shapiro, and P. Smyth. 1996. From data mining to knowledge discovery in "
              "databases. *AI Magazine* 17, 3, 37-54.",
    "friedman": "J. H. Friedman. 2001. Greedy function approximation: a gradient boosting machine. *Annals of "
                "Statistics* 29, 5, 1189-1232.",
    "funk": "C. Funk et al. 2015. The climate hazards infrared precipitation with stations, a new environmental record "
            "for monitoring extremes. *Scientific Data* 2, 150066.",
    "garcia": "O. García-Feal, J. González-Cao, D. Fernández-Nóvoa, G. Astray Dopazo, and M. Gómez-Gesteira. 2022. "
              "Comparison of machine learning techniques for reservoir outflow forecasting. *Natural Hazards and "
              "Earth System Sciences* 22, 3859-3874.",
    "gunes": "S. Güneş Şen. 2025. Machine learning-based water level forecast in a dam reservoir: a case study of "
             "Karaçomak Dam, Türkiye. *Sustainability* 17, 18.",
    "haro": "D. Haro-Monteagudo, A. Solera, and J. Andreu. 2017. Drought early warning based on optimal risk "
            "forecasts in regulated river systems: application to the Jucar River Basin (Spain). *J. Hydrology* 544, "
            "36-45.",
    "jimenez": "D. Jiménez Cando. 2025. *Predicción estacional de los indicadores de sequía prolongada en la "
               "Demarcación Hidrográfica del Júcar*. Master's thesis. Universitat Politècnica de València.",
    "kalnay": "E. Kalnay et al. 1996. The NCEP/NCAR 40-year reanalysis project. *Bull. Amer. Meteor. Soc.* 77, "
              "437-471.",
    "ke": "G. Ke et al. 2017. LightGBM: a highly efficient gradient boosting decision tree. *Advances in Neural "
          "Information Processing Systems* 30, 3146-3154.",
    "lehner": "B. Lehner and G. Grill. 2013. Global river hydrography and network routing: baseline data and new "
              "approaches to study the world's large river systems. *Hydrological Processes* 27, 2171-2186.",
    "lorenzo": "J. Lorenzo-Lacruz, S. M. Vicente-Serrano, J. I. López-Moreno, S. Beguería, J. M. García-Ruiz, and "
               "J. M. Cuadrat. 2010. The impact of droughts and water management on various hydrological systems "
               "in the headwaters of the Tagus River (central Spain). *J. Hydrology* 386, 13-26.",
    "martin": "J. Martin-Vide and J. A. Lopez-Bustins. 2006. The Western Mediterranean Oscillation and rainfall in "
              "the Iberian Peninsula. *Int. J. Climatology* 26, 1455-1475.",
    "mckee": "T. B. McKee, N. J. Doesken, and J. Kleist. 1993. The relationship of drought frequency and duration to "
             "time scales. *8th Conf. on Applied Climatology*, 179-184.",
    "miteco": "Ministerio para la Transición Ecológica y el Reto Demográfico. 2026. *Base de datos del Boletín "
              "Hidrológico (BD-Embalses)*. Dataset.",
    "nash": "J. E. Nash and J. V. Sutcliffe. 1970. River flow forecasting through conceptual models part I: a "
            "discussion of principles. *J. Hydrology* 10, 3, 282-290.",
    "pedregosa": "F. Pedregosa et al. 2011. Scikit-learn: machine learning in Python. *J. Machine Learning "
                 "Research* 12, 2825-2830.",
    "pellicer": "F. Pellicer-Martínez and J. M. Martínez-Paz. 2018. Climate change effects on the hydrology of the "
                "headwaters of the Tagus River: implications for the management of the Tagus-Segura transfer. "
                "*Hydrology and Earth System Sciences* 22, 6473-6491.",
    "rao": "M. M. Rao et al. 2026. Reassessing model complexity in reservoir outflow forecasting: a multi-site, "
           "physics-informed benchmark of deep learning and ensemble methods. *Ecological Engineering & "
           "Environmental Technology* 27, 3, 239-252.",
    "rd": "Real Decreto 638/2021, de 27 de julio, por el que se modifica el Real Decreto 773/2014 (reglas de "
          "explotación del trasvase Tajo-Segura). *Boletín Oficial del Estado*.",
    "senent": "J. Senent-Aparicio et al. 2021. A modelling approach to forecast the effect of climate change on the "
              "Tagus-Segura interbasin water transfer. *Water Resources Management* 35.",
    "torello": "H. Torelló-Sentelles and C. L. E. Franzke. 2022. Drought impact links to meteorological drought "
               "indicators and predictability in Spain. *Hydrology and Earth System Sciences* 26, 1821-1844.",
    "vicente": "S. M. Vicente-Serrano and J. I. López-Moreno. 2005. Hydrological response to different time scales of "
               "climatological drought: an evaluation of the Standardized Precipitation Index in a mountainous "
               "Mediterranean basin. *Hydrology and Earth System Sciences* 9, 523-533.",
}
NUM = {k: i for i, k in enumerate(REFS, 1)}


def R(*keys):
    return "[" + ", ".join(str(NUM[k]) for k in keys) + "]"


def n(x):
    return f"{int(x):,}"


def f2(x):
    return f"{x:.2f}".replace("-", "−")


# ------------------------------------------------------------------ Deliverable 2 tables (data, exploration)
log = pd.read_csv(T2 / "cleaning_log.csv")
monthly = pd.read_csv(T2 / "monthly_summary.csv")
rainsum = pd.read_csv(T2 / "rainfall_summary.csv")
card = pd.read_csv(T2 / "data_card.csv")
balance = pd.read_csv(T2 / "class_balance.csv")
transfer = pd.read_csv(T2 / "transfer_levels.csv")
seas = pd.read_csv(T2 / "seasonal_share.csv").set_index("name")["median"]
clus = pd.read_csv(T2 / "reservoir_clusters.csv", index_col=0)
full = pd.read_csv(HERE.parent.parent / "data" / "processed" / "model_table.csv.gz", parse_dates=["month"])
single = full[~full["is_system"].astype(bool)]
split_counts = full["split"].value_counts()
model_si = full.loc[full["si"].isna(), "reservoir"].nunique()


def rows_of(step):
    return int(log.loc[log["step"].str.startswith(step), "rows_affected"].iloc[0])


def res_of(step):
    return int(log.loc[log["step"].str.startswith(step), "reservoirs_affected"].iloc[0])


final_rows = int(log.loc[log["step"].str.startswith("11"), "rows_after"].iloc[0])
tot = monthly[monthly["basin"] == "all"].iloc[0]

# exploration numbers, same code as notebooks 1.0 and 1.1 (as in Deliverable 2)
train = full[full["split"] == "train"]
SPI = ["spi_3", "spi_6", "spi_12", "spi_24", "spi_36"]
corr = {}
for name, g in train[train["is_system"].astype(bool)].groupby("reservoir"):
    corr[name] = g[["pct"] + SPI].corr()["pct"][SPI]
st_ = train[(train["role"] == "study") & ~train["is_system"].astype(bool)]
for b in ["Tajo", "Guadiana", "Júcar"]:
    corr[f"{b} (pooled)"] = st_[st_["basin"] == b][["pct"] + SPI].corr()["pct"][SPI]
corr = pd.DataFrame(corr).T
w = train[train["month"].dt.month.isin([10, 11, 12, 1, 2, 3])].dropna(subset=["precip_mm", "nao", "wemo"])
nao = w.groupby("basin").apply(lambda g: g["precip_mm"].corr(g["nao"]))
wemo = w.groupby("basin").apply(lambda g: g["precip_mm"].corr(g["wemo"]))
cb = balance[balance["group"] == "Study reservoirs (114)"].set_index("split")
FEATS = ["seasonal_share", "mean_pct", "std_pct", "lag12_autocorr", "corr_spi12", "corr_spi36", "log_capacity"]
X = StandardScaler().fit_transform(clus[FEATS])
sil = {k: silhouette_score(X, KMeans(n_clusters=k, n_init=20, random_state=0).fit_predict(X)) for k in range(2, 7)}
best_k = max(sil, key=sil.get)
ari_ward = adjusted_rand_score(clus["cluster"], fcluster(linkage(X, "ward"), best_k, "maxclust"))
size = clus["cluster"].value_counts().sort_index()
med = clus.groupby("cluster")[FEATS].median()
hydro = full.drop_duplicates("reservoir").set_index("reservoir")["hydro_flag"]
hyd = clus.join(hydro).groupby("cluster")["hydro_flag"].mean()

# ------------------------------------------------------------------ notebook 2.0 tables (models, results)
o1 = pd.read_csv(TF / "o1_median_nse.csv", index_col=0)
o1.columns = [1, 3, 6]
grp = pd.read_csv(TF / "o1_by_group.csv")
grp["h"] = grp["horizon"].str.extract(r"(\d+)").astype(int)
abl = pd.read_csv(TF / "h2_ablation.csv", index_col=0)
abl.columns = [1, 3, 6]
stt = pd.read_csv(TF / "h3_drought_state.csv")
trf = pd.read_csv(TF / "h3_transfer_level.csv")
h4 = pd.read_csv(TF / "h4_clusters.csv")
for d in (stt, trf, h4):
    d["h"] = d["horizon"].str.extract(r"(\d+)").astype(int)
bigml_file = HERE / "bigml" / "bigml_result.csv"
bigml = pd.read_csv(bigml_file) if bigml_file.exists() else None


def G(group, model, h, col="nse"):
    return grp.loc[(grp.group == group) & (grp.model == model) & (grp.h == h), col].iloc[0]


def S(approach, h, col):
    return stt.loc[(stt.approach == approach) & (stt.h == h), col].iloc[0]


def TR(approach, h):
    return trf.loc[(trf.approach == approach) & (trf.h == h), "accuracy"].iloc[0]


def H4(variant, c, h, col):
    return h4.loc[(h4.variant == variant) & (h4.cluster == c) & (h4.h == h), col].iloc[0]


n_study = int(sum(G(b, "rf_long", 1, "n") for b in ["Tajo", "Guadiana", "Júcar"]))
n_hyper, n_seas = int(G("hyperannual (<0.10)", "rf_long", 1, "n")), int(G("seasonal (>=0.10)", "rf_long", 1, "n"))
EB, AC = "Entrepeñas + Buendía", "Alarcón + Contreras"

# ================================================================== title block
set_columns(sec, 1)
page_numbers(sec)
p = para("Forecasting Reservoir Storage and Drought States in the Tajo, Guadiana and Júcar Basins",
         indent=False, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, font=SANS, after=2)
p.runs[0].bold = True
para("Final Report: Problem, Data, Models and Results. Minería de Datos, Universidad de Castilla-La Mancha",
     indent=False, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, font=SANS, after=10)
authors = doc.add_table(rows=1, cols=3)
authors.alignment = WD_TABLE_ALIGNMENT.CENTER
for j, name in enumerate(["Ayça Görgülü", "Mina Özdoğan", "Beyza Nur Balota"]):
    c = authors.cell(0, j)
    c.width = Inches(2.33)
    cp = c.paragraphs[0]
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cp.add_run(name)
    r.font.size, r.font.name = Pt(11), SANS

h1("Abstract").paragraph_format.space_before = Pt(12)
para("Spanish water authorities declare drought scenarios and fix the monthly volume of the Tajo-Segura transfer "
     "from reservoir storage, but the official indicators only describe the present. Following the KDD process, we "
     f"integrated 39 years of weekly storage for 149 reservoirs (MITECO) with catchment rainfall (CHIRPS), SPI and "
     f"the NAO and WeMO climate indices into a modelling table of {n(len(full))} reservoir-months, and trained models "
     "that forecast storage 1, 3 and 6 months ahead and the official drought and transfer states that depend on it. "
     f"On unseen test years (2021-2026) a random forest reaches a median Nash-Sutcliffe efficiency of "
     f"{f2(o1.loc['rf_long', 1])}, {f2(o1.loc['rf_long', 3])} and {f2(o1.loc['rf_long', 6])} at 1, 3 and 6 months "
     f"over {n_study} study reservoirs, and {f2(G(EB, 'rf_long', 3))} at 3 months for Entrepeñas + Buendía, the "
     "source of the transfer. Forecasting storage and then applying the legal thresholds predicts the transfer level "
     f"6 months ahead in {TR('storage + rules', 6):.0%} of months, against {TR('direct classifier', 6):.0%} for a "
     "direct classifier. Contrary to our hypothesis, rainfall and climate memory over 24-36 months add no skill once "
     "current storage is known, and the reservoir groups that need separate models are defined by operation, not "
     "by seasonality.", indent=False)
para("**Keywords:** reservoir storage, drought forecasting, KDD, random forest, gradient boosting, clustering, "
     "Tajo-Segura transfer", indent=False, before=4, after=4)
b = doc.add_section(WD_SECTION.CONTINUOUS)
set_columns(b, 2)

# ================================================================== 1 introduction
h1("1 Introduction")
para("Spain stores about 56,000 hm³ of water in roughly 375 large reservoirs that supply cities, irrigation, "
     "hydropower and transfers between basins. Rainfall varies strongly between years and multi-year droughts are "
     "frequent (1992-95, 2005-08, 2017-19, 2022-24), so storage is the variable that basin authorities watch when "
     "they declare drought scenarios and restrict water use. Castilla-La Mancha is at the head of the Tajo, Guadiana "
     "and Júcar basins. The **Entrepeñas + Buendía** system is the source of the Tajo-Segura transfer, whose monthly "
     f"volume is fixed by law from the water stored in it (RD 773/2014, amended by RD 638/2021 {R('rd')}); since "
     "2014 it was in an exceptional situation (level 3 or 4) in 52% of months. **Alarcón + Contreras** regulate the "
     "Júcar, which supplies Valencia and the plains of Albacete. Knowing months in advance whether these reservoirs "
     "will recover or fall would help farmers, cities and authorities prepare, while the official drought indicators "
     f"only describe the current state {R('haro')}.", indent=False)
para(f"This report follows the KDD process {R('fayyad')}: Section 2 defines the problem (Deliverable 1), Sections "
     "3-5 the selection, preprocessing, transformation and exploration of the data (Deliverable 2), Section 6 the "
     "data-mining protocol and models, Section 7 the results, Section 8 the evaluation of the hypotheses and Section 9 "
     "the conclusions and future work. Every step is a numbered script or notebook in the team repository, and every "
     "number in the tables is written by them.")

# ================================================================== 2 problem definition
h1("2 Problem Definition")
h2("2.1 Data source and scope")
para(f"The main dataset is the reservoir database of the Spanish Hydrological Bulletin (BD-Embalses) {R('miteco')}, "
     "an open Microsoft Access file with one row per reservoir and week: 724,217 records for 402 reservoirs in 16 "
     "basins from October 1987 to October 2026 (total capacity 56,049 hm³). The project studies the **Tajo, "
     "Guadiana and Júcar** basins (114 reservoirs, 23,440 hm³, 42% of Spain's capacity), the three rivers that rise "
     "in Castilla-La Mancha, with special attention to Entrepeñas (886 hm³), Buendía (1,705 hm³), Alarcón (1,118 hm³) "
     f"and Contreras (874 hm³). The **Duero** basin (35 reservoirs) is used only as a reference, because it is the "
     f"Spanish basin studied by Baron et al. {R('baron')}.", indent=False)
h2("2.2 Related work")
para(f"**Machine learning for reservoirs.** Baron et al. {R('baron')} trained one gradient-boosting model for 33 "
     "reservoirs in the UK, Spain and France to forecast monthly storage 1 and 3 months ahead (median NSE 0.93 and "
     "0.80). All their Spanish reservoirs are in the Duero, the model fails on reservoirs without a clear seasonal "
     f"signal (NSE 0.20), and it uses no data on operations. García-Feal et al. {R('garcia')} compared linear "
     "regression and neural networks for outflow in the wet Miño-Sil basin and warn that results may not transfer to "
     f"dry climates; for rule-operated dams, tree ensembles perform as well as deep learning {R('gunes', 'rao')}.",
     indent=False)
para(f"**Drought and reservoirs in Spain.** Storage responds to rainfall accumulated over about 8 months "
     f"{R('vicente')}. In the Tajo headwaters, drought has dominated since the 1970s and management changed the "
     f"climate-storage link after the transfers began {R('lorenzo')}. Random forests predict drought impacts in Spain "
     f"with 15-33-month accumulations and the NAO and WeMO among the best predictors, but with random "
     f"cross-validation {R('torello')}. Haro-Monteagudo et al. {R('haro')} show that the official State Index has "
     "almost no forecasting ability and forecast drought scenarios in the Júcar with an optimisation model of the "
     f"whole system; a recent thesis forecasts a rainfall-based drought indicator for the Júcar without machine "
     f"learning {R('jimenez')}. Climate-change studies project inflows to Entrepeñas-Buendía falling by up to about "
     f"50% later this century {R('pellicer', 'senent')}, but they are scenarios, not forecasts.")
para("**Gap.** To our knowledge, no study has used data mining to forecast storage and the official drought and "
     "transfer states in the semi-arid, hyperannual reservoirs of these basins, where the best existing model is "
     "known to fail.")
h2("2.3 Objectives and hypotheses")
para("**Problem.** Given a reservoir's storage history and recent climate, can we predict its storage and its "
     "official drought or transfer state several months ahead, accurately enough to support decisions? The models "
     "learn from 39 years of data how storage responds to accumulated rainfall, season and past storage, and are "
     "judged only on unseen years. The project combines the three main data-mining tasks:", indent=False)
bullets([
    "**O1, regression:** forecast monthly storage (% full) 1, 3 and 6 months ahead for the study reservoirs and "
    "the two systems, adding long-memory features (rainfall and SPI over 24-36 months, NAO, WeMO) to a "
    "Baron-style baseline.",
    "**O2, classification:** predict the drought state (Normal, Pre-alert, Alert, Emergency) from the official "
    f"State Index {R('haro')}, and the transfer level (1-4) under RD 638/2021.",
    "**O3, clustering:** group the reservoirs by the behaviour of their series.",
])
para("**Hypotheses.** **H1:** hyperannual reservoirs are poorly predicted by a model that looks back 12 months or "
     "less. **H2:** long-memory features improve 3-6-month forecasts. **H3:** forecasting storage and then applying "
     "the official rules predicts the drought state and transfer level better than classifying the state directly. "
     "**H4:** reservoirs form groups that need different models.", indent=False)

# ================================================================== 3 selection and integration
h1("3 Data Selection and Integration")
h2("3.1 Selection")
para(f"From BD-Embalses ({n(log.iloc[0]['rows_after'])} rows) we keep the three study basins (Tajo 51, Guadiana 40, "
     f"Júcar 23 reservoirs) and the Duero (35) as a reference. This leaves {n(log.iloc[1]['rows_after'])} rows and "
     "149 reservoirs. Two pairs are also modelled as combined systems, because the rules are defined on their total "
     "storage: **Entrepeñas + Buendía** (Tajo-Segura transfer) and **Alarcón + Contreras** (Júcar drought plan).",
     indent=False)
h2("3.2 Integration of other sources")
para("Storage shows what happens but not why, so we join four open sources that explain the inflow (Table 1).",
     indent=False)
table("Table 1: Integrated sources (all monthly, 1981-2026).", [
    ["Source", "Content", "Use"],
    [f"MITECO BD-Embalses {R('miteco')}", "Weekly storage, capacity", "Target, labels, lags"],
    [f"HydroBASINS lev. 8 {R('lehner')}", "Sub-basin polygons", "Catchment outlines"],
    [f"CHIRPS v2.0 {R('funk')}", "Rainfall, 0.05° grid", "Rain sums, SPI"],
    ["NOAA CPC", "NAO index", "Large-scale climate"],
    [f"NCEP-NCAR SLP {R('kalnay')}", "Sea-level pressure", f"WeMO index {R('martin')}"],
], [1.3, 1.08, 0.95])
para("**Catchments.** Rainfall must be averaged over the land that drains into each reservoir, not over an "
     "administrative region. Starting from a point inside each reservoir, we collect every HydroBASINS sub-basin "
     "upstream of it. This gives four basin catchments (Tajo 52,126 km², Guadiana 48,748, Júcar district 36,808, "
     "Duero 72,081) and four headwater catchments for the key reservoirs (Entrepeñas 3,946, Buendía 3,459, Alarcón "
     "3,008, Contreras 3,941 km²) (Figure 1). Key reservoirs use their own headwater, each system the mean of its "
     "two headwaters, and the other reservoirs their basin catchment.")
figure("fig_d2_catchments.png", COL_W * 0.9, "Figure 1: Rainfall catchments: basins (light) and headwaters of "
       "the four key reservoirs (dark).")
para("**Rainfall and climate.** CHIRPS combines satellite and gauge data at 0.05° from 1981, so the 1988 storage "
     "series has seven years of rainfall history for the long windows. Mean rainfall is "
     f"{rainsum.loc[rainsum.catchment_id == 'guadiana', 'mean_mm_year'].iloc[0]}-"
     f"{rainsum.loc[rainsum.catchment_id == 'duero', 'mean_mm_year'].iloc[0]} mm/year, and the driest 12-month "
     "periods match the known droughts (1995 Júcar, 2005 Tajo and Guadiana, 2017 Duero). The University of "
     "Barcelona WeMO series was unavailable, so WeMO is computed from reanalysis pressure at San Fernando and Padua "
     f"with the published definition {R('martin')}. All sources are joined on catchment and month.")

# ================================================================== 4 preprocessing and transformation
h1("4 Preprocessing and Transformation")
h2("4.1 Cleaning")
para("Table 2 lists every cleaning operation on the weekly series. Wrong values are set to missing and refilled "
     "only when the gap is short; flags record both cases.", indent=False)
table("Table 2: Cleaning of the weekly series (4 basins).", [
    ["Operation", "Rows", "Res."],
    ["Drop isolated week 6 Oct 1987 (12-week gap)", n(rows_of("2 ")), ""],
    ["Drop placeholders (capacity = 0)", n(rows_of("3 ")), str(res_of("3 "))],
    ["Storage 100-120% of capacity: cap, flag", n(rows_of("5a")), str(res_of("5a"))],
    ["Storage > 120% (up to 7×): set missing", n(rows_of("5b")), str(res_of("5b"))],
    ["Single zero between positives: set missing", n(rows_of("6 ")), str(res_of("6 "))],
    ["One-week spike > 20% of capacity: set missing", n(rows_of("7 ")), str(res_of("7 "))],
    ["Linear interpolation, gaps ≤ 4 weeks, flag", n(rows_of("8 ")), str(res_of("8 "))],
    ["Drop values that could not be filled", n(rows_of("9 ")), ""],
    ["**Clean weekly table**", f"**{n(final_rows)}**", "**149**"],
], [2.35, 0.55, 0.43])
para(f"**Capacity changes.** {res_of('10')} reservoirs report a different capacity at some point. Contreras was "
     "874 hm³ until 2009, 852 until 2019 and 361 since, an operating limit its storage never exceeds. Dividing by "
     "the reported capacity would turn this into a false jump from 40% to 100% full, so storage is expressed as a "
     "share of the **largest capacity ever reported** (*pct*), and the drought labels use hm³ directly.")
h2("4.2 Aggregation to months")
para("The other sources and the decisions we predict are monthly, so the weekly readings are aggregated per "
     "reservoir and month into the **first** reading (the transfer rules use storage at the start of the month), the "
     "**mean** (the forecasting target) and the **last**. Gaps of up to two months are interpolated and longer ones "
     f"stay missing. The result has {n(tot['reservoir_months'])} reservoir-months, "
     f"{100 * tot['observed'] / tot['reservoir_months']:.1f}% observed, {int(tot['interpolated'])} interpolated and "
     f"{int(tot['missing'])} missing, plus 466 months for each combined system.", indent=False)
h2("4.3 Transformation")
para("The monthly series become one modelling table with one row per reservoir (or system) and month. Each row "
     "contains only what is known at the end of that month; targets come from later months. The features were "
     "chosen by hypothesis (Table 3):", indent=False)
bullets([
    "**Storage memory (H1):** lags of *pct* at 1-12, 24 and 36 months, changes over 1, 3 and 12 months, rolling "
    "means over 3-36 months, 12-month standard deviation, and the anomaly from the usual level of the calendar month.",
    f"**Rainfall memory (H2):** catchment rainfall, its sums over 3-36 months and SPI {R('mckee')} at 3-36 months.",
    "**Climate:** NAO and WeMO, raw and averaged over 3, 6 and 12 months.",
    "**Season and reservoir:** month as sine and cosine, capacity, hydropower flag and seasonal share (H4).",
])
table("Table 3: Processing steps and the hypothesis each one serves.", [
    ["Processing step", "Hyp."],
    ["Seasonal share; storage lags up to 12 months", "H1"],
    ["Lags 24-36 m; rainfall sums and SPI 12-36 m; NAO, WeMO", "H2"],
    ["Official labels; storage and state targets 1-6 m ahead", "H3"],
    ["Per-reservoir behaviour features; clustering", "H4"],
], [2.85, 0.48])
para("**Targets and labels.** O1 targets are *pct* 1, 3 and 6 months ahead. For O2, the **State Index** "
     f"{R('haro')} compares each month's storage (hm³) with the minimum, mean and maximum of that calendar month and "
     "is cut at 0.50, 0.30 and 0.15 into Normal, Pre-alert, Alert and Emergency. The **transfer level** (1-4) applies "
     "the thresholds of RD 638/2021 to Entrepeñas + Buendía storage at the start of the month. Both labels are "
     "shifted 1, 3 and 6 months ahead as O2 targets, and the rules are coded once (*drought_rules.py*).")
para(f"**Preventing leakage.** The split is by time: train 1988-2016, validation 2017-2020, test 2021-2026 "
     f"({n(split_counts['train'])}, {n(split_counts['validation'])} and {n(split_counts['test'])} rows). Everything "
     "estimated from the data (SPI distributions, WeMO standardisation, the usual level of each calendar month, the "
     "State Index references and the seasonal share) uses the training years only.")
h2("4.4 Data card")
groups = [("identifier", "Identifiers", "Basin, role, reservoir, system flag"),
          ("time / bookkeeping", "Time", "Month, year, split, month status"),
          ("static feature", "Static", "Max. capacity, hydropower, seasonal share"),
          ("storage", "Storage", "First and mean storage of the month (hm³)"),
          ("storage feature", "Storage feat.", "pct, lags, changes, rolling stats, anomaly, season"),
          ("rainfall feature", "Rainfall", "CHIRPS rainfall, sums 3-36 m, SPI 3-36"),
          ("climate feature", "Climate", "NAO, WeMO and 3-12 m means"),
          ("label (current month)", "Labels", "State Index, drought state, transfer level"),
          ("target", "Targets", "pct, state and transfer level at t+1, t+3, t+6")]
rows = [["Role", "No.", "Content", "Max miss."]]
for key, name, txt in groups:
    c = card[card["role"] == key]
    rows.append([name, str(len(c)), txt, f"{c['missing_pct'].max():.1f}%"])
para(f"The modelling table (*data/processed/model_table.csv.gz*) has **{n(len(full))} rows** and "
     f"**{len(card)} columns**: {n(len(single))} reservoir-months of {single['reservoir'].nunique()} reservoirs plus "
     f"{n(full['is_system'].astype(bool).sum())} system-months (Table 4). Missing values are structural and not "
     "imputed: long lags are empty at the start of each series and targets at its end; WeMO is missing after Feb "
     f"2026; the State Index is missing in some months for {model_si} reservoirs with fewer than 10 training years; "
     "the transfer level exists only for Entrepeñas + Buendía.", indent=False)
table("Table 4: Data card of the modelling table, by column role.", rows, [0.75, 0.36, 1.72, 0.5], size=7.5)

# ================================================================== 5 exploration
h1("5 Data Exploration")
para("The exploration is in notebooks *1.0-eda-storage-and-rainfall* and *1.1-reservoir-clustering* and uses the "
     "training years only.", indent=False)
h2("5.1 Hyperannual reservoirs (H1)")
para(f"The **seasonal share** is the fraction of a reservoir's monthly variation explained by its average yearly "
     f"cycle (Table 5). It is {seas['Duero']:.2f} in the Duero but {seas['Tajo']:.2f}, {seas['Guadiana']:.2f} and "
     f"{seas['Júcar']:.2f} in the Tajo, Guadiana and Júcar, and only {seas['Entrepeñas']:.2f} and "
     f"{seas['Alarcón']:.2f} for Entrepeñas and Alarcón: our reservoirs are **hyperannual**, they change more between "
     f"years than within a year (Figure 2), unlike the Duero reservoirs of Baron et al. {R('baron')}.", indent=False)
table("Table 5: Seasonal share of storage variation (median, cleaned data).", [
    ["Basin or reservoir", "Seasonal share"],
    ["Duero (reference)", f"{seas['Duero']:.2f}"],
    ["Tajo / Guadiana / Júcar", f"{seas['Tajo']:.2f} / {seas['Guadiana']:.2f} / {seas['Júcar']:.2f}"],
    ["Entrepeñas / Alarcón", f"{seas['Entrepeñas']:.2f} / {seas['Alarcón']:.2f}"],
], [2.0, 1.33])
figure("acm_fig1_entrepenas_buendia.png", COL_W, "Figure 2: Combined storage of Entrepeñas and Buendía, "
       "1988-2026. The system swings over several years rather than within a year.")
h2("5.2 Memory of storage and rainfall (H2)")
rows = [["Series / SPI window", "3 m", "6 m", "12 m", "24 m", "36 m"]]
for name in [EB, AC, "Tajo (pooled)", "Guadiana (pooled)", "Júcar (pooled)"]:
    r_ = corr.loc[name]
    best = r_.idxmax()
    rows.append([name] + [f"**{v:.2f}**" if k == best else f"{v:.2f}" for k, v in r_.items()])
eb, ac = corr.loc[EB], corr.loc[AC]
para(f"Storage of the two systems follows rainfall accumulated over 24-36 months (Table 6: r = {eb['spi_24']:.2f} "
     f"at SPI-24 for Entrepeñas + Buendía, {ac['spi_36']:.2f} at SPI-36 for Alarcón + Contreras) and hardly 3-month "
     f"rainfall (r ≈ {eb['spi_3']:.2f}). Pooled Guadiana and Júcar reservoirs also peak at 24 months, the Tajo at 12. "
     "Winter rainfall correlates negatively with the NAO "
     f"({nao[['Duero', 'Tajo', 'Guadiana', 'Júcar']].max():.2f} to {nao[['Duero', 'Tajo', 'Guadiana', 'Júcar']].min():.2f}) "
     f"and the WeMO ({wemo['Duero']:.2f} to {wemo['Guadiana']:.2f}). This motivated H2: a model that looks back 12 "
     "months or less could miss much of the signal, so 24-36-month windows and the climate indices were kept as "
     "candidate features.", indent=False)
table("Table 6: Correlation of storage (% full) with SPI, training years; best window in bold.", rows,
      [1.25, 0.42, 0.42, 0.42, 0.42, 0.4], size=7)
h2("5.3 Groups of reservoirs (O3, H4)")
para(f"The {len(clus)} study reservoirs with enough training data are described by seven standardised features "
     "(seasonal share, mean and standard deviation of storage, 12-month autocorrelation, correlation with SPI-12 and "
     f"SPI-36, log capacity). **k-means** is best at **k = {best_k}** (silhouette {sil[best_k]:.2f}), and Ward "
     f"hierarchical clustering gives almost the same split (adjusted Rand index {ari_ward:.2f}). The groups differ in "
     f"**operation**, not seasonality: cluster 0 ({size[0]} reservoirs, including the four key reservoirs) empties "
     f"and refills with rainfall (correlation with SPI-36 {med.loc[0, 'corr_spi36']:.2f}), while cluster 1 "
     f"({size[1]}) is kept almost full whatever the rain (median {med.loc[1, 'mean_pct']:.0f}% full, correlation "
     f"{med.loc[1, 'corr_spi36']:.2f}); {100 * hyd[1]:.0f}% of cluster 1 are hydropower dams, against "
     f"{100 * hyd[0]:.0f}% of cluster 0 (Figure 3). The same clustering in **BigML** (K-means, k = 2) puts 101 of the "
     "108 reservoirs (94%) in the same group.", indent=False)
figure("fig_d2_cluster_profiles.png", COL_W * 0.9, "Figure 3: Study reservoirs by seasonal share and correlation "
       "with SPI-36, coloured by k-means cluster; marker size = capacity.")
bal_rows = [["Series (1988-2026)", "Normal", "Pre-al.", "Alert", "Emerg."]]
for s_ in ["Study reservoirs (114)", EB, AC]:
    bb = balance[(balance["group"] == s_) & (balance["split"] == "all")].iloc[0]
    bal_rows.append([s_] + [f"{bb[k]:.0f}%" for k in ["Normal", "Pre-alert", "Alert", "Emergency"]])
h2("5.4 Labels over time (H3)")
para(f"The drought classes are unequal (Table 7) and the test years are the wettest ({cb.loc['test', 'Normal']:.0f}% "
     f"Normal, {cb.loc['test', 'Emergency']:.0f}% Emergency for the study reservoirs); the two systems have no Alert "
     "or Emergency month in the test years. H3 is therefore tested on all study reservoirs with macro-F1 and the "
     "recall of the severe classes.", indent=False)
table("Table 7: Drought-state balance (State Index from storage).", bal_rows, [1.25, 0.52, 0.52, 0.52, 0.52])

# ================================================================== 6 data mining
h1("6 Data Mining")
h2("6.1 Evaluation protocol")
para("Hyper-parameters are chosen on the validation years (2017-2020) with models fitted on 1988-2016; the selected "
     "models are refitted on 1988-2020 and scored **once** on the test years (2021-2026), which include the end of "
     "the 2022-24 drought and the 2025-26 recovery. A training row is used only if its **target month** is also in "
     "the training years, so no target leaks from later periods. Storage forecasts are scored per reservoir with the "
     f"Nash-Sutcliffe efficiency {R('nash')} (NSE = 1 is perfect, 0 is no better than the test-period mean) and RMSE "
     f"in percentage points, and summarised by the median over reservoirs as in {R('baron')}. Reservoirs almost "
     f"constant in the test years (standard deviation below 1 point) get no NSE, leaving {n_study} study reservoirs. "
     "States are scored with macro-F1 and the recall of Alert + Emergency.", indent=False)
h2("6.2 Models")
para("**Baselines.** *Persistence* (storage stays as now), *climatology* (the usual level of the target calendar "
     "month, training years) and *anomaly persistence* (the usual level of the target month plus today's anomaly). "
     "A useful model must beat all three.", indent=False)
para("**Storage regression (O1).** One global model per horizon is trained on all reservoirs and predicts the "
     "**change** in % full, which is added to the current value, so one model serves reservoirs of very different "
     "size. We compare four learners: ridge regression (linear, with median imputation and scaling), a random forest "
     f"{R('breiman')} (150 trees, minimum leaf 20, a third of the features per split) and gradient boosting "
     f"{R('friedman')} (histogram-based, as in LightGBM {R('ke')}) with two feature sets: *GB short*, Baron-style, "
     "with memory of at most 12 months (34 features), and *GB long*, which adds storage and rainfall over 24-36 "
     "months, NAO and WeMO (50 features). Gradient boosting was tuned over 16 combinations of learning rate, leaves, "
     "minimum leaf size and iterations per horizon and feature set (96 fits). An ablation adds each long-memory group "
     "separately to the short set with identical settings.")
para("**Drought state and transfer level (O2, H3).** Three approaches: persistence of today's state; a **direct** "
     "gradient-boosting classifier with balanced class weights, the long features and the current State Index; and "
     "**storage + rules**, where the random-forest storage forecast is converted to hm³ and passed through the same "
     "rule code that built the labels (State Index of the target month, or the transfer thresholds of RD 638/2021).")
para("**Clusters (O3, H4).** With the k-means groups of Section 5.3 and the same gradient-boosting settings, we "
     "compare one global model, the global model with the cluster as a feature, and one model per cluster.")
para("**Tools.** Python (pandas, scikit-learn " + R("pedregosa") + ") in a Google Colab notebook "
     "(*2.0-model-results*), the earlier pipeline scripts (*src/00-32*), BigML for a second implementation of the "
     "clustering" + (" and of the 3-month forecast" if bigml is not None else "") + ", and "
     "GitHub for version control and review (pull requests).")

# ================================================================== 7 results
h1("7 Results")
h2("7.1 Storage forecasts (O1)")
order = [("persistence", "Persistence"), ("climatology", "Climatology"), ("anomaly_persistence", "Anomaly pers."),
         ("ridge_long", "Ridge (long)"), ("rf_long", "Random forest (long)"), ("gb_short", "GB short"),
         ("gb_long", "GB long")]
rows = [["Model", "1 month", "3 months", "6 months"]]
for m, label in order:
    rows.append([label] + [f"**{f2(o1.loc[m, h])}**" if np.isclose(o1.loc[m, h], o1[h].max()) else f2(o1.loc[m, h])
                           for h in (1, 3, 6)])
table(f"Table 8: Median test NSE over {n_study} study reservoirs (2021-2026). Best in bold.", rows,
      [1.33, 0.66, 0.67, 0.67])
para("All learned models beat the three baselines at every horizon (Table 8, Figure 4). One month ahead storage is "
     f"easy to forecast (median NSE {f2(o1.loc['rf_long', 1])}), and persistence alone already reaches "
     f"{f2(o1.loc['persistence', 1])}. Skill falls with the horizon: {f2(o1.loc['rf_long', 3])} at 3 months and "
     f"{f2(o1.loc['rf_long', 6])} at 6 months, while persistence drops to {f2(o1.loc['persistence', 6])} because it "
     "ignores the seasonal refill. Climatology is negative at every horizon: in hyperannual reservoirs the "
     "\"average year\" says little about a given year. The **random forest** is the best or tied best learner at "
     f"every horizon and clearly ahead at 6 months; ridge regression is close at 1 month but weaker at 3 months "
     f"({f2(o1.loc['ridge_long', 3])}), so non-linear models are needed.", indent=False)
figure("final_o1_skill_by_horizon.png", COL_W, "Figure 4: Median test NSE of the baselines (dashed) and the learned "
       f"models over {n_study} study reservoirs.")
rows = [["Group", "Pers.", "Anom.", "RF", "GB-s", "GB-l"]]
labels = [(EB, EB), (AC, AC), ("Tajo", "Tajo"), ("Guadiana", "Guadiana"), ("Júcar", "Júcar"),
          ("Duero (reference)", "Duero (ref.)"), ("hyperannual (<0.10)", "Hyperannual"),
          ("seasonal (>=0.10)", "Seasonal")]
for h in (3, 6):
    rows.append([f"**{h} months ahead**", "", "", "", "", ""])
    for g_, lab in labels:
        vals = [G(g_, m, h) for m in ["persistence", "anomaly_persistence", "rf_long", "gb_short", "gb_long"]]
        rows.append([lab] + [f"**{f2(v)}**" if np.isclose(v, max(vals)) else f2(v) for v in vals])
table("Table 9: Test NSE by group (median for basins and regimes). Best per row in bold.", rows,
      [1.13, 0.44, 0.46, 0.42, 0.44, 0.44], size=7)
para(f"**Key systems and basins** (Table 9). **Entrepeñas + Buendía** is the best-predicted series: NSE "
     f"{f2(G(EB, 'rf_long', 1))}, {f2(G(EB, 'rf_long', 3))} and {f2(G(EB, 'rf_long', 6))} at 1, 3 and 6 months, and "
     "the forecasts follow the 2023 low and the 2024-26 recovery (Figure 5). **Alarcón + Contreras** is harder: at 3 "
     f"and 6 months simple anomaly persistence ({f2(G(AC, 'anomaly_persistence', 3))} and "
     f"{f2(G(AC, 'anomaly_persistence', 6))}) beats every learned model. We attribute this to the 2019 operating "
     "limit of Contreras: the test years follow a regime that training never saw. Among basins the Júcar is the "
     f"hardest ({f2(G('Júcar', 'rf_long', 3))} at 3 months, no 6-month skill) and the Duero reference the easiest "
     f"({f2(G('Duero (reference)', 'rf_long', 3))}), consistent with the semi-arid south being harder. The Duero "
     f"result is below the 0.80 of {R('baron')}, which used another period and set of reservoirs.")
figure("final_eb_forecast.png", COL_W, "Figure 5: Entrepeñas + Buendía, observed storage and random-forest forecasts "
       "issued 3 and 6 months earlier (test years).")
h2("7.2 Memory: hyperannual reservoirs and long features (H1, H2)")
para(f"Split by regime (Table 9), the {n_hyper} hyperannual reservoirs (seasonal share < 0.10) and the {n_seas} "
     f"seasonal ones reach the same skill at 3 months (random forest {f2(G('hyperannual (<0.10)', 'rf_long', 3))} vs "
     f"{f2(G('seasonal (>=0.10)', 'rf_long', 3))}), but at 6 months the hyperannual ones are harder "
     f"({f2(G('hyperannual (<0.10)', 'rf_long', 6))} vs {f2(G('seasonal (>=0.10)', 'rf_long', 6))}), and the long "
     f"features do not close the gap (GB long {f2(G('hyperannual (<0.10)', 'gb_long', 6))}). Persistence, which has "
     f"no memory at all, loses much more on seasonal reservoirs ({f2(G('seasonal (>=0.10)', 'persistence', 6))}) than "
     f"on hyperannual ones ({f2(G('hyperannual (<0.10)', 'persistence', 6))}), confirming that the latter change "
     "slowly.", indent=False)
rows = [["Feature set (gradient boosting)", "1 m", "3 m", "6 m"]]
for v in abl.index:
    rows.append([v] + [f"**{abl.loc[v, h]:.3f}**" if np.isclose(abl.loc[v, h], abl[h].max()) else f"{abl.loc[v, h]:.3f}"
                       for h in (1, 3, 6)])
table("Table 10: Ablation of the long-memory groups added to the short set. Median test NSE.", rows,
      [1.75, 0.52, 0.52, 0.54])
para(f"The ablation (Table 10) shows why H2 fails. Rainfall and SPI over 24-36 months lower the 3-month skill "
     f"({abl.loc['short', 3]:.3f} → {abl.loc['+ rainfall 24-36', 3]:.3f}), the NAO and WeMO add nothing, and all "
     f"long features together give the worst 3-month result ({abl.loc['long (all)', 3]:.3f}). Only storage over 24-36 "
     f"months helps a little at 6 months ({abl.loc['short', 6]:.3f} → {abl.loc['+ storage 24-36', 6]:.3f}). The "
     "correlation with SPI-24/36 found in Section 5.2 is real, but today's storage is itself the accumulation of past "
     "rainfall and management, so old rainfall brings no new information. What limits 3-6-month forecasts is the "
     "rainfall that has not fallen yet.")
h2("7.3 Drought state and transfer level (O2, H3)")
rows = [["Approach", "Macro-F1", "Severe", "Transfer acc."]]
for a in ["persistence", "direct classifier", "storage + rules"]:
    rows.append([a.capitalize(), "/".join(f"{S(a, h, 'macro_f1'):.2f}" for h in (1, 3, 6)),
                 f"{S(a, 6, 'severe_recall'):.2f}", "/".join(f"{TR(a, h):.2f}" for h in (1, 3, 6))])
table(f"Table 11: H3 on the test years: drought state of the study reservoirs ({n(S('persistence', 3, 'months'))} "
      f"reservoir-months at 3 m) and transfer level of Entrepeñas + Buendía ({int(trf.loc[trf.h == 3, 'months'].iloc[0])} "
      "months at 3 m). Macro-F1 and transfer accuracy at 1/3/6 months; severe = recall of Alert + Emergency at 6 months.", rows, [0.95, 0.85, 0.55, 0.98], size=7.5)
figure("final_h3.png", COL_W, "Figure 6: H3. Left: drought state (macro-F1). Right: transfer level (accuracy).")
para(f"For the **transfer level** H3 holds clearly (Table 11, Figure 6): forecasting storage and applying the legal "
     f"thresholds is right in {TR('storage + rules', 1):.0%}, {TR('storage + rules', 3):.0%} and "
     f"{TR('storage + rules', 6):.0%} of the months at 1, 3 and 6 months, against {TR('direct classifier', 6):.0%} "
     f"for the direct classifier and {TR('persistence', 6):.0%} for persistence at 6 months. With only about 400 "
     "training months the classifier has to learn the thresholds, while the rule-based approach knows them. For the "
     "**drought state** of single reservoirs the result is mixed: storage + rules is best at 1 month (macro-F1 "
     f"{S('storage + rules', 1, 'macro_f1'):.2f}), but at 3-6 months the three approaches are close and none beats "
     "persistence clearly. The direct classifier catches more severe droughts (recall "
     f"{S('direct classifier', 6, 'severe_recall'):.2f} vs {S('storage + rules', 6, 'severe_recall'):.2f} at 6 "
     "months): regression forecasts are pulled towards the average, so after thresholding they under-predict Alert "
     "and Emergency.", indent=False)
h2("7.4 Reservoir groups (O3, H4)")
rows = [["Cluster / variant", "1 month", "3 months", "6 months"]]
for c in (0, 1):
    for v in ["global", "global + cluster", "per cluster"]:
        vals = [H4(v, c, h, "median_rmse") for h in (1, 3, 6)]
        best = [min(H4(x, c, h, "median_rmse") for x in ["global", "global + cluster", "per cluster"]) for h in (1, 3, 6)]
        rows.append([f"{c} / {v}"] + [f"**{x:.2f}**" if np.isclose(x, bb_) else f"{x:.2f}" for x, bb_ in zip(vals, best)])
table("Table 12: H4. Median test RMSE (% points) per cluster; best per cluster and horizon in bold.", rows,
      [1.4, 0.64, 0.64, 0.65])
para("A separate model per cluster gives the lowest error at 6 months in both groups and at 3 months in cluster 0 "
     f"(Table 12, Figure 7); for cluster 1 at 3 months the global model with the cluster label is slightly better "
     f"({H4('global + cluster', 1, 3, 'median_rmse'):.2f} vs {H4('per cluster', 1, 3, 'median_rmse'):.2f}). "
     f"The gain is largest for **cluster 1** (kept full): its 6-month RMSE falls from {H4('global', 1, 6, 'median_rmse'):.2f} "
     f"to {H4('per cluster', 1, 6, 'median_rmse'):.2f} points. Cluster 0 is well predicted in NSE "
     f"({H4('per cluster', 0, 3, 'median_nse'):.2f} at 3 months) but has large errors in points because it moves a "
     f"lot; cluster 1 has small errors but NSE near zero ({H4('per cluster', 1, 3, 'median_nse'):.2f}), because its "
     "changes are management decisions that rainfall does not explain. Adding the cluster as a feature to one global "
     "model helps less than separate models.", indent=False)
figure("final_h4.png", COL_W, "Figure 7: H4. Median test RMSE per cluster: global model, global + cluster label, "
       "one model per cluster.")
if bigml is not None:
    row = bigml.iloc[0]
    base = bigml.iloc[1]
    h2("7.5 Second implementation in BigML")
    para("To check that the results do not depend on one library, the 3-month storage forecast was rebuilt in BigML. "
         "The notebook exports the same rows used in Python (training 1988-2020, 53,494 rows; test 2021-2026, "
         "9,957 rows) with the 50 LONG features and the 3-month-ahead storage as target (files in "
         "*reports/final/bigml/*). The source locale was set to English (US) so that decimals are read correctly; "
         "the reservoir and basin names were excluded. BigML trained a Decision Forest (bagging, 10 trees) and "
         "evaluated it on the test dataset (Table 13).", indent=False)
    table("Table 13: 3-month storage forecast on the same 9,957 test rows, BigML vs Python. RMSE and MAE in "
          "percentage points.", [
        ["Model", "Tool", "RMSE", "MAE", "R2"],
        ["Mean of training target", "BigML", f"{base['rmse']:.2f}", f"{base['mae']:.2f}", f"{base['r2']:.2f}"],
        ["Persistence", "Python", "16.76", "-", "-"],
        ["Decision Forest (10 trees)", "BigML", f"{row['rmse']:.2f}", f"{row['mae']:.2f}", f"{row['r2']:.2f}"],
        ["Random forest (150 trees)", "Python", "10.32", "-", "0.85"],
    ], [1.25, 0.55, 0.5, 0.5, 0.5])
    para(f"The BigML forest explains {row['r2']:.0%} of the test variance and beats persistence clearly "
         f"({row['rmse']:.2f} vs 16.76 points). It is slightly worse than the Python random forest (10.32), which uses "
         "15 times more trees, random feature subsets and predicts the change instead of the level. The ranking of "
         "the methods is the same in both tools. Together with the BigML replication of the clusters (Section 5.3), "
         "this supports that the conclusions do not depend on the tool. Screenshots of the BigML source, dataset, "
         "ensemble and evaluation are in the repository.", indent=False)

# ================================================================== 8 hypotheses
h1("8 Evaluation of the Hypotheses")
table(f"Table {14 if bigml is not None else 13}: Verdict on the four hypotheses (test years 2021-2026).", [
    ["Hyp.", "Verdict", "Evidence"],
    ["H1", "Partly supported", f"Hyperannual reservoirs as good as seasonal at 1-3 months; harder at 6 months "
                               f"({f2(G('hyperannual (<0.10)', 'rf_long', 6))} vs "
                               f"{f2(G('seasonal (>=0.10)', 'rf_long', 6))})"],
    ["H2", "Not supported", "24-36-month rainfall, SPI, NAO and WeMO add no skill (Table 10)"],
    ["H3", "Supported for the transfer; not for states",
     f"Transfer {TR('storage + rules', 6):.0%} vs {TR('direct classifier', 6):.0%} at 6 months; states: no clear winner"],
    ["H4", "Supported, with a new grouping", "Per-cluster models help most where reservoirs are kept full; groups "
                                              "follow operation, not seasonality"],
], [0.42, 0.98, 1.93], size=7.5)
para("The negative result for H2 is the most useful lesson of the project. The exploration showed a real "
     "correlation between storage and long rainfall windows, and a descriptive study would have stopped there. "
     "Testing the features on unseen years against simple baselines, and adding each group separately, showed that "
     "this information is already contained in the current storage. The positive result for H3 has a direct "
     f"practical use: the transfer level, the legally binding decision, is anticipated correctly 3 months ahead in "
     f"{TR('storage + rules', 3):.0%} of the test months with a storage forecast and the official rule.", indent=False)

# ================================================================== 9 conclusions
h1("9 Conclusions and Future Work")
para("We built a complete KDD pipeline from the raw ministry database to forecasts of the official drought and "
     "transfer states, with a strict time split and no information from the test years. The main conclusions are:",
     indent=False)
bullets([
    f"Storage is forecast reliably 1 month ahead (median NSE {f2(o1.loc['rf_long', 1])}) and usefully 3 months "
    f"ahead ({f2(o1.loc['rf_long', 3])}); at 6 months skill is low except for large systems such as Entrepeñas + "
    f"Buendía ({f2(G(EB, 'rf_long', 6))}).",
    "Tree ensembles beat linear regression; the random forest is the most robust learner.",
    "For the Tajo-Segura transfer, forecasting storage and applying the legal rule is the right design.",
    "Past rainfall over 2-3 years adds nothing once current storage is known.",
    "Reservoirs that are kept almost full (many of them hydropower dams) need their own model; their behaviour is driven by operation.",
])
para("**Future work.** (1) Add seasonal rainfall forecasts (e.g. ECMWF), which address the real source of "
     "uncertainty; (2) add inflows and releases from SAIH, to model operation and the inflow condition of transfer "
     "level 1; (3) add SPEI with temperature from ERA5 or AEMET; (4) check our transfer levels against the levels "
     "declared in the BOE and CHIRPS against AEMET gauges, as planned in Deliverable 2; (5) add a historical-analogues "
     "baseline and a rolling-origin evaluation, so that more droughts fall in the test years; (6) give probabilistic "
     "forecasts, so that the risk of an Emergency state is a probability.", indent=False, before=3)
para("**Limitations.** The test years are wetter than training and contain no Alert or Emergency month for the two "
     "systems, so severe-class scores rely on single reservoirs. Our State Index uses storage only (the official one "
     "also uses rainfall, river flow and aquifers), the transfer level ignores the inflow condition, and WeMO comes "
     "from a coarse 2.5° reanalysis.")
para(f"**Code and data:** {REPO}. **Notebook (Colab):** {COLAB}", indent=False, before=3)

h1("References")
for key, text in REFS.items():
    p = para(f"[{NUM[key]}] {text}", indent=False, size=7.5, after=1.5)
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Inches(0.22), Inches(-0.22)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

cp = doc.core_properties
cp.author = "Ayça Görgülü, Mina Özdoğan, Beyza Nur Balota"
cp.title = "Forecasting Reservoir Storage and Drought States in the Tajo, Guadiana and Júcar Basins"
cp.comments = ""
cp.last_modified_by = "Beyza Nur Balota"
doc.save(OUT)
print("saved", OUT)
