"""Narrated 1080p project video: slides + real app screenshots, offline neural voice, subtitles."""
import os, re, sys, wave, subprocess, textwrap
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
from piper import PiperVoice, SynthesisConfig
from common import *

W, H = 1920, 1080
BG, CARD, FG, MUTED, ACC, AMBER, RED = "#0a0f1c", "#131b2e", "#f2f5fa", "#93a0b8", "#14d6c4", "#ffab33", "#ff5a6e"
OUT = os.path.join(ROOT, "deliverables", "video"); TMP = os.path.join(B, "vid"); os.makedirs(TMP, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
font = lambda s, b=False: ImageFont.truetype(f"C:/Windows/Fonts/{'segoeuib' if b else 'segoeui'}.ttf", s)

def base(title=None, kicker=None):
    im = Image.new("RGB", (W, H), BG); g = ImageDraw.Draw(im)
    g.rectangle((0, 0, W, 8), fill=ACC)
    if kicker: g.text((100, 62), kicker.upper(), font=font(28, True), fill=ACC)
    if title: g.text((100, 100), title, font=font(64, True), fill=FG)
    g.text((100, H - 56), "Research prototype  •  synthetic data  •  not for diagnosis", font=font(24), fill=MUTED)
    return im, g
def wrap(g, xy, text, f, fill, width, gap=10):
    x, y = xy; line = ""
    for word in text.split():
        t = (line + " " + word).strip()
        if g.textlength(t, font=f) > width and line:
            g.text((x, y), line, font=f, fill=fill); y += f.size + gap; line = word
        else: line = t
    g.text((x, y), line, font=f, fill=fill); return y + f.size + gap
def cards(title, kicker, items, foot=None):
    im, g = base(title, kicker); n = len(items); cw = (W - 200 - 40 * (n - 1)) // n
    for i, (head, body, col) in enumerate(items):
        x = 100 + i * (cw + 40); g.rounded_rectangle((x, 280, x + cw, 780), 26, fill=CARD)
        g.rectangle((x + 40, 330, x + 120, 338), fill=col)
        y = wrap(g, (x + 40, 380), head, font(46, True), FG, cw - 80)
        wrap(g, (x + 40, y + 24), body, font(34), MUTED, cw - 80, 14)
    if foot: wrap(g, (100, 850), foot, font(36), FG, W - 200)
    return im
def bullets(title, kicker, items):
    im, g = base(title, kicker); y = 290
    for t in items:
        g.ellipse((110, y + 18, 130, y + 38), fill=ACC); y = wrap(g, (170, y), t, font(42), FG, W - 300, 12) + 36
    return im
def chart(name, draw, title, kicker, note):
    with plt.rc_context({"figure.facecolor": BG, "axes.facecolor": BG, "text.color": FG, "axes.labelcolor": FG, "xtick.color": FG,
                         "ytick.color": FG, "axes.edgecolor": MUTED, "font.size": 20, "font.family": "sans-serif",
                         "font.sans-serif": ["Segoe UI"], "savefig.dpi": 100}):
        fig, ax = plt.subplots(figsize=(17.2, 6.6)); draw(ax); fig.tight_layout()
        p = os.path.join(TMP, name + ".png"); fig.savefig(p, facecolor=BG); plt.close(fig)
    im, g = base(title, kicker); c = Image.open(p).convert("RGB"); im.paste(c, (100, 220))
    wrap(g, (100, 915), note, font(34), FG, W - 200); return im
def screen(path, title, kicker, box=None):
    im, g = base(title, kicker); s = Image.open(path).convert("RGB")
    k = min(1720 / s.width, 780 / s.height); s = s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS)
    x, y = (W - s.width) // 2, 215 + (780 - s.height) // 2
    g.rounded_rectangle((x - 4, y - 4, x + s.width + 4, y + s.height + 4), 10, fill="#2a3652"); im.paste(s, (x, y))
    if box:
        g = ImageDraw.Draw(im); g.rounded_rectangle((x + box[0] * s.width, y + box[1] * s.height, x + box[2] * s.width, y + box[3] * s.height), 16, outline=AMBER, width=6)
    return im

def d_bars(ax):
    order = ["Logistic Regression", "SVM (RBF)", "XGBoost (tuned)", "Random Forest", "Decision Tree"]
    for off, R, col, lab in [(-.19, V1, ACC, "Cohort v1"), (.19, V2, AMBER, "Cohort v2 (harder)")]:
        v = [R["cv"][m]["macro_f1"][0] for m in order]; x = np.arange(len(order)) + off
        ax.bar(x, v, .36, color=col, label=lab)
        for a, b in zip(x, v): ax.text(a, b + .01, f"{b:.3f}", ha="center", fontsize=18)
    ax.set_xticks(range(len(order)), ["Logistic\nregression", "SVM", "XGBoost", "Random\nforest", "Decision\ntree"])
    ax.set_ylim(0, 1.2); ax.set_ylabel("5-fold CV macro-F1"); ax.legend(frameon=False, ncol=2, loc="upper center"); ax.spines[["top", "right"]].set_visible(False)
def d_value(ax):
    items = sorted(VA["models"].items(), key=lambda kv: kv[1]["delta"])
    for i, (n, r) in enumerate(items):
        ax.barh(i, r["delta"] * 100, color=ACC, height=.55); ax.text(r["delta"] * 100 + .006, i, f"+{r['delta']*100:.2f} pts   p = {r['p_corrected']:.2f}", va="center")
    ax.set_yticks(range(len(items)), [short(n) for n, _ in items]); ax.set_xlim(0, .52); ax.set_xlabel("Macro-F1 points gained over XGBoost"); ax.spines[["top", "right"]].set_visible(False)
def d_sweep(ax):
    y = [r["XGBoost (tuned)"] for r in V2["sweep"]]; ax.plot(range(len(y)), y, "o-", color=ACC, lw=4, ms=13)
    for i, v in enumerate(y): ax.text(i, v + .018, f"{v:.3f}", ha="center")
    ax.set_xticks(range(len(y)), [f"effect {r['effect_scale']}\nspread {r['severity_sd_scale']}" for r in V2["sweep"]])
    ax.set_ylim(.68, 1.02); ax.set_ylabel("XGBoost test macro-F1"); ax.spines[["top", "right"]].set_visible(False)
def d_panel(ax):
    for off, key, col in [(-.19, "35 markers", ACC), (.19, "Top-5 markers", AMBER)]:
        v = [RP[d][f"XGBoost | {key}"][0] for d in ("Dataset v1", "Dataset v2")]; x = np.arange(2) + off
        ax.bar(x, v, .36, color=col, label=key.replace("Top-5", "5"))
        for a, b in zip(x, v): ax.text(a, b + .01, f"{b:.3f}", ha="center")
    ax.set_xticks(range(2), ["Cohort v1", "Cohort v2"]); ax.set_ylim(0, 1.2); ax.set_ylabel("CV macro-F1"); ax.legend(frameon=False, ncol=2, loc="upper center"); ax.spines[["top", "right"]].set_visible(False)

def title_card():
    im, g = base()
    g.text((100, 250), "Early Detection of", font=font(92, True), fill=FG)
    g.text((100, 360), "Alzheimer’s Disease", font=font(92, True), fill=ACC)
    g.text((100, 470), "from Blood Biomarkers", font=font(92, True), fill=FG)
    g.text((104, 630), "Explainable machine learning, a web app and an LLM explanation layer", font=font(40), fill=MUTED)
    g.text((104, 750), "Avanish Sahai  •  MCA, Dayananda Sagar University", font=font(36, True), fill=FG)
    return im

S = lambda n: os.path.join(SHOTS, n)
# (chapter title or None, image, narration)
SHOTLIST = [
 ("Introduction", title_card(), "Hello. This project looks at early detection of Alzheimer's disease from blood biomarkers. It combines a machine learning model, explanations for every prediction, and a working web application. One thing up front: all of the data is synthetic, so this is a research prototype and not a diagnostic test."),
 ("The problem", cards("Why screen from blood?", "The problem", [
    ("Found late", "Changes in the brain begin years before clear symptoms.", RED),
    ("Costly tests", "PET scans and spinal fluid tests are expensive or invasive.", AMBER),
    ("Blood markers", "Plasma assays for amyloid and phosphorylated tau offer a simpler first screen.", ACC)],
    "Task: classify a record as Cognitively Normal (CN), Mild Cognitive Impairment (MCI) or Alzheimer's disease (AD)."),
    "Alzheimer's disease is often found late, after years of silent damage. Brain scans and spinal fluid tests are accurate, but expensive or invasive. Blood tests could offer a much simpler first screen. Our task is to sort a record into one of three groups: cognitively normal, mild cognitive impairment, or Alzheimer's disease. The middle group, MCI, is the one that matters most for early detection."),
 ("Data", cards("Two synthetic cohorts", "Data", [
    ("10,000 + 10,000", "Two datasets. The second has overlapping classes and a documented generator.", ACC),
    ("35 markers", "Amyloid and tau, neurodegeneration, inflammation, vascular and metabolic.", AMBER),
    ("Blood only", "Age, genetics and cognitive test scores are left out to avoid label leakage.", RED)]),
    "Real patient cohorts were not available, so we used two synthetic datasets of ten thousand records each. The second one is deliberately harder, with overlapping stages. The model sees thirty five blood markers only. Age, genetics and memory test scores are excluded, so the answer cannot leak in through them."),
 ("Method", screen(os.path.join(FIG, "pipeline.png"), "From data to application", "Method"),
    "The pipeline is straightforward. We split the data, keeping the class balance, and run five fold cross validation. We compare logistic regression, decision trees, random forests, support vector machines, gradient boosting, LightGBM and XGBoost, then two hybrid ensembles. After that we test how far the results can be trusted."),
 ("Results", chart("bars", d_bars, "Simple models do just as well", "Results", "On cohort v1, logistic regression matches tuned XGBoost. On the harder cohort, every model drops."),
    "Here are the cross validated scores, using macro F1. On the first dataset, plain logistic regression does as well as tuned XGBoost, at about zero point nine nine. That tells us the classes are very easy to separate. On the harder dataset, XGBoost falls to zero point nine four."),
 (None, chart("value", d_value, "Do hybrid ensembles help?", "Results", "No gain is statistically significant under the corrected resampled t-test."),
    "Do hybrid ensembles add value? The best one, soft voting, gains only about a third of one point. After correcting the test for overlapping folds, none of the differences is statistically significant. So the extra complexity is not justified."),
 (None, chart("sweep", d_sweep, "The simulator sets the score", "Results", "Changing only the data generator moves macro-F1 from 0.73 to 0.97."),
    "This is the most important slide. By changing only how separated the simulated classes are, the score moves from zero point seven three to zero point nine seven. A high accuracy on synthetic data describes the simulator. It does not tell us how the model would perform on real patients."),
 ("Five-marker panel", chart("panel", d_panel, "A shorter panel has a price", "Five markers", "p-tau217, p-tau181, total tau, VILIP-1 and GFAP"),
    "To keep the application practical, it uses just five markers: two forms of phosphorylated tau, total tau, VILIP 1 and GFAP. On the first dataset this costs about two points. On the harder one it costs twelve. The panel would have to be chosen again using real data."),
 ("Live application", screen(S("01_empty.png"), "The diagnostic tool", "Demo"),
    "Now the application itself. It is a FastAPI server with a browser front end. On the left we enter a name, age and five blood values."),
 (None, screen(S("02_filled.png"), "Load a demonstration record", "Demo", (0.175, 0.44, 0.59, 0.89)),
    "For this demonstration we load the mild cognitive impairment preset, which fills in typical values for that group, and then run the diagnostics."),
 (None, screen(S("03_result.png"), "Predicted stage and probabilities", "Demo", (0.615, 0.17, 0.98, 0.61)),
    "The model predicts mild cognitive impairment and shows the probability of each class. The near certainty here comes from how cleanly the first dataset is separated, and should not be read as clinical confidence."),
 (None, screen(os.path.join(B, "ranges_video.png"), "Where the values sit", "Demo"),
    "For each marker, the chart shows the typical ranges of the three groups, with a line at this record's value, and its percentile."),
 (None, screen(S("05_xai.png"), "Why this prediction? SHAP contributions", "Explainability"),
    "Every prediction is explained with SHAP values. Each bar shows how much a marker pushed the result towards the selected class. Here p-tau 217 contributes the most."),
 (None, screen(S("07_records.png"), "Saved records", "Demo"),
    "Each prediction is stored in an SQLite database, where records can be reopened or deleted."),
 ("LLM explanation layer", screen(os.path.join(B, "llm_crop.png"), "LLM explanation layer", "Optional"),
    "An optional page uses Google's Gemini model to turn a saved result into plain language, for a clinician or for a patient, and to answer follow up questions. The patient's name is never sent, and the language model cannot change the prediction. Generating the text needs an API key, so it is not shown in this recording."),
 ("Limitations and next steps", bullets("Limitations and next steps", "Honest summary", [
    "Synthetic data only: no clinical validity", "No calibration or fairness analysis across age, sex or APOE groups",
    "The server does not yet reject implausible input values", "Next: validate on real cohorts such as ADNI, then re-select the marker panel",
    "Evaluate the LLM explanations with clinicians"]),
    "To be clear about the limits: the data is synthetic, the probabilities are not calibrated, fairness has not been studied, and the server does not yet reject impossible values. The next step is validation on real cohorts."),
 (None, cards("Three takeaways", "Conclusion", [
    ("Simple wins", "Logistic regression matched tuned XGBoost.", ACC),
    ("Hybrids add little", "No statistically significant gain.", AMBER),
    ("Check the data", "Synthetic accuracy is set by the generator.", RED)], "Thank you for watching."),
    "Three takeaways. A simple model was enough. Hybrid ensembles added little. And on synthetic data, always ask where the accuracy comes from. Thank you for watching."),
]

SAY = [("XGBoost", "X G Boost"), ("MCI", "M C I"), ("SHAP", "shap"), ("SQLite", "S Q Lite"), ("p-tau 217", "p tau two seventeen"),
       ("LightGBM", "Light G B M"), ("VILIP 1", "vill ip one"), ("GFAP", "G F A P"), ("LLM", "L L M")]
def spoken(t):
    for a, b in SAY: t = t.replace(a, b)
    return t
def stamp(t):
    ms = int(round(t * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
def run(*a):
    subprocess.run([FF, "-y", "-loglevel", "error", *a], check=True)

voice = PiperVoice.load(os.path.join(B, "voice", "v.onnx"), config_path=os.path.join(B, "voice", "v.onnx.json"))
cfg = SynthesisConfig(length_scale=1.04)
t0 = 0.0; srt = []; chapters = []; segs = []; n = 0
for i, (chap, im, text) in enumerate(SHOTLIST):
    png = os.path.join(TMP, f"s{i:02d}.png"); im.save(png)
    if chap: chapters.append((t0, chap))
    pcm = []; rate = None; t = 0.45
    for sent in re.split(r"(?<=[.?!])\s+", text):
        wp = os.path.join(TMP, "line.wav")
        with wave.open(wp, "wb") as w: voice.synthesize_wav(spoken(sent), w, syn_config=cfg)
        with wave.open(wp) as w:
            rate = w.getframerate(); data = w.readframes(w.getnframes())
        dur = len(data) / 2 / rate
        n += 1; srt.append(f"{n}\n{stamp(t0 + t)} --> {stamp(t0 + t + dur)}\n" + "\n".join(textwrap.wrap(sent, 64)) + "\n")
        pcm += [data, b"\0\0" * int(rate * .25)]; t += dur + .25
    total = np.ceil((t + .45) * 30) / 30
    audio = b"\0\0" * int(rate * .45) + b"".join(pcm); audio += b"\0\0" * max(0, int(rate * total) - len(audio) // 2)
    ap = os.path.join(TMP, f"s{i:02d}.wav")
    with wave.open(ap, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(audio)
    seg = os.path.join(TMP, f"s{i:02d}.mp4")
    run("-loop", "1", "-framerate", "30", "-i", png, "-i", ap, "-t", f"{total:.3f}",
        "-vf", f"fade=in:st=0:d=0.3,fade=out:st={total - .3:.3f}:d=0.3,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "19", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", seg)
    segs.append(seg); t0 += total
lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join(f"file '{os.path.basename(s)}'\n" for s in segs))
mp4 = os.path.join(OUT, "Alzheimers_Early_Detection_Project.mp4")
run("-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", mp4)
open(os.path.join(OUT, "subtitles.srt"), "w", encoding="utf-8").write("\n".join(srt))

th = Image.new("RGB", (1280, 720), BG); g = ImageDraw.Draw(th)
g.rectangle((0, 0, 18, 720), fill=ACC)
g.text((80, 90), "Alzheimer’s", font=font(150, True), fill=FG)
g.text((80, 260), "from a blood test?", font=font(104, True), fill=ACC)
g.text((84, 440), "Machine learning + explainable AI", font=font(56), fill=FG)
g.rounded_rectangle((80, 560, 800, 650), 20, fill=AMBER); g.text((110, 575), "Prototype on synthetic data", font=font(44, True), fill=BG)
th.save(os.path.join(OUT, "thumbnail.png"))

chap_text = "\n".join(f"{int(t)//60}:{int(t)%60:02d} {c}" for t, c in chapters)
open(os.path.join(OUT, "youtube_upload.txt"), "w", encoding="utf-8").write(f"""TITLE
Early Alzheimer's Detection from Blood Biomarkers | XGBoost, SHAP, FastAPI & LLM Project

DESCRIPTION
A student research prototype that classifies records as Cognitively Normal, Mild Cognitive Impairment or Alzheimer's disease from blood biomarkers, explains each prediction with SHAP and can add a plain-language explanation with an LLM.

All data are synthetic. This is not a medical device and must not be used for diagnosis.

Chapters
{chap_text}

Built with: Python, XGBoost, scikit-learn, SHAP, FastAPI, SQLite, Google Gemini.
By Avanish Sahai, MCA, Dayananda Sagar University.
Narration uses a synthetic text-to-speech voice.

TAGS
alzheimer's detection, blood biomarkers, machine learning project, XGBoost, explainable AI, SHAP, FastAPI, LLM, MCA final year project

SETTINGS
Category: Education (or Science & Technology). Audience: not made for kids.
Upload subtitles.srt as English subtitles and thumbnail.png as the thumbnail.
""")
print("video", round(t0, 1), "s", chap_text)
