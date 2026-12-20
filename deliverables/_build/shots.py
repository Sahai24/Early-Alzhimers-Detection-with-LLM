import os, sys, subprocess, time, urllib.request, json
from playwright.sync_api import sync_playwright
ROOT=os.getcwd(); B=os.path.join(ROOT,"deliverables","_build"); OUT=os.path.join(B,"shots"); os.makedirs(OUT,exist_ok=True)
db=os.path.join(B,"demo.db")
if os.path.exists(db): os.remove(db)
env=dict(os.environ,DB_PATH=db,PYTHONDONTWRITEBYTECODE="1"); env.pop("GEMINI_API_KEY",None); env.pop("GOOGLE_API_KEY",None)
log=open(os.path.join(B,"server.log"),"w")
srv=subprocess.Popen([sys.executable,"-m","uvicorn","server_llm:app","--app-dir","app","--port","8765"],env=env,stdout=log,stderr=log)
U="http://127.0.0.1:8765"
try:
    for _ in range(60):
        try: urllib.request.urlopen(U+"/api/metadata",timeout=2); break
        except Exception: time.sleep(1)
    def post(body):
        try:
            r=urllib.request.urlopen(urllib.request.Request(U+"/api/predict",json.dumps(body).encode(),{"Content-Type":"application/json"}))
            return r.status, json.load(r)
        except urllib.error.HTTPError as e: return e.code, e.read().decode()
    meta=json.load(urllib.request.urlopen(U+"/api/metadata"))
    tests={}
    for c,v in meta["presets"].items():
        s,r=post({"patient_name":"Demo "+c,"patient_age":70,"biomarkers":v}); tests["preset "+c]=[s,r["predicted_class"],r["probabilities"]]
    v=meta["presets"]["CN"]
    tests["missing marker"]=post({"patient_name":"x","patient_age":70,"biomarkers":{"ptau217_pgml":0.2}})[0]
    tests["age 10"]=post({"patient_name":"x","patient_age":10,"biomarkers":v})[0]
    tests["non-numeric"]=post({"patient_name":"x","patient_age":70,"biomarkers":dict(v,ttau_pgml="abc")})[0]
    tests["out of range"]=post({"patient_name":"Range test","patient_age":70,"biomarkers":dict(v,ttau_pgml=99999)})[0]
    tests["history"]=len(json.load(urllib.request.urlopen(U+"/api/history")))
    d=urllib.request.urlopen(urllib.request.Request(U+"/api/history/4",method="DELETE")).status if tests["out of range"]==200 else None
    tests["delete"]=d
    try:
        urllib.request.urlopen(urllib.request.Request(U+"/api/llm/report",json.dumps({"record_id":1}).encode(),{"Content-Type":"application/json"}),timeout=20); tests["llm no key"]=200
    except urllib.error.HTTPError as e: tests["llm no key"]=e.code
    json.dump(tests,open(os.path.join(B,"tests.json"),"w"),indent=1); print(json.dumps(tests))
    with sync_playwright() as p:
        br=p.chromium.launch(channel="msedge",headless=True)
        pg=br.new_page(viewport={"width":1600,"height":900},device_scale_factor=1.2)
        errs=[]; pg.on("dialog",lambda d:(errs.append(d.message),d.dismiss()))
        pg.goto(U,wait_until="networkidle"); pg.wait_for_timeout(1000)
        sh=lambda n:pg.screenshot(path=os.path.join(OUT,n+".png"))
        sh("01_empty")
        pg.select_option("#preset-load","MCI"); pg.fill("#patient-name","Demo Patient"); sh("02_filled")
        pg.click("#submit-btn"); pg.wait_for_selector("#result-panel:not(.hidden)"); pg.wait_for_timeout(1500); sh("03_result")
        for sel,n in [(".range-section","04_ranges"),(".xai-section","05_xai")]:
            pg.locator(sel).screenshot(path=os.path.join(OUT,n+".png"))
        pg.click("[data-tab=dictionary-tab]"); pg.wait_for_timeout(500); sh("06_index")
        pg.click("[data-tab=records-tab]"); pg.wait_for_timeout(800); sh("07_records")
        pg.goto(U+"/llm",wait_until="networkidle"); pg.wait_for_timeout(1000)
        pg.locator(".pitem").first.click(); pg.wait_for_timeout(2000); sh("08_llm")
        br.close(); print("dialogs",errs)
finally:
    srv.terminate()
