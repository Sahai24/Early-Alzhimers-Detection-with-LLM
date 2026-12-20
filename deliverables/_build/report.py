"""College project report (A4, Times New Roman, chapters)."""
import os
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from common import *

make_figures()
d = Document()
s = d.sections[0]
s.page_width, s.page_height = Mm(210), Mm(297)
s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Mm(32), Mm(25), Mm(25), Mm(25)

def setup(name, size, bold=False, align=None, before=0, after=6, spacing=None, italic=False):
    st = d.styles[name]; f = st.font; f.name = "Times New Roman"; f.size = Pt(size); f.bold = bold; f.italic = italic
    f.color.rgb = RGBColor(0, 0, 0)
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(k), "Times New Roman")
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"): rf.attrib.pop(qn(k), None)
    p = st.paragraph_format; p.space_before = Pt(before); p.space_after = Pt(after)
    if align is not None: p.alignment = align
    if spacing: p.line_spacing = spacing
setup("Normal", 12, spacing=1.5, align=AL.JUSTIFY)
setup("Heading 1", 16, True, AL.CENTER, 0, 18)
setup("Heading 2", 14, True, AL.LEFT, 12, 6)
setup("Heading 3", 12, True, AL.LEFT, 8, 4)
setup("Caption", 10, True, AL.CENTER, 4, 10)
setup("List Bullet", 12, spacing=1.5)

def P(t="", align=None, bold=False, size=None, italic=False, style=None, after=None, before=None):
    p = d.add_paragraph(style=style)
    if t:
        r = p.add_run(t); r.bold = bold or None; r.italic = italic or None
        if size: r.font.size = Pt(size)
    if align is not None: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if before is not None: p.paragraph_format.space_before = Pt(before)
    return p
C = lambda t, **k: P(t, AL.CENTER, **k)
def brk(): d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
def bullets(items):
    for i in items: d.add_paragraph(i, style="List Bullet")
def field(p, instr, placeholder=""):
    r = p.add_run()._r
    for kind, txt in (("begin", None), (None, instr), ("separate", None), ("t", placeholder), ("end", None)):
        if kind in ("begin", "separate", "end"):
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind)
        elif kind == "t":
            e = OxmlElement("w:t"); e.text = txt
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r.append(e)
def seq_caption(kind, chapter_text):
    p = d.add_paragraph(style="Caption"); p.add_run(f"{kind} "); field(p, f"SEQ {kind} \\* ARABIC", "0"); p.add_run(f": {chapter_text}")
    return p
def figure(path, caption, width=150):
    if not os.path.isabs(path): path = os.path.join(FIG, path + ".png")
    p = P(align=AL.CENTER, after=0); p.add_run().add_picture(path, width=Mm(width)); p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.0
    seq_caption("Figure", caption)
def table(caption, rows, widths, size=10):
    c = seq_caption("Table", caption); c.paragraph_format.keep_with_next = True
    t = d.add_table(rows=len(rows), cols=len(rows[0]), style="Table Grid"); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, row in enumerate(rows):
        trPr = t.rows[i]._tr.get_or_add_trPr(); trPr.append(OxmlElement("w:cantSplit"))
        if i == 0: trPr.append(OxmlElement("w:tblHeader"))
        for j, v in enumerate(row):
            cell = t.cell(i, j); cell.width = Mm(widths[j]); p = cell.paragraphs[0]
            p.alignment = AL.LEFT; p.paragraph_format.space_after = 0; p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(v)); r.font.size = Pt(size); r.bold = i == 0 or None
            p.paragraph_format.keep_with_next = i < len(rows) - 1
    for j, g in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))): g.set(qn("w:w"), str(int(widths[j] * 56.7)))
    P(after=2)
def code(text):
    for line in text.strip("\n").split("\n"):
        p = P(after=0, align=AL.LEFT); p.paragraph_format.line_spacing = 1.0
        r = p.add_run(line or " "); r.font.name = "Consolas"; r.font.size = Pt(9)
    P(after=2)
def source(path, start, end):
    lines = open(os.path.join(ROOT, path), encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(lines) if start in l)
    b = next(i for i in range(a, len(lines)) if end in lines[i])
    code("\n".join(lines[a:b + 1]))
TITLE = "Early Detection of Alzheimer’s Disease from Blood Biomarkers Using Explainable Machine Learning with an LLM Explanation Layer"
def chapter(n, name):
    d.add_paragraph(f"CHAPTER {n}: {name.upper()}", style="Heading 1").paragraph_format.page_break_before = True
def front(name, toc=True):
    p = d.add_paragraph(name.upper(), style="Heading 1" if toc else None)
    p.paragraph_format.page_break_before = True
    if not toc:
        p.alignment = AL.CENTER; p.runs[0].bold = True; p.runs[0].font.size = Pt(16)

# ------------------------------------------------------------- cover
C("A PROJECT REPORT ON", bold=True, size=14, before=20)
C(TITLE.upper(), bold=True, size=18, before=20, after=30)
C("Submitted in partial fulfilment of the requirements for the degree of")
C("MASTER OF COMPUTER APPLICATIONS", bold=True, after=30)
C("Submitted by"); C("AVANISH SAHAI", bold=True, size=14, after=0); C("USN: SCA25MCA092", after=30)
C("Under the guidance of"); C("______________________________", before=18, after=0); C("(Name and designation of guide)", italic=True, size=10, after=50)
C("DAYANANDA SAGAR UNIVERSITY", bold=True, size=14, after=0); C("Bengaluru, India", after=0); C("Academic Year 2026-2027")

front("Certificate", False)
P(f"This is to certify that the project report entitled “{TITLE}” is a record of work carried out by Avanish Sahai (USN SCA25MCA092) in partial fulfilment of the requirements for the degree of Master of Computer Applications of Dayananda Sagar University during the academic year 2026-2027.", before=18, after=80)
table_cells = d.add_table(rows=1, cols=3)
for cell, t in zip(table_cells.rows[0].cells, ["Project Guide", "Head of Department", "Dean / Principal"]):
    cell.text = "_______________\n" + t; cell.paragraphs[0].alignment = AL.CENTER
P("External Examiners", bold=True, before=60)
P("1. Name: ______________________     Signature: ______________", before=24)
P("2. Name: ______________________     Signature: ______________", before=24)

front("Declaration", False)
P(f"I declare that the project report entitled “{TITLE}” is my own work, carried out as part of the Master of Computer Applications programme at Dayananda Sagar University. It has not been submitted for any other degree or diploma, and the sources used are listed in the references. All data used in the project are synthetic.", before=18, after=90)
P("Place: ______________", align=AL.LEFT); P("Date:  ______________", align=AL.LEFT)
P("Signature: ______________\nAvanish Sahai (SCA25MCA092)", align=AL.RIGHT, before=30)

front("Acknowledgement", False)
P("I thank my project guide for direction and feedback during this work, and the Head of Department and faculty of the Master of Computer Applications programme at Dayananda Sagar University for the facilities and support provided. I also thank the maintainers of the open-source libraries on which this project is built, including XGBoost, scikit-learn, SHAP and FastAPI, and my family and friends for their encouragement.", before=18)
P("Avanish Sahai", align=AL.RIGHT, before=30)

front("Abstract", False)
P("Alzheimer’s disease is often identified only after substantial and irreversible damage. Blood biomarkers offer a low-cost, minimally invasive first screen. This project builds a three-class classifier that separates cognitively normal (CN), mild cognitive impairment (MCI) and Alzheimer’s disease (AD) records using blood markers only, and delivers it as an explainable web application.")
P("Because real patient cohorts were not available, two synthetic datasets of 10,000 records each were used. Seven classifiers were compared on both, and two hybrid ensembles on the harder second dataset. On the first dataset, logistic regression (0.997 cross-validated macro-F1) matched tuned XGBoost (0.996). On the second, XGBoost reached 0.943 and the best hybrid 0.946, a difference that is not statistically significant. The deployed application uses a five-marker XGBoost model, explains each prediction with SHAP values, places the patient’s values against reference distributions, stores records in SQLite and can generate a plain-language explanation with a large language model (LLM) that cannot change the prediction.")
P("Keywords: Alzheimer’s disease, blood biomarkers, XGBoost, SHAP, FastAPI, large language models, synthetic data.", italic=True)
P("This system is a research prototype trained on synthetic data. It is not a medical device and must not be used for diagnosis.", bold=True)

front("Table of Contents", False); field(P(), 'TOC \\o "1-2" \\h \\z \\u', "Update field to build the table of contents.")
front("List of Figures", False); field(P(), 'TOC \\h \\z \\c "Figure"', "Update field.")
front("List of Tables", False); field(P(), 'TOC \\h \\z \\c "Table"', "Update field.")
front("List of Abbreviations", False)
ab = [("AD", "Alzheimer’s disease"), ("API", "Application programming interface"), ("AUC", "Area under the ROC curve"), ("CN", "Cognitively normal"),
      ("CV", "Cross-validation"), ("GFAP", "Glial fibrillary acidic protein"), ("LLM", "Large language model"), ("LR", "Logistic regression"),
      ("MCI", "Mild cognitive impairment"), ("NfL", "Neurofilament light"), ("p-tau", "Phosphorylated tau"), ("RF", "Random forest"),
      ("SHAP", "SHapley Additive exPlanations"), ("SVM", "Support-vector machine"), ("VILIP-1", "Visinin-like protein 1"), ("XAI", "Explainable artificial intelligence")]
for a, b in ab: P(f"{a}\t{b}", align=AL.LEFT, after=0).paragraph_format.tab_stops.add_tab_stop(Mm(30))

# ------------------------------------------------------------- chapters
chapter(1, "Introduction")
d.add_heading("1.1 Background", 2)
P("Alzheimer’s disease (AD) is the most common cause of dementia [1]. Amyloid plaques and tau tangles begin to accumulate years before symptoms appear [2], [4]. Mild cognitive impairment (MCI) is an intermediate stage [3] in which a person has measurable decline but retains most daily function. Identifying this stage gives patients and families more time to plan and to seek care.")
P("Amyloid and tau PET scans and cerebrospinal fluid tests are informative but expensive or invasive. Recent high-sensitivity assays measure amyloid and phosphorylated tau in blood [5]–[9], which makes a blood-based first screen worth studying.")
d.add_heading("1.2 Problem Statement", 2)
P("Given a set of blood biomarker values, classify a record as CN, MCI or AD, explain the reasons for the classification in a form a clinician can inspect, and measure honestly how far the result can be trusted.")
d.add_heading("1.3 Objectives", 2)
bullets(["Prepare a blood-biomarker dataset suitable for three-class classification.",
         "Train and tune an XGBoost classifier and compare it with classical baselines and hybrid ensembles.",
         "Test whether any observed improvement is statistically meaningful.",
         "Explain every prediction with SHAP values and database reference ranges.",
         "Build a web application with a prediction registry and an optional LLM explanation."])
d.add_heading("1.4 Scope", 2)
P("The project covers data preparation, model development, evaluation and a locally hosted prototype. It does not cover clinical validation, regulatory approval, hospital-system integration or user authentication.")
d.add_heading("1.5 Organisation of the Report", 2)
P("Chapter 2 reviews related work. Chapter 3 states the requirements and Chapter 4 the design. Chapter 5 describes data and method, Chapter 6 implementation, Chapter 7 testing, Chapter 8 results and Chapter 9 the conclusion.")

chapter(2, "Literature Survey")
P("The dynamic-biomarker model [4] orders the pathological changes of AD: amyloid first, then tau, neurodegeneration and cognitive decline. The NIA-AA framework [2] defines the disease biologically. Plasma p-tau181 [7], [8] and p-tau217 [9] have shown high discriminative accuracy, and work toward clinical use is under way [6].")
table("Summary of methods drawn from the literature", [["Ref.", "Work", "Use in this project"],
    ["[10]", "XGBoost, scalable gradient boosting", "Main classifier"], ["[11]", "LightGBM", "Baseline and stacking member"],
    ["[12], [13]", "Random forests; support-vector machines", "Baselines"], ["[14]", "Stacked generalization", "Hybrid ensemble"],
    ["[15]", "Tree models on tabular data", "Motivation for boosting"], ["[16]", "Corrected resampled t-test", "Significance testing"],
    ["[17], [18]", "SHAP and tree explanations", "Per-prediction explanation"]], [22, 70, 55])
d.add_heading("2.1 Gap Addressed", 2)
P("Studies on simulated or small datasets often report very high accuracy without asking how much of it comes from the data itself. This project adds noise and class-separation experiments and a corrected significance test so that such claims can be checked.")

chapter(3, "Requirements Analysis")
d.add_heading("3.1 Existing and Proposed System", 2)
P("The established route to a biological diagnosis relies on PET imaging or lumbar puncture, which limits how many people can be screened. The proposed system is a software prototype that takes five blood-marker values, returns a stage estimate with an explanation, and keeps a record. It is meant to illustrate a screening aid, not to replace any diagnostic test.")
d.add_heading("3.2 Functional Requirements", 2)
table("Functional requirements", [["ID", "Requirement"], ["FR1", "Accept patient name, age and five biomarker values."], ["FR2", "Load demonstration presets for CN, MCI and AD."],
    ["FR3", "Predict the stage and show the probability of each class."], ["FR4", "Show SHAP contributions for each class."], ["FR5", "Show each value against group ranges and percentiles."],
    ["FR6", "Store, list, reload and delete prediction records."], ["FR7", "Generate an explanation and answer follow-up questions with an LLM (optional)."]], [20, 130])
d.add_heading("3.3 Non-Functional Requirements", 2)
bullets(["Explainability: every prediction carries its feature contributions.", "Privacy: the patient name is never sent to the LLM service.",
         "Portability: runs locally with Python or in Docker.", "Graceful degradation: the diagnostic tool works without an LLM key."])
d.add_heading("3.4 Hardware and Software Requirements", 2)
table("Hardware and software requirements", [["Item", "Requirement"], ["Processor / memory", "Any modern dual-core CPU, 4 GB RAM or more; no GPU needed"],
    ["Operating system", "Windows, Linux or macOS"], ["Language", "Python 3"], ["Back end", "FastAPI, Uvicorn, Pydantic, SQLite"],
    ["Machine learning", "XGBoost, scikit-learn, LightGBM, SHAP, pandas, NumPy"], ["Front end", "HTML, CSS, JavaScript; a current web browser"],
    ["Optional", "Google Gemini API key; Docker"]], [45, 105])
d.add_heading("3.5 Feasibility", 2)
P("Technically, all components are mature open-source libraries. Economically, the local application has no licence cost; only the optional LLM calls use an external service. Operationally, the single-page interface needs no special training, although its output requires clinical interpretation.")

chapter(4, "System Design")
d.add_heading("4.1 Architecture", 2)
P("The browser talks to one FastAPI service. The service loads the XGBoost model and a metadata file at start-up, writes records to SQLite, and calls the LLM only on request.")
figure("architecture", "System architecture")
d.add_heading("4.2 Data Flow", 2)
figure("dfd", "Level-1 data flow diagram")
d.add_heading("4.3 Use Cases", 2)
figure("usecase", "Use-case diagram", 140)
d.add_heading("4.4 Prediction Sequence", 2)
figure("sequence", "Sequence diagram for one prediction")
d.add_heading("4.5 Database Design", 2)
table("Schema of the records table", [["Column", "Type", "Description"], ["id", "INTEGER, primary key", "Record number"], ["timestamp", "TEXT", "Time of prediction"],
    ["patient_name", "TEXT", "Name or identifier"], ["patient_age", "INTEGER", "Age, 18 to 120"], ["predicted_class", "TEXT", "CN, MCI or AD"],
    ["probability_cn / mci / ad", "REAL", "Class probabilities"], ["biomarkers_input", "TEXT (JSON)", "Submitted values"], ["contributions", "TEXT (JSON)", "SHAP values per class"]], [50, 40, 60])
d.add_heading("4.6 API Design", 2)
table("REST endpoints", [["Method and path", "Purpose"], ["GET /api/metadata", "Marker names, units, ranges, presets, reference distributions"],
    ["POST /api/predict", "Validate, predict, explain and store"], ["GET /api/history", "List records"], ["DELETE /api/history/{id}", "Delete a record"],
    ["POST /api/llm/report", "Explanation of a stored record"], ["POST /api/llm/chat", "Follow-up questions about a record"], ["GET /llm", "Explanation page"]], [55, 95])

chapter(5, "Data and Methodology")
d.add_heading("5.1 Datasets", 2)
table("Cohort composition", [["Cohort", "CN", "MCI", "AD", "Character"], ["v1", "4,582", "3,005", "2,413", "Strongly separated"], ["v2", "4,548", "3,021", "2,431", "Overlapping, harder"]], [20, 25, 25, 25, 55])
P("The model inputs are 35 blood markers. Age, sex, education, body-mass index, APOE genotype, medical history, lifestyle and cognitive scores are excluded. Neither cohort has missing values. Dataset v1 was produced by an earlier generator that is not part of the released scripts; it is used as a fixed file.")
d.add_heading("5.2 Synthetic Generator (v2)", 2)
P("Each record receives a diagnosis from priors 0.46, 0.30 and 0.24, then a latent severity between 0 and 1 drawn from overlapping class distributions centred at 0.15, 0.50 and 0.85. Each marker shifts by K × d × g(s) standard deviations, where d is the marker’s effect size and g a sigmoid that turns on early for amyloid and p-tau and later for NfL and GFAP. Correlated noise and small age and APOE-ε4 effects are added and the values are clipped to fixed limits.")
d.add_heading("5.3 Pipeline", 2)
figure("pipeline", "Model development pipeline", 105)
d.add_heading("5.4 Models and Tuning", 2)
P("Seven classifiers were compared: logistic regression, decision tree, random forest, RBF-SVM, gradient boosting [19], LightGBM and tuned XGBoost. On v2 two hybrids were added: soft voting (XGBoost, LR, SVM) and stacking (XGBoost, LightGBM, random forest, SVM and a neural network under a logistic-regression meta-learner). XGBoost was tuned by grid search on macro-F1. Scaling is done inside each pipeline, so test folds do not influence it.")
d.add_heading("5.5 Evaluation", 2)
P("An 80/20 stratified split with seed 42 and 5-fold stratified cross-validation were used. Metrics are accuracy, macro-F1, one-versus-rest ROC-AUC, per-class recall and confusion matrices. Gains over XGBoost were tested on 15 paired folds with the Nadeau–Bengio corrected t-test [16].")
d.add_heading("5.6 Explainability", 2)
P("SHAP [17], [18] splits a model’s score for a class into one contribution per marker plus a base value. A positive contribution pushes the record toward that class and a negative one pushes it away. The application obtains these values directly from XGBoost.")

chapter(6, "Implementation")
d.add_heading("6.1 Project Structure", 2)
table("Modules", [["Path", "Contents"], ["app/server.py", "FastAPI application: prediction, history, metadata"], ["app/server_llm.py", "LLM report and chat endpoints"],
    ["app/frontend/", "Diagnostic and explanation pages"], ["models/", "XGBoost model and biomarker metadata"], ["data/", "Synthetic datasets and record database"],
    ["scripts/", "Generator, evaluation and analysis scripts"], ["notebooks/", "Exploratory notebook"], ["Dockerfile, docker-compose.yml", "Container packaging"]], [55, 95])
d.add_heading("6.2 Training the Deployed Model", 2)
source("scripts/train_top5_model.py", "TOP5 =", "m.save_model")
d.add_heading("6.3 Computing Explanations", 2)
source("app/server.py", "# 3. Calculate native SHAP", "contributions[c_name] = contrib_dict")
d.add_heading("6.4 Grounding the LLM", 2)
P("The LLM receives a short text built from the stored record. The patient name is deliberately left out.")
source("app/server_llm.py", "def build_context", 'return "\\n".join(lines)')
d.add_heading("6.5 User Interface", 2)
figure(os.path.join(SHOTS, "01_empty.png"), "Diagnostic tool before submission")
figure(os.path.join(SHOTS, "03_result.png"), "Prediction result for the MCI demonstration preset")
figure(os.path.join(B, "ranges_crop.png"), "Patient values against group ranges", 90)
figure(os.path.join(SHOTS, "05_xai.png"), "SHAP contribution panel", 120)
figure(os.path.join(SHOTS, "06_index.png"), "Biomarker index")
figure(os.path.join(SHOTS, "07_records.png"), "Patient records registry")
figure(os.path.join(B, "llm_crop.png"), "LLM explanation page (record view)")

chapter(7, "Testing")
P("The API was exercised against a temporary database with the server running locally. The results below are those observed.")
T = TESTS
ok = lambda c: "Pass" if c else "Fail"
table("API test cases", [["ID", "Test", "Expected", "Observed", "Result"],
    *[[f"T{i}", f"Predict with {c} preset", c, T[f"preset {c}"][1], ok(T[f"preset {c}"][1] == c)] for i, c in enumerate(["CN", "MCI", "AD"], 1)],
    ["T4", "Biomarker missing", "HTTP 400", f"HTTP {T['missing marker']}", ok(T["missing marker"] == 400)],
    ["T5", "Age 10", "HTTP 422", f"HTTP {T['age 10']}", ok(T["age 10"] == 422)],
    ["T6", "Non-numeric value", "HTTP 422", f"HTTP {T['non-numeric']}", ok(T["non-numeric"] == 422)],
    ["T7", "Implausible value (total tau 99999)", "Rejected", f"HTTP {T['out of range']}, accepted", ok(T["out of range"] != 200)],
    ["T8", "List history after 4 predictions", "4 records", f"{T['history']} records", ok(T["history"] == 4)],
    ["T9", "Delete a record", "HTTP 200", f"HTTP {T['delete']}", ok(T["delete"] == 200)],
    ["T10", "LLM report without API key", "HTTP 503", f"HTTP {T['llm no key']}", ok(T["llm no key"] == 503)]], [13, 57, 27, 35, 18])
P("Test T7 fails: the browser form declares minimum and maximum values, but the server accepts any number. Range validation on the server is the recommended fix. The live LLM response was not tested in this run because no API key was supplied to the test server.")

chapter(8, "Results and Discussion")
d.add_heading("8.1 Dataset v1", 2)
table("Performance on v1", perf_rows(V1), [50, 18, 22, 18, 40])
P("Linear and kernel models equal or exceed XGBoost, so the data give no evidence that non-linear modelling is required.")
d.add_heading("8.2 Dataset v2 and Hybrid Models", 2)
table("Performance on v2", perf_rows(V2), [50, 18, 22, 18, 40])
figure("cm", "XGBoost confusion matrices on the test sets of v1 and v2", 130)
P("MCI is the hardest class on v2 (test recall 0.904, against 0.969 for CN and 0.942 for AD) because it overlaps both neighbours.")
d.add_heading("8.3 Value Added by Hybrids", 2)
table("Paired macro-F1 gain over tuned XGBoost", VA_ROWS, [45, 27, 45, 15, 18])
figure("value", "Gain over tuned XGBoost with 95% bootstrap intervals", 120)
P("The largest gain is 0.35 macro-F1 points from soft voting (corrected p = 0.073). No difference is significant at p < 0.05, so the added complexity is not justified.")
d.add_heading("8.4 Noise and Generator Sensitivity", 2)
table("Test macro-F1 under added noise (v1)", NOISE_ROWS, [30, 25, 25, 25])
figure("noise", "Effect of added noise", 120)
figure("sweep", "Effect of the generator’s class separation", 120)
P("Changing only the generator settings moves XGBoost macro-F1 from 0.732 to 0.966. Scores on synthetic data describe the simulator and not patients.")
d.add_heading("8.5 Feature Importance", 2)
P("On v1 the leading markers by share of total gain are p-tau217 (42.7%), p-tau181 (31.0%), total tau (5.6%), VILIP-1 (4.1%) and GFAP (2.8%). On v2 the Aβ42/Aβ40 ratio leads (28.7%). Importance rankings therefore depend on the dataset.")
figure(os.path.join(ROOT, "reports", "figures", "shap_MCI.png"), "SHAP summary for the MCI class (v1)", 125)
d.add_heading("8.6 Five-Marker Panel", 2)
table("Macro-F1 with all markers and with five", RP_ROWS, [55, 30, 30, 25])
figure("panel", "Cost of the five-marker panel (XGBoost)", 115)
P("The deployed panel loses about 2 points on v1 and 12 on v2. It should be selected again on real data before any use.")

chapter(9, "Conclusion and Future Scope")
d.add_heading("9.1 Conclusion", 2)
P("The project delivers a working, explainable screening prototype together with an evaluation that states its limits. On synthetic data, simple linear models match tuned XGBoost, hybrid ensembles add negligible and unconfirmed value, and accuracy follows the separation built into the data.")
d.add_heading("9.2 Limitations", 2)
bullets(["Synthetic data only; no clinical validity.", "No probability calibration or subgroup fairness study.", "No server-side range validation, user authentication or encryption of stored records.",
         "LLM explanations were not evaluated for factual accuracy."])
d.add_heading("9.3 Future Scope", 2)
bullets(["Validate on real cohorts such as ADNI, subject to their data-use terms.", "Calibrate probabilities and study fairness across age, sex and APOE groups.",
         "Add longitudinal markers.", "Add input range validation, authentication and audit logging.", "Evaluate LLM explanations with clinicians."])

d.add_paragraph("REFERENCES", style="Heading 1").paragraph_format.page_break_before = True
for i, r in enumerate(REFS, 1):
    p = P(f"[{i}]\t{r}", AL.LEFT, after=4); p.paragraph_format.left_indent = Mm(12); p.paragraph_format.first_line_indent = Mm(-12); p.paragraph_format.line_spacing = 1.0
d.add_paragraph("APPENDIX: HOW TO RUN", style="Heading 1").paragraph_format.page_break_before = True
code("""pip install -r requirements.txt
set GEMINI_API_KEY=your-key            (only for LLM features)
python app\\server_llm.py               http://127.0.0.1:8003   (LLM page: /llm)
python app\\server.py                   http://127.0.0.1:8002   (without LLM)
docker compose up --build              (put GEMINI_API_KEY in .env first)

pip install -r requirements-analysis.txt
python scripts\\generate_synthetic_v2.py
python scripts\\ieee_revision_analysis.py
python scripts\\eval_v2.py
python scripts\\value_added_analysis.py
python scripts\\reduced_panel_analysis.py
python scripts\\train_top5_model.py      (overwrites the saved model)""")

# page numbers
fp = s.footer.paragraphs[0]; fp.alignment = AL.CENTER; field(fp, "PAGE", "1")
s.different_first_page_header_footer = True
d.core_properties.author = "Avanish Sahai"; d.core_properties.title = TITLE
d.save(os.path.join(ROOT, "deliverables", "Project_Report.docx"))
print("report ok")
