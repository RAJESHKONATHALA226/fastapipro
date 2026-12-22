"""Retrain on URL-only features. Run:  python train.py"""
import warnings; warnings.filterwarnings("ignore")
import pandas as pd, joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from features import extract, FEATURES

df = pd.read_csv("dataset_phishing.csv")
y = df["status"].map({"legitimate": 0, "phishing": 1})
X = pd.DataFrame([extract(u) for u in df["url"]], columns=FEATURES)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
sc = StandardScaler().fit(Xtr)
models = {
  "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
  "Random Forest": RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=42),
  "XGBoost": XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1, subsample=0.8,
                           colsample_bytree=0.8, eval_metric="logloss", random_state=42),
}
for name, m in models.items():
    m.fit(sc.transform(Xtr), ytr)
    p = m.predict(sc.transform(Xte))
    print(f"\n=== {name}: accuracy {accuracy_score(yte,p)*100:.2f}% ===")
    print(classification_report(yte, p, target_names=["legitimate","phishing"]))
    print(confusion_matrix(yte, p))
    if name == "XGBoost":
        imp = pd.Series(m.feature_importances_, index=FEATURES).sort_values(ascending=False)
        print("\nTop features:\n", imp.head(10))
joblib.dump(sc, "scaler.pkl")
joblib.dump(models["XGBoost"], "phishing_xgb_model.pkl")
joblib.dump(models["Random Forest"], "phishing_rf_model.pkl")
joblib.dump(models["Logistic Regression"], "phishing_lr_model.pkl")
print("\nSaved scaler + 3 models")
