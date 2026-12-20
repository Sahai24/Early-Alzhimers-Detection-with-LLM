"""IEEE conference format (A4) research paper."""
import os
from docx import Document
from docx.shared import Pt, Mm, Twips, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from common import *

make_figures()
d = Document()
sec = d.sections[0]
def page(s):
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.top_margin, s.bottom_margin = Mm(19), Mm(43)
    s.left_margin = s.right_margin = Mm(14.32)
def columns(s, n):
    c = s._sectPr.find(qn("w:cols"))
    if c is None:
        c = OxmlElement("w:cols"); s._sectPr.append(c)
    c.set(qn("w:num"), str(n)); c.set(qn("w:space"), "240" if n == 2 else "720")
page(sec); columns(sec, 1)

def style(name, size, align=AL.JUSTIFY, bold=False, italic=False, before=0, after=0, indent=None, caps=False, base=None):
    st = d.styles[name] if name in [s.name for s in d.styles] else d.styles.add_style(name, 1)
    if base: st.base_style = d.styles[base]
    f = st.font; f.name = "Times New Roman"; f.size = Pt(size); f.bold = bold; f.italic = italic; f.small_caps = caps
    f.color.rgb = RGBColor(0, 0, 0)
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(k), "Times New Roman")
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"): rf.attrib.pop(qn(k), None)
    p = st.paragraph_format; p.alignment = align; p.space_before = Pt(before); p.space_after = Pt(after)
    p.line_spacing = 1.0; p.first_line_indent = indent; p.widow_control = True
    return st
style("Normal", 10)
style("paper title", 24, AL.CENTER, after=6)
style("Author", 11, AL.CENTER)
style("Affiliation", 10, AL.CENTER)
style("Abstract", 9, bold=True, after=10, indent=Mm(4.8))
style("Keywords", 9, bold=True, italic=True, after=6, indent=Mm(4.8))
style("Heading 1", 10, AL.CENTER, before=8, after=4, caps=True)
style("Heading 2", 10, AL.LEFT, italic=True, before=6, after=3)
style("Body Text", 10, after=6, indent=Mm(5.08)).paragraph_format.line_spacing = 0.95
style("bullet list", 10, after=3, base="List Bullet").paragraph_format.left_indent = Mm(7.5)
style("table head", 8, AL.CENTER, caps=True, before=6, after=3)
style("table copy", 8, AL.CENTER)
style("figure caption", 8, AL.JUSTIFY, before=3, after=8)
style("figure", 10, AL.CENTER, before=4)
style("equation", 10, AL.CENTER, before=4, after=6)
style("references", 8, after=2).paragraph_format.left_indent = Mm(6.3)
d.styles["references"].paragraph_format.first_line_indent = Mm(-6.3)

P = lambda t="", s="Body Text": d.add_paragraph(t, style=s)
def rich(s, *parts):
    p = d.add_paragraph(style=s)
    for text, kw in parts:
        r = p.add_run(text)
        for k, v in kw.items(): setattr(r.font, k, v)
    return p
roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]
h1n = [0]; h2n = [0]; tn = [0]; fn = [0]; en = [0]
def H1(t, numbered=True):
    if numbered:
        t = f"{roman[h1n[0]]}. {t}"; h1n[0] += 1; h2n[0] = 0
    d.add_paragraph(t, style="Heading 1")
def H2(t):
    d.add_paragraph(f"{'ABCDEFGH'[h2n[0]]}. {t}", style="Heading 2"); h2n[0] += 1
def bullets(items):
    for i in items: P(i, "bullet list")
def figure(name, caption, width=86):
    fn[0] += 1
    p = P("", "figure"); p.add_run().add_picture(os.path.join(FIG, name + ".png") if not os.path.isabs(name) else name, width=Mm(width))
    p.paragraph_format.keep_with_next = True
    P(f"Fig. {fn[0]}.  {caption}", "figure caption")
def rules(table):
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000"); b.append(e)
    table._tbl.tblPr.append(b)
def table(caption, rows, widths):
    tn[0] += 1
    a = P(f"TABLE {roman[tn[0] - 1]}", "table head"); a.paragraph_format.keep_with_next = True
    c = P(caption, "table head"); c.paragraph_format.space_before = 0; c.paragraph_format.keep_with_next = True
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    rules(t)
    for i, row in enumerate(rows):
        trPr = t.rows[i]._tr.get_or_add_trPr(); trPr.append(OxmlElement("w:cantSplit"))
        for j, v in enumerate(row):
            cell = t.cell(i, j); cell.width = Mm(widths[j]); p = cell.paragraphs[0]; p.style = d.styles["table copy"]
            p.add_run(str(v)).bold = i == 0
            p.paragraph_format.keep_with_next = i < len(rows) - 1
    for j, g in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))): g.set(qn("w:w"), str(int(widths[j] * 56.7)))
    P("", "table copy")
def eq(text):
    en[0] += 1
    P(f"{text}        ({en[0]})", "equation")

# ---------------------------------------------------------------- front matter
P("Explainable Screening for Early Alzheimer’s Disease from Blood Biomarkers: A Benchmark of Gradient Boosting and Hybrid Ensembles on Synthetic Cohorts", "paper title")
P("Avanish Sahai", "Author")
rich("Affiliation", ("Master of Computer Applications", {"italic": True}))
rich("Affiliation", ("Dayananda Sagar University", {"italic": True}))
P("Bengaluru, India", "Affiliation")
P("", "Affiliation")
s2 = d.add_section(WD_SECTION.CONTINUOUS); page(s2); columns(s2, 2)

rich("Abstract", ("Abstract", {"italic": True}), ("—Blood-based biomarkers could make screening for Alzheimer’s disease (AD) cheaper and less invasive than PET imaging or lumbar puncture. We build a three-class pipeline (cognitively normal, mild cognitive impairment, AD) from 35 blood markers and study it on two synthetic cohorts of 10,000 records each, because access to real cohort data was not available. On the first, strongly separated cohort, a logistic regression (cross-validated macro-F1 0.997) matches tuned XGBoost (0.996). On a harder latent-severity cohort both fall to about 0.943; soft-voting and stacking ensembles add 0.35 and 0.22 macro-F1 points over XGBoost, and no difference is significant under a corrected resampled t-test. Noise and separation sweeps show that the attainable score is set by the simulator. A five-marker panel retains 0.976 macro-F1 on the first cohort but only 0.823 on the second. The five-marker model is deployed as a web application with SHAP explanations, database reference ranges and an optional large language model (LLM) layer that explains the prediction without altering it. The results describe simulated data and carry no clinical validity.", {}))
rich("Keywords", ("Keywords—Alzheimer’s disease, blood biomarkers, XGBoost, ensemble learning, explainable AI, SHAP, synthetic data, large language models", {}))

H1("Introduction")
P("Alzheimer’s disease is the most common cause of dementia [1]. Its amyloid and tau pathology can be defined biologically [2] and begins years before symptoms, so identifying people at the stage of mild cognitive impairment (MCI) [3] leaves more time for care planning and intervention [4]. PET imaging and cerebrospinal fluid analysis are accurate but expensive or invasive. High-sensitivity plasma assays now make blood a realistic first-line screen [5], [6].")
P("Machine-learning models that combine several blood markers are attractive, yet their reported accuracy is easy to overstate, especially when data are simulated. This paper asks three questions: (i) does a non-linear model improve on a linear one; (ii) do hybrid ensembles add value over a single tuned booster; and (iii) how much of the measured accuracy is produced by the data generator rather than the learner? The contributions are:")
bullets(["A blood-only, three-class benchmark of seven classifiers and two hybrid ensembles on two synthetic cohorts, the harder one produced by a documented generator.",
         "A paired, variance-corrected significance analysis of the gain over tuned XGBoost.",
         "Noise and class-separation sweeps, and the measured cost of a five-marker panel.",
         "A working explainable web application with an LLM layer restricted to explanation."])

H1("Related Work")
P("The dynamic-biomarker model of Jack et al. [4] proposes that amyloid and tau abnormalities precede neurodegeneration and cognitive decline. Plasma p-tau181 [7], [8] and p-tau217 [9] discriminate AD with high accuracy and are moving toward clinical use [6].")
P("For tabular data, boosted tree ensembles such as XGBoost [10] and LightGBM [11] are strong defaults and often outperform deep networks [15]. Random forests [12], support-vector machines [13] and stacked generalization [14] are common alternatives. Comparing such models by cross-validation requires care because fold scores are not independent [16]. SHAP [17] provides additive attributions for individual predictions, with an efficient exact algorithm for trees [18]. The present work does not claim a new learning algorithm; it applies these methods with explicit checks on what the results can support.")

H1("Data")
H2("Cohorts and Features")
P("Each cohort has 10,000 records. The model inputs are 35 blood markers: amyloid and tau, neurodegeneration and synaptic injury, inflammation, vascular and lipid, and metabolic and nutritional measures. Age, sex, education, body-mass index, APOE genotype, medical history, lifestyle and cognitive test scores are excluded, the last to avoid label leakage. There are no missing values.")
table("Cohort Composition", [["Cohort", "CN", "MCI", "AD", "Role"], ["v1", "4,582", "3,005", "2,413", "Separated"], ["v2", "4,548", "3,021", "2,431", "Overlapping"]], [14, 14, 14, 14, 24])
P("Cohort v1 is strongly separated (Cohen’s d up to 2.2 between neighbouring stages). Its generating code predates the released scripts and is not included, so v1 should be treated as a fixed data file.")
H2("Latent-Severity Generator (v2)")
P("A diagnosis is drawn with priors 0.46, 0.30 and 0.24 for CN, MCI and AD. A latent severity s in [0, 1] is then drawn from a clipped normal distribution with class means 0.15, 0.50 and 0.85 and overlapping spread. The mean shift of marker i, in CN standard deviations, is")
eq("Δᵢ(s) = K · dᵢ · gᵢ(s)")
P("where dᵢ is the AD-versus-CN effect size, K a global separation factor and gᵢ a sigmoid whose midpoint is early for amyloid and p-tau and later for neurofilament light (NfL) and glial fibrillary acidic protein (GFAP). Block-correlated noise and small age and APOE-ε4 effects are added, values are mapped to normal or log-normal scales and clipped to fixed limits, and the Aβ42/Aβ40 ratio is computed. The reported v2 cohort uses K = 1 and a severity-spread factor of 0.5.")

H1("Methods")
figure("pipeline", "Experimental and deployment pipeline.", 74)
H2("Models and Protocol")
P("The baselines are logistic regression (LR), decision tree, random forest, radial-basis SVM, gradient boosting [19], LightGBM and tuned XGBoost. Two hybrids are evaluated on v2: soft voting over XGBoost, LR and SVM, and stacking of XGBoost, LightGBM, random forest, SVM and a multilayer perceptron with an LR meta-learner. Standardisation is fitted inside each pipeline. Each cohort is split 80/20 with stratification (seed 42); 5-fold cross-validation is also run on the full cohort.")
P("XGBoost is tuned by grid search with 5-fold macro-F1. On v1 the selected depth, learning rate and tree count are 3, 0.2 and 200; on v2 they are 2, 0.1 and 400, with subsample 0.8, column sample 0.8 and L2 penalty 5. Tuning uses only the training split; the full-cohort cross-validation reuses those settings and may therefore be slightly optimistic.")
H2("Metrics and Significance")
P("The primary metric is macro-F1 over the C = 3 classes, where Pc and Rc are the precision and recall of class c:")
eq("F1macro = (1/C) Σc 2 Pc Rc / (Pc + Rc)")
P("Accuracy, one-versus-rest ROC-AUC and MCI recall are also reported. The gain of a model over XGBoost is tested on J = 15 paired folds (5-fold, three repeats) using the corrected resampled t statistic [16]:")
eq("t = d̄ / √[(1/J + n₂/n₁) σ̂²]")
P("where d̄ and σ̂² are the mean and variance of the fold differences and n₂/n₁ = 1/4 is the test-to-training ratio. A bootstrap interval over folds is shown for context only, since it ignores the dependence between folds.")

H1("Results")
H2("Separated Cohort (v1)")
table("Performance on Cohort v1", perf_rows(V1), [30, 11, 14, 11, 21])
P("All models except the decision tree exceed 0.994 cross-validated macro-F1. LR and SVM equal or exceed XGBoost, which indicates that the classes are close to linearly separable.")
H2("Overlapping Cohort (v2)")
table("Performance on Cohort v2", perf_rows(V2), [30, 11, 14, 11, 21])
P("Overlapping severity lowers XGBoost to 0.943 cross-validated macro-F1 (Table III). On the held-out set, MCI recall (0.904) is below CN (0.969) and AD (0.942) recall, and all XGBoost errors are between neighbouring stages (Fig. 2). MCI is the early-detection target, so this is the weakness that matters most.")
figure("cm", "XGBoost confusion matrices on the held-out 2,000 records.")
H2("Value Added by Hybrid Ensembles")
table("Paired Gain Over Tuned XGBoost (v2)", VA_ROWS, [23, 16, 26, 12, 11])
figure("value", "Gain over tuned XGBoost with bootstrap intervals. No model is significant under the corrected test.")
P("Soft voting wins 14 of 15 folds but gains only 0.35 points, with corrected p = 0.073. The bootstrap intervals of three models exclude zero while the corrected test does not reject, which shows how much the choice of test matters. We find no reliable evidence that hybrid ensembles add practical value here.")
H2("Sensitivity to Noise and to the Generator")
P("Gaussian noise with standard deviation k times that of each feature was added to the v1 training and test data. All models degrade together (Fig. 4). XGBoost trails LR for k up to 3 and is marginally ahead only at k = 5, where all models are poor.")
figure("noise", "Test macro-F1 under added noise, cohort v1.")
P("Changing only the v2 separation parameters moves XGBoost test macro-F1 from 0.732 to 0.966 while LR stays slightly ahead of it at every setting (Fig. 5). The absolute score is therefore a property of the simulation.")
figure("sweep", "Effect of generator separation: K is the effect scale and σ the severity-spread factor.")
H2("Feature Importance")
P("Share of total gain on v1 is led by p-tau217 (42.7%), p-tau181 (31.0%), total tau (5.6%), visinin-like protein 1 (VILIP-1, 4.1%) and GFAP (2.8%). On v2 the Aβ42/Aβ40 ratio leads (28.7%), followed by p-tau217 (8.4%), NfL (8.3%), p-tau181 (8.3%) and VILIP-1 (7.3%). Fig. 6 shows the per-record SHAP values for the MCI class on v1. Because rankings change with the generator, they must not be read as biological findings.")
figure(os.path.join(ROOT, "reports", "figures", "shap_MCI.png"), "SHAP summary for the MCI class, cohort v1 (1,000 test records).", 78)
H2("Five-Marker Panel")
P("A short panel is cheaper to measure. The five markers with the highest v1 gain (p-tau217, p-tau181, total tau, VILIP-1, GFAP) were evaluated on both cohorts (Table V).")
table("Cross-Validated Macro-F1: Full Versus Five-Marker Panel", RP_ROWS, [34, 19, 19, 14])
P("The loss is 2 points on v1 but 12 on v2, where the amyloid ratio and synaptic markers carry much of the signal. The ranking was derived from the v1 training split and then evaluated by cross-validation on all v1 records, so the v1 figure carries a mild selection bias. On the v2 held-out set the five-marker model recalls only about 71% of MCI records.")

H1("System Implementation")
P("The deployed model is an XGBoost classifier retrained on all v1 records using the five markers; its held-out macro-F1 before the final refit was 0.975. A FastAPI service validates each request, returns class probabilities and tree-SHAP contributions, and stores the record in SQLite. The browser interface shows the predicted stage, the largest positive and negative contributions, and where each value lies relative to the CN, MCI and AD distributions of the database (Fig. 7).")
figure(os.path.join(SHOTS, "03_result.png"), "Web application showing a prediction for a demonstration record.")
P("An optional layer sends the saved result to a Gemini model to draft a clinician-oriented or plain-language explanation and to answer follow-up questions. The request contains age, the prediction, probabilities and marker values, and omits the patient name. The system prompt forbids diagnosis and contradiction of the classifier. These are instructions to the LLM, not guarantees; its text was not evaluated for factual accuracy in this study. The LLM cannot write to the prediction record.")

H1("Discussion and Limitations")
P("The answers to the three questions are negative or cautionary: non-linearity is not needed on these data, hybrids add less than half a point without statistical support, and accuracy is governed by the simulator. The practical choice would be the simplest adequate model. XGBoost is retained in the application for its exact tree-SHAP attributions, not for higher accuracy. The limitations are:")
bullets(["All data are synthetic. No result estimates performance in patients.",
         "The v1 generator is not part of the released code.",
         "No probability calibration, external validation or subgroup fairness analysis was done; displayed probabilities near 100% reflect the separation of v1.",
         "The five-marker panel was chosen on the easier cohort.",
         "The application does not reject physiologically implausible values on the server side.",
         "Library versions can shift individual scores by up to about 0.5 points."])

H1("Conclusion")
P("We presented an explainable blood-biomarker screening prototype and a benchmark designed to limit over-interpretation. On synthetic cohorts, linear models matched tuned gradient boosting, hybrid ensembles gave no significant gain, and reported accuracy followed the generator settings. Future work is validation on real cohorts with calibrated probabilities, re-selection of the reduced panel, longitudinal markers and an evaluation of the LLM explanations by clinicians.")
H1("References", numbered=False)
for i, r in enumerate(REFS, 1): P(f"[{i}]\t{r}", "references")
last = d.add_section(WD_SECTION.CONTINUOUS); page(last); columns(last, 2)   # balances final columns
d.core_properties.author = "Avanish Sahai"; d.core_properties.title = "Explainable Screening for Early Alzheimer's Disease from Blood Biomarkers"
d.save(os.path.join(ROOT, "deliverables", "Research_Paper_IEEE.docx"))
print("paper ok")
