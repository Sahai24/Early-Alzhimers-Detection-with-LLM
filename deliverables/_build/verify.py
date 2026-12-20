import json, pandas as pd, numpy as np, xgboost as xgb
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
TOP5=["ptau217_pgml","ptau181_pgml","ttau_pgml","vilip1_pgml","gfap_pgml"]
excl={"patient_id","age","sex","education_years","bmi","apoe4_alleles","family_history_ad","hypertension","diabetes","smoking_history","physical_activity","mmse","moca","cdr","diagnosis","diagnosis_code"}
cv=StratifiedKFold(5,shuffle=True,random_state=42)
for tag,fn,key in [("v1","alzheimers_synthetic_10k.csv","revision_results.json"),("v2","alzheimers_synthetic_v2_10k.csv","revision_results_v2.json")]:
    df=pd.read_csv("data/"+fn,encoding="utf-8-sig"); F=[c for c in df.columns if c not in excl]; y=df.diagnosis_code
    R=json.load(open("reports/"+key)); bp=R.get("xgb_best_params") or R["xgb_params"]
    Xtr,Xte,a,b=train_test_split(df[F],y,test_size=.2,random_state=42,stratify=y)
    for name,m,cols in [("xgb35",xgb.XGBClassifier(**bp,random_state=42),F),("lr35",make_pipeline(StandardScaler(),LogisticRegression(max_iter=3000)),F),("xgb5",xgb.XGBClassifier(**bp,random_state=42),TOP5)]:
        m.fit(Xtr[cols],a); p=m.predict(Xte[cols])
        print(tag,name,len(F),"test acc %.4f f1 %.4f"%(accuracy_score(b,p),f1_score(b,p,average="macro")),"cv %.4f"%cross_val_score(m,df[cols],y,cv=cv,scoring="f1_macro").mean())
        if name=="xgb5": print(confusion_matrix(b,p).tolist())
