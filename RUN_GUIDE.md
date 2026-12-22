# Run on a Lenovo Chromebook

## Option A: Linux (Crostini). Best for the demo
1. Settings > About ChromeOS > Developers > Linux development environment > Turn on (takes ~5 min).
2. Upload this zip to "Linux files" in the Files app, then in the Linux terminal:
   sudo apt update && sudo apt install -y python3-pip python3-venv unzip
   unzip phishing_project_fixed.zip && cd fixed
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python app.py
3. Open Chrome and go to http://127.0.0.1:5000  (or http://penguin.linux.test:5000)

Optional retrain (about 1 min): python train.py

## Option B: No install. Google Colab
Open colab.research.google.com, upload the files, then in a cell:
   !pip install flask pyngrok xgboost scikit-learn
   !python train.py
and use the notebook's Gradio cell (original notebook) for a public link.

## Troubleshooting
- "No module named X": activate venv first (source venv/bin/activate).
- Port busy: change port=5000 in app.py.
- Pickle version warning: run python train.py to regenerate the .pkl files.
