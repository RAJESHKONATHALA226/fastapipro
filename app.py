from flask import Flask, render_template, request
import os, joblib, pandas as pd
from features import extract, FEATURES

app = Flask(__name__)
here = os.path.dirname(os.path.abspath(__file__))
scaler = joblib.load(os.path.join(here, "scaler.pkl"))
model = joblib.load(os.path.join(here, "phishing_xgb_model.pkl"))

def predict_url(url):
    df = pd.DataFrame([extract(url)], columns=FEATURES)
    X = scaler.transform(df)
    proba = float(model.predict_proba(X)[0][1])          # P(phishing)
    label = "Phishing" if proba >= 0.5 else "Legitimate"
    conf = round(max(proba, 1 - proba) * 100, 1)
    return label, conf

@app.route("/", methods=["GET", "POST"])
def home():
    result, conf = "", None
    if request.method == "POST":
        url = (request.form.get("url_input") or "").strip()
        if url:
            result, conf = predict_url(url)
    return render_template("index.html", result=result, confidence=conf)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
