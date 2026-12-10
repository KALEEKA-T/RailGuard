# RailGuard
## Intelligent Railway Network Cyber Defence Platform

RailGuard is a **web-based digital twin and cyber-defence simulator** for a fictional railway environment. It lets a user explore railway assets and network links, generate controlled traffic scenarios, observe simulated cyber incidents, and understand how asset criticality changes risk.

This is a defensive research and portfolio project. The digital twin is a visualization of a fictional environment, not a replica of a real railway control system.

> **Safety boundary:** RailGuard operates only on synthetic data and authorized offline datasets. It does not connect to, scan, or control live railway signalling, train-control, safety, or operational technology (OT) networks. Automated actions, when implemented, will change simulated state only.

## Product direction

The primary experience is an interactive **Railway Digital Twin** rather than a conventional KPI dashboard:

1. **Explore the network:** view fictional stations, depots, gateways, services, and communication links.
2. **Run a scenario:** generate normal traffic or controlled attack-like events in the simulator.
3. **Observe impact:** see simulated assets and links change state as detections are raised.
4. **Investigate:** inspect the evidence, detection rationale, event timeline, and asset context.
5. **Learn and evaluate:** compare rule-based and ML detection, then measure performance on labelled datasets.

## Current interactive simulator

The web app includes fictional railway topology, selectable synthetic scenario profiles, reproducible seeds, step-by-step playback, run-all and reset controls, per-asset risk/status updates, and an event timeline. State is held in the Streamlit session and is reset when the session is reset.

## Placement focus

RailGuard is being developed to demonstrate **Cybersecurity + Cloud + DevOps** skills through a single end-to-end project. See [Placement Portfolio Plan](docs/placement-portfolio.md), [System Architecture](docs/architecture.md), and [Implementation Roadmap](docs/roadmap.md). The target cloud deployment is an Ubuntu VM on OCI Always Free only if current account/region eligibility and capacity allow; no cloud deployment is claimed complete yet.

## Core capabilities and planned modules

| Module | Responsibility |
|---|---|
| Digital Twin UI | Interactive map-like topology, asset status, link state, event overlays |
| Scenario Simulator | Reproducible synthetic flows and scenario playback |
| Telemetry Pipeline | Input validation, normalization, timestamps, dataset adapters |
| Detection Service | Explainable rules and ML inference behind a common interface |
| Risk Engine | Severity plus simulated asset criticality and confidence |
| Incident Service | Incident lifecycle, evidence, audit trail, SQLite persistence |
| Response Simulator | Safe playbooks that alter simulated state only |
| Evaluation Lab | Confusion matrix, precision, recall, F1, detection rate, false-alarm rate |
| Reporting | Exportable incident and experiment reports |

## Target architecture

See [Architecture](docs/architecture.md) for the component model, data flow, trust boundaries, and technology choices.

```text
Synthetic Scenario / Offline Dataset
                |
        Ingestion & Validation
                |
       Normalized Event Stream
                |
       +--------+---------+
       |                  |
  Rule Detector      ML Detector
       |                  |
       +--------+---------+
                |
       Correlation & Risk Engine
                |
       Incident / State Store
                |
       +--------+---------+
       |                  |
 Digital Twin UI    Investigation UI
       |
 Simulated Response Playbooks
```

## Technology stack

- **Python** — simulation, detection, evaluation, and backend logic
- **Streamlit** — web application and interactive digital twin interface
- **Pandas / NumPy** — telemetry processing
- **scikit-learn** — baseline ML models and evaluation
- **Plotly** — interactive network topology and time-series visualization
- **SQLite** — local incident and simulation-state persistence
- **Pytest** — automated tests

The first release is intentionally a modular monolith. A distributed microservice architecture would add operational complexity before it is justified.

## Quick start

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Kali/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Dataset strategy

RailGuard does not bundle NSL-KDD. If used, download it from a trusted research source and keep the training and test files under `data/` locally. Do not assume NSL-KDD represents railway traffic: it is a legacy, generic intrusion-detection benchmark. Report benchmark results separately from synthetic railway scenario results. Never mix synthetic test records into the benchmark test split.

## Initial scenario categories

- **DoS-like:** unusually high packet or connection volume
- **Probe-like:** rapid connection fan-out
- **R2L-like:** repeated failed authentication attempts
- **U2R-like:** unexpected privilege transition in simulated event metadata
- **Normal:** no configured detection rule triggered

These are educational heuristics, not proof of compromise or validated railway attack signatures.

## Repository layout

```text
RailGuard/
├── app.py
├── railguard/
│   └── twin.py
├── docs/
│   ├── architecture.md
│   ├── roadmap.md
│   └── placement-portfolio.md
├── tests/
│   └── test_twin.py
├── deploy/
│   └── oracle-cloud/
│       ├── README.md
│       └── nginx-railguard.conf
├── .github/workflows/ci.yml
├── Dockerfile
├── .dockerignore
├── requirements.txt
└── .gitignore
```

## Roadmap

See [Implementation Roadmap](docs/roadmap.md). Work is staged so that the digital twin and simulator are reliable before ML, incident workflows, and simulated response are added.

## Responsible use

Use only the included simulator, authorized lab data, or datasets you are permitted to analyze. Do not direct scans, exploit attempts, or test traffic at production railway infrastructure. No feature in this project should be represented as safety-certified or suitable for operational railway deployment.
