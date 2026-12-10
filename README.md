# RailGuard
## Intelligent Railway Network Intrusion Detection System

RailGuard is a defensive cybersecurity research prototype for monitoring **simulated railway network traffic**. It combines explainable rule-based detection with a machine-learning pipeline, then prioritizes alerts using railway asset criticality.

> **Safety boundary:** RailGuard is designed for offline datasets and an isolated simulator. It does not connect to, scan, or control live railway signalling, train-control, or operational technology (OT) networks.

### Core capabilities
- Generate reproducible synthetic railway telemetry and network-flow records.
- Detect suspicious activity with transparent rules.
- Train and evaluate a Random Forest classifier when a labelled CSV dataset is supplied.
- Classify traffic into Normal, DoS, Probe, R2L, and U2R categories where labels support those classes.
- Prioritize incidents using severity and simulated asset criticality.
- Review events in a Streamlit SOC dashboard.
- Persist generated events and alerts locally with SQLite.

### Architecture
```text
Synthetic traffic / NSL-KDD CSV
            |
     Validation & preprocessing
            |
   +--------+---------+
   |                  |
Rule engine      ML classifier
   |                  |
   +--------+---------+
            |
  Asset-aware risk scoring
            |
      SQLite incident store
            |
      Streamlit SOC UI
```

### Quick start
Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Kali/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Dataset use
RailGuard does not bundle NSL-KDD. Download it from a trusted research source and place the training CSV at `data/NSL_KDD_Train.csv` and the test CSV at `data/NSL_KDD_Test.csv`. Do not assume NSL-KDD represents railway traffic: it is a legacy, generic intrusion-detection benchmark. Report its results separately from the synthetic railway scenario results.

The initial dashboard runs without a dataset using generated demo traffic. ML training is enabled only when a compatible labelled CSV is present.

### Detection categories
- **DoS:** denial-of-service-like activity.
- **Probe:** reconnaissance or scanning-like activity.
- **R2L:** remote-to-local access attempt.
- **U2R:** user-to-root privilege escalation attempt.
- **Normal:** no attack label.

### Project structure
```text
RailGuard/
├── app.py
├── railguard/
│   ├── __init__.py
│   ├── detector.py
│   └── simulator.py
├── tests/
│   └── test_detector.py
├── data/                 # local datasets; not committed
├── requirements.txt
└── .gitignore
```

### Current status
Initial foundation: simulator, explainable rules, risk scoring, dashboard, and unit tests. Dataset-specific model training and rigorous benchmark reporting are subsequent milestones.

### Responsible use
Use only the included simulator, authorized lab data, or datasets you are permitted to analyze. Never direct testing traffic at production railway infrastructure.
