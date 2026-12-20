"""Indian complete specification (Form 2) with claims, abstract and black-and-white drawings."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

B = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(B))
FIG = os.path.join(B, "patent_fig"); os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial"], "font.size": 8.5, "savefig.dpi": 300})

# ------------------------------------------------------------- drawings
def canvas(w, h):
    fig, ax = plt.subplots(figsize=(6.0, 6.0 * h / w)); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off"); return fig, ax
def box(ax, x, y, w, h, text):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white", ec="black", lw=1)); ax.text(x, y, text, ha="center", va="center")
def arrow(ax, a, b, both=False):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<->" if both else "->", color="black", lw=.9, shrinkA=0, shrinkB=0))
def save(fig, n): fig.savefig(os.path.join(FIG, n + ".png"), bbox_inches="tight"); plt.close(fig)

fig, ax = canvas(12, 10)
ax.add_patch(Rectangle((3.4, .3), 8.3, 8.2, fc="none", ec="black", ls="--")); ax.text(7.55, 8.75, "Server (100)", ha="center")
box(ax, 1.3, 6.9, 2.2, 1.2, "User terminal\n(102)")
box(ax, 5.4, 6.9, 3.2, 1.2, "Input validation\nmodule (104)")
box(ax, 9.6, 6.9, 3.2, 1.2, "Classification\nmodule (106)")
box(ax, 9.6, 4.8, 3.2, 1.2, "Attribution\nmodule (108)")
box(ax, 5.4, 4.8, 3.2, 1.2, "Record store\n(110)")
box(ax, 5.4, 2.7, 3.2, 1.2, "Reference\ndistributions (112)")
box(ax, 9.6, 2.7, 3.2, 1.2, "Context builder\n(114)")
box(ax, 9.6, 1.0, 3.2, 1.0, "Language model\ninterface (116)")
box(ax, 1.3, 1.0, 2.2, 1.2, "Language\nmodel (118)")
arrow(ax, (2.4, 6.9), (3.8, 6.9), True); arrow(ax, (7.0, 6.9), (8.0, 6.9)); arrow(ax, (9.6, 6.3), (9.6, 5.4)); arrow(ax, (8.0, 4.8), (7.0, 4.8))
ax.plot([7.0, 7.5, 7.5], [4.5, 4.5, 2.7], "k", lw=.9); arrow(ax, (7.5, 2.7), (8.0, 2.7)); arrow(ax, (9.6, 2.1), (9.6, 1.5))
ax.plot([8.0, 2.4], [1.0, 1.0], "k", lw=.9); arrow(ax, (8.0, 1.0), (2.4, 1.0), True)
ax.plot([3.8, 1.3], [2.7, 2.7], "k", lw=.9); arrow(ax, (1.3, 2.7), (1.3, 6.3))
save(fig, "f1")

fig, ax = canvas(10, 15)
steps = ["S201: Receive identifier, age and biomarker values", "S202: Check presence and data type of values", "S203: Compute probabilities for CN, MCI and AD",
         "S204: Select the class of highest probability", "S205: Compute per-class feature contributions", "S206: Store a record of inputs and outputs",
         "S207: Position each value against reference distributions", "S208: Present result, contributions and positions",
         "S209: On request, build a context from the stored\nrecord, excluding the identifier", "S210: Generate an explanation with a language model\nunder stated restrictions"]
for i, s in enumerate(steps):
    y = 14.2 - i * 1.5; box(ax, 5, y, 8.6, .95, s)
    if i: arrow(ax, (5, y + 1.02), (5, y + .48))
save(fig, "f2")

fig, ax = canvas(12, 8)
box(ax, 2, 6.5, 3, 1.3, "Request with\nrecord number (302)"); box(ax, 6, 6.5, 3, 1.3, "Retrieve stored\nrecord (304)"); box(ax, 10, 6.5, 3, 1.3, "Record store\n(110)")
box(ax, 6, 4.3, 3.6, 1.3, "Remove identifier and\nrank contributions (306)"); box(ax, 6, 2.1, 3.6, 1.3, "Context (308): age,\nclass, probabilities,\ntop markers")
box(ax, 10.3, 2.1, 2.6, 1.3, "Language\nmodel (118)"); box(ax, 2, 2.1, 3, 1.3, "Restriction\ninstructions (310)"); box(ax, 10.3, 4.3, 2.6, 1.0, "Explanation (312)")
arrow(ax, (3.5, 6.5), (4.5, 6.5)); arrow(ax, (8.5, 6.5), (7.5, 6.5)); arrow(ax, (6, 5.85), (6, 4.95)); arrow(ax, (6, 3.65), (6, 2.75)); arrow(ax, (7.8, 2.1), (9.0, 2.1))
ax.plot([2, 2, 10.3], [1.45, .6, .6], "k", lw=.9); arrow(ax, (10.3, .6), (10.3, 1.45)); arrow(ax, (10.3, 2.75), (10.3, 3.8))
save(fig, "f3")

fig, ax = canvas(12, 6)
ax.text(.3, 5.5, "Marker name (402)"); ax.text(11.7, 5.5, "Value and unit (404)", ha="right")
for y, lab, a, b, c, d, m, ref in [(4.3, "CN", 2.6, 3.3, 4.3, 5.2, 3.8, "406"), (3.0, "MCI", 3.8, 4.8, 6.2, 7.4, 5.5, "408"), (1.7, "AD", 5.8, 7.2, 9.0, 10.6, 8.1, "410")]:
    ax.text(1.5, y, f"{lab} ({ref})", ha="right", va="center")
    ax.add_patch(Rectangle((a, y - .2), d - a, .4, fc="white", ec="black")); ax.add_patch(Rectangle((b, y - .3), c - b, .6, fc="white", ec="black", hatch="///"))
    ax.plot([m, m], [y - .4, y + .4], "k", lw=2)
ax.plot([5.6, 5.6], [1.0, 4.9], "k", lw=1.5, ls="-."); ax.add_patch(Polygon([[5.4, 5.1], [5.8, 5.1], [5.6, 4.9]], fc="black"))
ax.text(5.9, 4.95, "Submitted value (412)"); ax.text(.3, .4, "Nearest group and percentiles (414)")
save(fig, "f4")

# ------------------------------------------------------------- document
d = Document()
TITLE = "SYSTEM AND METHOD FOR EXPLAINABLE BLOOD-BIOMARKER-BASED SCREENING OF COGNITIVE IMPAIRMENT WITH RECORD-GROUNDED NATURAL-LANGUAGE EXPLANATION"
def page(s, lines=True):
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.left_margin = s.top_margin = Mm(40); s.right_margin = s.bottom_margin = Mm(30)
    for e in s._sectPr.findall(qn("w:lnNumType")): s._sectPr.remove(e)
    if lines:
        e = OxmlElement("w:lnNumType"); e.set(qn("w:countBy"), "5"); e.set(qn("w:restart"), "newPage")
        s._sectPr.find(qn("w:pgMar")).addnext(e)
page(d.sections[0])
st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.paragraph_format.line_spacing = 1.5; st.paragraph_format.space_after = Pt(6)
def P(t="", align=AL.JUSTIFY, bold=False, italic=False, indent=None, keep=False):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = bold; r.italic = italic; p.alignment = align
    if indent is not None: p.paragraph_format.left_indent = Mm(indent)
    p.paragraph_format.keep_with_next = keep; return p
C = lambda t, **k: P(t, AL.CENTER, **k)
H = lambda t: P(t, AL.LEFT, bold=True, keep=True)
num = [0]
def N(t):
    num[0] += 1; P(f"[{num[0]:04d}]  {t}")
def section(lines=True):
    s = d.add_section(WD_SECTION.NEW_PAGE); page(s, lines); return s

C("FORM 2", bold=True); C("THE PATENTS ACT, 1970\n(39 of 1970)\n&\nTHE PATENTS RULES, 2003"); C("COMPLETE SPECIFICATION", bold=True)
C("(See section 10 and rule 13)", italic=True)
H("1. TITLE OF THE INVENTION"); P(TITLE)
H("2. APPLICANT(S)")
P("(a) Name: ______________________________\n(b) Nationality: ______________________________\n(c) Address: ______________________________", AL.LEFT)
H("INVENTOR(S)"); P("Avanish Sahai\nAddress and nationality: ______________________________", AL.LEFT)
H("3. PREAMBLE TO THE DESCRIPTION")
P("The following specification particularly describes the invention and the manner in which it is to be performed.")

section()
H("FIELD OF THE INVENTION")
N("The present invention relates to computer-implemented decision-support systems, and more particularly to a system and method for estimating a stage of cognitive impairment from blood-biomarker values, attributing the estimate to the individual values, showing each value relative to reference groups, and producing a natural-language explanation restricted to a stored record of that estimate.")
H("BACKGROUND OF THE INVENTION")
N("Alzheimer’s disease is associated with amyloid and tau pathology that begins before clear symptoms. Positron emission tomography and cerebrospinal-fluid analysis are costly or invasive. Plasma assays for phosphorylated tau and other markers make a blood-based screen a subject of active study.")
N("Machine-learning classifiers applied to such markers are known, as are additive feature-attribution techniques such as SHapley Additive exPlanations (SHAP), and large language models capable of producing natural-language text. A probability or class label alone does not tell a reviewer which values drove it or how those values compare with other subjects. A general-purpose language model given free-form input may state facts that were not computed, may contradict the classifier, and may receive information identifying the subject.")
N("There is therefore a need for an arrangement in which the estimate, its attribution and its comparison with reference groups are produced and stored together, and in which any language-model explanation is derived from that stored record, omits the subject identifier and cannot alter the estimate.")
H("OBJECTS OF THE INVENTION")
for i, t in enumerate(["to estimate one of a plurality of cognitive stages from a small panel of blood biomarkers;", "to attribute each estimate to the individual biomarker values for each class;",
     "to show each value relative to distributions of reference groups;", "to confine a language-model explanation to data of a stored record while withholding the subject identifier; and",
     "to keep the classification independent of, and unalterable by, the language model."]):
    P(f"({'abcde'[i]}) {t}", indent=10)
H("SUMMARY OF THE INVENTION")
N("A system comprises a processor and a memory storing instructions that implement an input module, a classification module, an attribution module, a record store, a set of reference distributions, a context builder and a language-model interface. The classification module applies a trained gradient-boosted decision-tree model to a panel of blood-biomarker values and outputs a probability for each of a cognitively normal (CN), mild cognitive impairment (MCI) and Alzheimer’s disease (AD) class. The attribution module computes, for each class, a contribution of each biomarker. The inputs and outputs are stored as a record with a record number.")
N("On a request identifying a record number, the context builder retrieves the stored record, omits the subject name, orders the biomarkers by magnitude of contribution to the predicted class and forms a textual context. The language-model interface supplies the context with instructions that forbid diagnosis, forbid changing the predicted class and forbid use of data absent from the context. The request path reads the record and does not write to it.")
H("BRIEF DESCRIPTION OF THE DRAWINGS")
for t in ["FIG. 1 is a block diagram of the system.", "FIG. 2 is a flow chart of the method.", "FIG. 3 shows the record-grounded explanation process.", "FIG. 4 is a schematic of the reference-group display for one biomarker."]:
    N(t)
H("DETAILED DESCRIPTION OF THE INVENTION")
N("The following description sets out an embodiment. It illustrates the invention and does not by itself limit the scope of the claims.")
H("System")
N("Referring to FIG. 1, a server (100) communicates with a user terminal (102). The terminal presents a form for a subject name, age and biomarker values. An input validation module (104) checks that each required value is present and numeric and that the age lies within 18 to 120 years.")
N("In one embodiment the panel consists of five plasma markers: phosphorylated tau 217 (p-tau217), phosphorylated tau 181 (p-tau181), total tau, visinin-like protein 1 (VILIP-1) and glial fibrillary acidic protein (GFAP). The panel was obtained by ranking 35 candidate markers by total gain of a trained model and retaining the five highest ranked.")
N("The classification module (106) is an XGBoost multi-class model that outputs three probabilities through a soft-max function. The attribution module (108) obtains tree-SHAP contributions from the same model, giving for each class one value per marker and a bias term; the sum of these equals the model’s raw score for that class. A positive value raises and a negative value lowers the score of the class.")
N("The record store (110) holds, for each estimate, a record number, time, subject name, age, predicted class, three probabilities, submitted values and contributions. In the embodiment the store is an SQLite database and the server uses the FastAPI framework.")
H("Method")
N("FIG. 2 shows steps S201 to S210. After validation (S201, S202) the probabilities are computed and the most probable class is selected (S203, S204). Contributions are computed (S205) and the record is stored (S206). Each value is then positioned against reference distributions (S207) and the result is presented (S208). An explanation is produced only on request (S209, S210).")
H("Reference-group display")
N("The reference distributions (112) contain, for every marker and each of the three groups, the 5th, 25th, 50th, 75th and 95th percentiles, mean, standard deviation and a quantile table, together with a quantile table of all subjects. Referring to FIG. 4, for a marker (402) with a submitted value (404, 412), a band from the 5th to the 95th percentile, a box from the 25th to the 75th percentile and a median tick are drawn for the CN (406), MCI (408) and AD (410) groups.")
N("The nearest group is that for which |x − m| / σ is smallest, where x is the submitted value, m the group median and σ the group standard deviation. The percentile of x among all subjects and within each group is obtained by interpolation in the quantile tables and displayed (414).")
H("Record-grounded explanation")
N("Referring to FIG. 3, a request carries a record number (302). The stored record is retrieved (304), so the marker values, probabilities and contributions used for explanation are those stored with the estimate and are not supplied afresh by the requester. The context builder (114) omits the subject name and ranks contributions to the predicted class, excluding the bias term (306). The context (308) contains the age, predicted class, probabilities and, for up to a predetermined number of top-ranked markers, the name, value, unit, population mean, standard deviation, contribution and a description.")
N("The language-model interface (116) sends the context and restriction instructions (310) to a language model (118), which in the embodiment is a remotely hosted model. A first report style addressed to a clinician and a second in plain language addressed to the subject are selectable, and follow-up questions are answered with the same context. The explanation (312) is returned to the terminal and does not modify the record. The instructions restrict the model’s behaviour but do not guarantee the accuracy of generated text, which is to be reviewed by a qualified person. Free text typed by a user in a follow-up question is forwarded to the language model as typed.")
H("Example and limitations")
N("The embodiment was trained and tested on synthetic data of 10,000 records. With the five-marker panel, a held-out macro-F1 score of about 0.975 was obtained on a strongly separated synthetic cohort. On a second synthetic cohort with overlapping classes, five-fold cross-validation of a separately trained model on the same panel gave about 0.823. These figures do not represent performance on human subjects, and no clinical validation has been carried out.")
N("In other embodiments a different marker panel, classifier, attribution technique, database or locally hosted language model may be used. The system is intended to support, and not to replace, assessment by a clinician.")

section()
H("CLAIMS"); P("I/We claim:")
claims = [
 ["A system for explainable screening of cognitive impairment from blood biomarkers, comprising a processor and a memory storing instructions which, when executed by the processor, cause the system to:",
  "receive a subject identifier, an age and values of a panel of blood biomarkers;",
  "apply a trained multi-class decision-tree ensemble to the values to produce a probability for each of a cognitively normal class, a mild cognitive impairment class and an Alzheimer’s disease class, and select a predicted class;",
  "compute, for each class, a contribution of each biomarker to the output of the ensemble for that class;",
  "store, under a record number, a record comprising the identifier, age, values, probabilities, predicted class and contributions;",
  "determine, for each biomarker, a position of its value relative to stored distributions of each of a plurality of reference groups; and",
  "on a request specifying the record number, retrieve the record, generate from it a context that omits the subject identifier and includes the predicted class, the probabilities and biomarkers ordered by magnitude of their contribution to the predicted class, and provide the context to a language model with instructions not to alter the predicted class and not to use data absent from the context, wherein processing of the request does not modify the record."],
 ["The system as claimed in claim 1, wherein the panel comprises phosphorylated tau 217, phosphorylated tau 181, total tau, visinin-like protein 1 and glial fibrillary acidic protein."],
 ["The system as claimed in claim 1, wherein the decision-tree ensemble is a gradient-boosted model and the contributions are Shapley additive values computed from the trees of that model."],
 ["The system as claimed in claim 1, wherein the distributions comprise, for each group, percentile values and a standard deviation, and the system identifies as nearest the group having the smallest difference between the submitted value and the group median divided by the group standard deviation."],
 ["The system as claimed in claim 4, wherein the system displays, for each biomarker, an interval between a lower and an upper percentile of each group, an inter-quartile box, a median, a marker at the submitted value and a percentile of the submitted value."],
 ["The system as claimed in claim 1, wherein the context further comprises, for each included biomarker, its value, unit, population mean, population standard deviation, contribution and description, and the number of biomarkers included does not exceed a predetermined number."],
 ["The system as claimed in claim 1, wherein the instructions are selected according to whether the explanation is addressed to a clinician or to the subject."],
 ["A computer-implemented method for explainable screening of cognitive impairment, comprising:",
  "receiving, by a processor, a subject identifier, an age and values of a panel of blood biomarkers;",
  "producing, by a trained multi-class decision-tree ensemble, probabilities of a cognitively normal class, a mild cognitive impairment class and an Alzheimer’s disease class, and a predicted class;",
  "computing, for each class, a contribution of each biomarker;",
  "storing under a record number a record of the identifier, age, values, probabilities, predicted class and contributions;",
  "positioning each value relative to distributions of reference groups; and",
  "on a request specifying the record number, building from the stored record a context that omits the identifier and orders biomarkers by magnitude of contribution to the predicted class, and obtaining from a language model an explanation of the predicted class using the context and instructions not to alter the predicted class and not to use data absent from the context, without modifying the record."],
 ["The method as claimed in claim 8, wherein follow-up questions concerning the record are answered by the language model using the context rebuilt from the stored record."],
]
for i, c in enumerate(claims, 1):
    P(f"{i}. {c[0]}", keep=len(c) > 1)
    for t in c[1:]: P(t, indent=12)
P("\nDated this ______ day of ______________ 20____\n\nSignature: ______________________\nName: ______________________\n(Applicant / Patent Agent)", AL.RIGHT)

section()
C("ABSTRACT", bold=True); C(TITLE, bold=True)
abstract = ("A system for screening cognitive impairment receives blood-biomarker values and applies a trained decision-tree ensemble to produce probabilities for cognitively normal, mild cognitive impairment and Alzheimer’s disease classes. A contribution of each biomarker to each class is computed, and the inputs and outputs are stored as a numbered record. Each value is shown against distributions of reference groups. On request, a context is built from the stored record, omitting the subject identifier and ordering biomarkers by contribution to the predicted class. A language model receives the context with instructions not to change the predicted class or use outside data, and returns an explanation without modifying the record. (FIG. 1)")
assert len(abstract.split()) <= 150, len(abstract.split())
P(abstract)

s = section(lines=False); s.header.is_linked_to_previous = False
for i, n in enumerate(["f1", "f2", "f3", "f4"], 1):
    if i > 1: section(lines=False)
    P(f"Applicant: ______________________\t\tSheet {i} of 4", AL.LEFT)
    p = d.add_paragraph(); p.alignment = AL.CENTER; p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(os.path.join(FIG, n + ".png"), width=Mm(138 if n != "f2" else 120))
    C(f"FIG. {i}", bold=True)
    P("Signature: ______________________\nName: ______________________", AL.RIGHT)
s.header.paragraphs[0].text = ""
d.core_properties.author = "Avanish Sahai"; d.core_properties.title = TITLE.title()
d.save(os.path.join(ROOT, "deliverables", "Patent_Specification_Form2.docx"))
print("ok", len(abstract.split()))
