"""Shared data, figures and table rows for the paper, report and video."""
import os, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(ROOT, "deliverables", "_build")
FIG = os.path.join(B, "fig"); SHOTS = os.path.join(B, "shots")
os.makedirs(FIG, exist_ok=True)
J = lambda n: json.load(open(os.path.join(ROOT, "reports", n), encoding="utf-8"))
V1, V2, VA, RP = J("revision_results.json"), J("revision_results_v2.json"), J("value_added.json"), J("reduced_panel.json")
TESTS = json.load(open(os.path.join(B, "tests.json")))

NAMES = {"ptau217_pgml": "p-tau217", "ptau181_pgml": "p-tau181", "ttau_pgml": "Total tau", "vilip1_pgml": "VILIP-1",
         "gfap_pgml": "GFAP", "ab42_ab40_ratio": "Aβ42/40", "nfl_pgml": "NfL", "syt1_ngml": "SYT1"}
SHORT = {"Hybrid: Soft Voting (XGB+LR+SVM)": "Soft voting", "Hybrid: Stacking (XGB+LGBM+RF+SVM+MLP -> LR)": "Stacking",
         "Soft Voting (XGB+LR+SVM)": "Soft voting", "Stacking (XGB+LGBM+RF+SVM+MLP)": "Stacking"}
short = lambda n: SHORT.get(n, n)

def perf_rows(R):
    return [["Model", "Acc.", "Macro-F1", "AUC", "CV macro-F1"]] + [
        [short(n), f"{t['accuracy']:.3f}", f"{t['macro_f1']:.3f}", f"{t['roc_auc_ovr']:.3f}",
         f"{R['cv'][n]['macro_f1'][0]:.3f} ± {R['cv'][n]['macro_f1'][1]:.3f}"] for n, t in R["test"].items()]
VA_ROWS = [["Model", "Δ macro-F1", "95% boot. CI", "Wins", "p (corr.)"]] + [
    [short(n), f"{r['delta']:+.4f}", f"[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]", f"{r['wins']}/15", f"{r['p_corrected']:.3f}"]
    for n, r in VA["models"].items()]
NOISE_ROWS = [["Noise k", "LR", "RF", "XGBoost"]] + [
    [k] + [f"{v[m]['macro_f1']:.3f}" for m in ("Logistic Regression", "Random Forest", "XGBoost (tuned)")] for k, v in V1["noise"].items()]
RP_ROWS = [["Cohort / model", "35 markers", "5 markers", "Loss"]]
for d, tag in [("Dataset v1", "v1"), ("Dataset v2", "v2")]:
    for m, mm in [("XGBoost", "XGBoost"), ("Logistic Regression", "LR")]:
        a, b = RP[d][f"{m} | 35 markers"][0], RP[d][f"{m} | Top-5 markers"][0]
        RP_ROWS.append([f"{tag} {mm}", f"{a:.3f}", f"{b:.3f}", f"{a - b:.3f}"])

# ------------------------------------------------------------------ figures
NAVY, TEAL, ORANGE, GREY = "#1F3A5F", "#2a9d8f", "#e76f51", "#8d99ae"
plt.rcParams.update({"font.size": 8, "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300})
def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".png"), bbox_inches="tight", pad_inches=0.03); plt.close(fig)

def box(ax, x, y, w, h, text, fc="#eaf2f8", ec=NAVY, fs=8):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs)
def arrow(ax, a, b, text="", both=False, fs=7, dy=0.12):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<->" if both else "->", color="#333", lw=0.9))
    if text: ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy, text, ha="center", fontsize=fs, color="#333")
def canvas(w, h, W, H):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off"); return fig, ax

def make_figures():
    # pipeline
    fig, ax = canvas(3.45, 3.6, 10, 11)
    steps = ["Synthetic cohorts v1, v2\n(10,000 records each)", "Keep 35 blood markers\n(drop demographics, cognition)",
             "Stratified 80/20 split\nand 5-fold CV", "Seven baselines and\ntwo hybrid ensembles",
             "Significance, noise and\nseparation analyses", "SHAP and five-marker panel", "FastAPI web app, SQLite,\noptional LLM explanation"]
    for i, s in enumerate(steps):
        y = 10.3 - i * 1.6; box(ax, 5, y, 7.4, 1.05, s)
        if i: arrow(ax, (5, y + 1.07), (5, y + 0.55))
    save(fig, "pipeline")
    # confusion matrices
    fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.9))
    for ax, R, tag in [(axes[0], V1, "(a) v1"), (axes[1], V2, "(b) v2")]:
        cm = np.array(R["test"]["XGBoost (tuned)"]["cm"]); ax.imshow(cm, cmap="Blues")
        for i in range(3):
            for j in range(3):
                ax.text(j, i, cm[i, j], ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
        ax.set_xticks(range(3), ["CN", "MCI", "AD"]); ax.set_yticks(range(3), ["CN", "MCI", "AD"])
        ax.set_title(tag, fontsize=8); ax.set_xlabel("Predicted")
    axes[0].set_ylabel("True"); fig.tight_layout(); save(fig, "cm")
    # noise
    fig, ax = plt.subplots(figsize=(3.45, 2.2))
    ks = [float(k) for k in V1["noise"]]
    for m, c, mk, lab in [("Logistic Regression", NAVY, "o", "LR"), ("Random Forest", TEAL, "s", "RF"), ("XGBoost (tuned)", ORANGE, "^", "XGBoost")]:
        ax.plot(ks, [v[m]["macro_f1"] for v in V1["noise"].values()], marker=mk, color=c, label=lab, ms=3.5, lw=1.2)
    ax.set_xlabel("Added noise k (multiples of feature SD)"); ax.set_ylabel("Test macro-F1"); ax.legend(frameon=False); ax.grid(alpha=.3)
    save(fig, "noise")
    # value added
    fig, ax = plt.subplots(figsize=(3.45, 1.9))
    items = sorted(VA["models"].items(), key=lambda kv: kv[1]["delta"])
    for i, (n, r) in enumerate(items):
        ax.errorbar(r["delta"] * 100, i, xerr=[[(r["delta"] - r["ci95"][0]) * 100], [(r["ci95"][1] - r["delta"]) * 100]], fmt="o", color=NAVY, capsize=3, ms=4)
    ax.set_yticks(range(len(items)), [short(n) for n, _ in items]); ax.axvline(0, color="black", ls="--", lw=.8)
    ax.set_xlabel("Macro-F1 gain over XGBoost (points)\n95% bootstrap interval"); ax.grid(axis="x", alpha=.3); save(fig, "value")
    # sweep
    fig, ax = plt.subplots(figsize=(3.45, 2.3))
    S = V2["sweep"]; x = np.arange(len(S))
    for m, c, mk, lab in [("Logistic Regression", NAVY, "o", "LR"), ("XGBoost (tuned)", ORANGE, "^", "XGBoost"),
                          ("Hybrid: Stacking (XGB+LGBM+RF+SVM+MLP -> LR)", TEAL, "s", "Stacking")]:
        ax.plot(x, [r[m] for r in S], marker=mk, color=c, label=lab, ms=3.5, lw=1.2)
    ax.set_xticks(x, [f"K={r['effect_scale']}\nσ={r['severity_sd_scale']}" for r in S], fontsize=7)
    ax.set_ylabel("Test macro-F1"); ax.legend(frameon=False); ax.grid(alpha=.3); save(fig, "sweep")
    # reduced panel
    fig, ax = plt.subplots(figsize=(3.45, 2.0))
    x = np.arange(2); w = .36
    for i, (p, c) in enumerate([("35 markers", NAVY), ("Top-5 markers", TEAL)]):
        v = [RP[d][f"XGBoost | {p}"][0] for d in ("Dataset v1", "Dataset v2")]
        ax.bar(x + (i - .5) * w, v, w, color=c, label=p.replace("Top-5", "5"))
        for xx, a in zip(x + (i - .5) * w, v): ax.text(xx, a + .012, f"{a:.3f}", ha="center", fontsize=7)
    ax.set_xticks(x, ["Cohort v1", "Cohort v2"]); ax.set_ylim(0, 1.32); ax.set_ylabel("CV macro-F1"); ax.legend(frameon=False, ncol=2, loc="upper center")
    save(fig, "panel")
    design_figures()

def design_figures():
    fig, ax = canvas(6.5, 3.4, 13, 7)
    box(ax, 1.6, 4.5, 2.6, 1.4, "Web browser\nHTML / CSS / JS")
    box(ax, 6.2, 4.5, 3.2, 1.8, "FastAPI server\n(Uvicorn, Pydantic)\n/api/predict, /api/history,\n/api/metadata, /api/llm/*")
    box(ax, 11.2, 6, 3, 1.1, "XGBoost model\n(5 biomarkers, SHAP)")
    box(ax, 11.2, 4, 3, 1.1, "SQLite\npredictions.db")
    box(ax, 11.2, 1.8, 3, 1.1, "Google Gemini API\n(optional)", fc="#fdf0ea", ec=ORANGE)
    box(ax, 6.2, 1.2, 3.2, 1, "Metadata JSON\n(ranges, presets, quantiles)")
    arrow(ax, (2.95, 4.5), (4.55, 4.5), "HTTP/JSON", both=True)
    arrow(ax, (7.85, 5.1), (9.65, 5.9), "features", both=True, dy=.2)
    arrow(ax, (7.85, 4.3), (9.65, 4), "records", both=True)
    arrow(ax, (7.85, 3.7), (9.65, 2.1), "no names", both=True, dy=.2)
    arrow(ax, (6.2, 1.75), (6.2, 3.55))
    save(fig, "architecture")
    fig, ax = canvas(6.5, 3.2, 13, 6.5)
    box(ax, 1.3, 3.5, 2, 1, "Clinician")
    for x, y, t in [(5, 5.2, "1.0 Validate\ninput"), (5, 2.2, "4.0 Explain\n(LLM)"), (8.6, 5.2, "2.0 Predict and\nattribute"), (8.6, 2.2, "3.0 Store and\nretrieve")]:
        ax.add_patch(Ellipse((x, y), 2.7, 1.4, fc="#eaf2f8", ec=NAVY)); ax.text(x, y, t, ha="center", va="center")
    box(ax, 11.8, 5.2, 2, .9, "D1 Model"); box(ax, 11.8, 2.2, 2, .9, "D2 Records")
    arrow(ax, (1.9, 4.05), (3.8, 5.0), "values", dy=.2); arrow(ax, (6.4, 5.2), (7.2, 5.2))
    arrow(ax, (10.8, 5.2), (10.0, 5.2)); arrow(ax, (8.6, 4.45), (8.6, 2.95), "result", dy=0)
    arrow(ax, (10.0, 2.2), (10.75, 2.2), both=True); arrow(ax, (7.2, 2.2), (6.4, 2.2), "record")
    arrow(ax, (3.6, 2.4), (1.6, 2.95), "explanation", dy=-.45); ax.plot([8.6, 8.6, 1.0], [1.5, .6, .6], color="#333", lw=.9); arrow(ax, (1.0, .6), (1.0, 2.95)); ax.text(4.8, .75, "stage, probabilities, history", ha="center", fontsize=7)
    save(fig, "dfd")
    fig, ax = canvas(6.0, 3.6, 12, 7.4)
    for x, t in [(1.2, "Clinician"), (10.8, "LLM service")]:
        ax.add_patch(Ellipse((x, 5), .6, .6, fc="white", ec="black")); ax.plot([x, x], [4.7, 3.8], "k", lw=1)
        ax.plot([x - .45, x + .45], [4.4, 4.4], "k", lw=1); ax.plot([x, x - .4], [3.8, 3.1], "k", lw=1); ax.plot([x, x + .4], [3.8, 3.1], "k", lw=1)
        ax.text(x, 2.7, t, ha="center")
    cases = ["Enter biomarker values", "Load demo preset", "View prediction and SHAP", "Compare with database ranges",
             "Browse or delete records", "Request explanation / chat"]
    for i, c in enumerate(cases):
        y = 6.8 - i * 1.2; ax.add_patch(Ellipse((6, y), 4.6, .9, fc="#eaf2f8", ec=NAVY)); ax.text(6, y, c, ha="center", va="center")
        ax.plot([1.8, 3.7], [4.3, y], color="#555", lw=.7)
    ax.plot([8.3, 10.3], [.8, 4.3], color="#555", lw=.7); save(fig, "usecase")
    fig, ax = canvas(6.5, 3.4, 13, 7)
    xs = {"Browser": 1.5, "FastAPI": 5, "XGBoost": 8.5, "SQLite": 11.5}
    for n, x in xs.items():
        box(ax, x, 6.5, 2, .6, n); ax.plot([x, x], [.3, 6.2], ls="--", color=GREY, lw=.8)
    for i, (a, b, t) in enumerate([("Browser", "FastAPI", "POST /api/predict"), ("FastAPI", "XGBoost", "predict_proba"),
            ("XGBoost", "FastAPI", "probabilities"), ("FastAPI", "XGBoost", "pred_contribs"), ("XGBoost", "FastAPI", "SHAP values"),
            ("FastAPI", "SQLite", "INSERT record"), ("SQLite", "FastAPI", "record id"), ("FastAPI", "Browser", "JSON response")]):
        arrow(ax, (xs[a], 5.6 - i * .7), (xs[b], 5.6 - i * .7), t)
    save(fig, "sequence")

REFS = [
 'Alzheimer\'s Association, "2023 Alzheimer\'s disease facts and figures," Alzheimer\'s Dement., vol. 19, no. 4, pp. 1598-1695, 2023.',
 'C. R. Jack Jr. et al., "NIA-AA research framework: Toward a biological definition of Alzheimer\'s disease," Alzheimer\'s Dement., vol. 14, no. 4, pp. 535-562, 2018.',
 'R. C. Petersen, "Mild cognitive impairment as a diagnostic entity," J. Intern. Med., vol. 256, no. 3, pp. 183-194, 2004.',
 'C. R. Jack Jr. et al., "Hypothetical model of dynamic biomarkers of the Alzheimer\'s pathological cascade," Lancet Neurol., vol. 9, no. 1, pp. 119-128, 2010.',
 'O. Hansson, "Biomarkers for neurodegenerative diseases," Nat. Med., vol. 27, pp. 954-963, 2021.',
 'C. E. Teunissen et al., "Blood-based biomarkers for Alzheimer\'s disease: towards clinical implementation," Lancet Neurol., vol. 21, no. 1, pp. 66-77, 2022.',
 'T. K. Karikari et al., "Blood phosphorylated tau 181 as a biomarker for Alzheimer\'s disease: a diagnostic performance and prediction modelling study using data from four prospective cohorts," Lancet Neurol., vol. 19, no. 5, pp. 422-433, 2020.',
 'S. Janelidze et al., "Plasma P-tau181 in Alzheimer\'s disease: relationship to other biomarkers, differential diagnosis, neuropathology and longitudinal progression to Alzheimer\'s dementia," Nat. Med., vol. 26, pp. 379-386, 2020.',
 'S. Palmqvist et al., "Discriminative accuracy of plasma phospho-tau217 for Alzheimer disease vs other neurodegenerative disorders," JAMA, vol. 324, no. 8, pp. 772-781, 2020.',
 'T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining, 2016, pp. 785-794.',
 'G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in Adv. Neural Inf. Process. Syst., vol. 30, 2017.',
 'L. Breiman, "Random forests," Mach. Learn., vol. 45, pp. 5-32, 2001.',
 'C. Cortes and V. Vapnik, "Support-vector networks," Mach. Learn., vol. 20, pp. 273-297, 1995.',
 'D. H. Wolpert, "Stacked generalization," Neural Netw., vol. 5, no. 2, pp. 241-259, 1992.',
 'L. Grinsztajn, E. Oyallon, and G. Varoquaux, "Why do tree-based models still outperform deep learning on typical tabular data?" in Adv. Neural Inf. Process. Syst., vol. 35, 2022.',
 'C. Nadeau and Y. Bengio, "Inference for the generalization error," Mach. Learn., vol. 52, pp. 239-281, 2003.',
 'S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in Adv. Neural Inf. Process. Syst., vol. 30, 2017.',
 'S. M. Lundberg et al., "From local explanations to global understanding with explainable AI for trees," Nat. Mach. Intell., vol. 2, pp. 56-67, 2020.',
 'F. Pedregosa et al., "Scikit-learn: Machine learning in Python," J. Mach. Learn. Res., vol. 12, pp. 2825-2830, 2011.',
]
