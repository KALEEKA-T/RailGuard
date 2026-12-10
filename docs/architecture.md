# RailGuard System Architecture

## 1. Purpose and scope

RailGuard is a web-based digital twin for a fictional railway network, coupled to a defensive intrusion-detection research pipeline. It is intended for education, demonstration, and reproducible experiments.

The twin models assets and communication relationships. It does **not** model real interlocking logic, train movement authority, signalling safety constraints, or physical control. No connection to live railway OT is in scope.

## 2. Architectural principles

1. **Simulation first:** all interactive scenarios use synthetic records and in-memory or local persisted state.
2. **Read-only external data:** offline datasets can be imported for analysis; no packet capture or active network probing is required.
3. **Explainability:** every rule alert includes the rule name and supporting fields. ML predictions include model/version metadata and confidence where available.
4. **Separation of concerns:** topology, simulation, detection, risk, incidents, and UI are separate modules.
5. **Reproducibility:** scenarios have seeds and configuration snapshots; experiments record dataset split and model parameters.
6. **Fail safe:** simulated response actions never execute operating-system commands, firewall changes, or network controls.

## 3. High-level component view

```mermaid
flowchart TB
  U[Web User] --> UI[Streamlit Digital Twin UI]
  UI --> SIM[Scenario Simulator]
  UI --> ING[Ingestion and Validation]
  SIM --> ING
  DS[Authorized Offline CSV Dataset] --> ING
  ING --> N[Normalized Telemetry Records]
  N --> RULE[Rule Detection Engine]
  N --> ML[ML Inference Adapter]
  RULE --> CORR[Correlation and Risk Engine]
  ML --> CORR
  CORR --> INC[Incident Service]
  INC --> DB[(SQLite Repository)]
  INC --> TWIN[Digital Twin State]
  TWIN --> UI
  UI --> RESP[Simulated Response Playbooks]
  RESP --> INC
```

## 4. Logical modules

### 4.1 Web presentation
- Interactive fictional railway topology with assets and communication links.
- Scenario controls: scenario type, event volume, random seed, and playback/reset.
- Asset detail panel: asset type, criticality, current simulated state, and linked incidents.
- Investigation view: alert evidence, rule rationale, timestamps, and event history.
- Evaluation view: model metrics and confusion matrix, clearly labelled by dataset.

### 4.2 Digital twin domain model
Each asset has:
- Stable ID and display name
- Type (station, depot, gateway, service, operations hub)
- Criticality (low, medium, high, critical)
- Fictional zone/location
- Status (healthy, degraded, isolated — simulated only)
- Connected asset IDs

Each communication link has:
- Stable ID, source asset, destination asset
- Protocol label for display
- Simulated health and event annotations

Topology is configuration data, not discovered from a real network.

### 4.3 Scenario simulator
- Generates deterministic synthetic flow records using a configurable seed.
- Associates records with fictional assets and topology links.
- Supports normal and attack-like scenario profiles (DoS, Probe, R2L, U2R).
- Emits events to the same normalized schema used by offline CSV ingestion.
- Does not open sockets, craft packets, or transmit traffic.

### 4.4 Telemetry ingestion and normalization
- Accept simulator records and validated CSV imports.
- Validate required fields, data types, timestamps, and allowed protocol/category values.
- Normalize names and missing values; reject malformed rows with actionable errors.
- Attach provenance: simulator run ID or imported dataset identifier.
- Preserve ground-truth labels separately from predicted labels to prevent leakage.

### 4.5 Detection layer
A common detector interface returns:
- Predicted category
- Alert/no-alert decision
- Confidence or score (when meaningful)
- Rule/model identifier and version
- Explanation/evidence fields

**Rule engine:** transparent threshold and sequence heuristics for synthetic scenarios.

**ML adapter:** baseline Random Forest first; later compare Isolation Forest or other justified models. Training, validation, and test data must be separated. Fit preprocessing only on training data. Do not use target labels as input features.

### 4.6 Risk and correlation
Risk combines detector severity, confidence (where calibrated), asset criticality, and repeated related events. The score must be documented and bounded. It is a prioritization aid, not a probability of real-world harm.

Initial conceptual formula:

`risk = min(100, severity_base × criticality_weight × confidence_factor)`

Store the component values so an analyst can understand the final score.

### 4.7 Incident service and persistence
SQLite tables planned:
- `simulation_runs`: seed, scenario configuration, start/end time
- `assets`: topology metadata and simulated status
- `events`: normalized telemetry and provenance
- `detections`: detector output, evidence, version
- `incidents`: lifecycle state, owner, priority, timestamps
- `response_actions`: simulated action, actor, result, audit timestamp
- `experiments`: dataset, split, model configuration, metrics

Use parameterized SQL and schema migrations. Do not store credentials or sensitive real network data.

### 4.8 Simulated response
Response playbooks can:
- Mark a fictional asset as `isolated` in twin state.
- Add a simulated block rule to the scenario's policy state.
- Create an escalation task or incident note.
- Restore the simulated asset during reset.

Every action must be previewable, logged, reversible within the simulation, and visibly labelled **SIMULATED**. No shell commands, host firewall changes, or real network actions.

### 4.9 Evaluation
For each dataset/split report:
- Confusion matrix
- Per-class precision, recall, and F1
- Macro and weighted averages
- Detection rate / recall with a clearly defined denominator
- False positive rate with a clearly defined denominator
- Training and inference time where measured

NSL-KDD is a legacy generic IDS benchmark, not railway telemetry. Publish its results separately from generated railway scenario tests. Avoid claiming real railway detection accuracy.

## 5. Data flow

1. User selects a synthetic scenario or uploads an authorized CSV.
2. Ingestion validates and normalizes records.
3. Simulator run metadata and event provenance are attached.
4. Rule and (when trained) ML detectors score records independently.
5. Correlation groups related detections and calculates asset-aware risk.
6. Incident service persists evidence and updates the twin's simulated state.
7. Web UI refreshes topology, incident queue, and asset detail views.
8. User may trigger a simulated response playbook; the action is audited and reversible.

## 6. Technology and deployment

Initial implementation: Python modular monolith, Streamlit UI, Pandas/NumPy, scikit-learn, Plotly, SQLite, and Pytest. Keep domain logic independent from Streamlit so a future API/UI migration remains possible.

Deployment target for the prototype: a low-cost or free web host with ephemeral-storage limitations understood. If persistent SQLite storage is unavailable, use a managed database or clearly state that demo state resets on restart. Do not put secrets in source control.

## 7. Security and safety controls

- No live railway network integration.
- No active scanning, exploitation, packet injection, or traffic generation on real networks.
- Uploaded CSV size/type/row limits and strict schema validation.
- No execution of uploaded content.
- No secrets or personal data in demo datasets.
- Simulated response only; no host/network side effects.
- Clear banners distinguishing synthetic, imported, predicted, and ground-truth data.
- Audit all scenario and response actions.

## 8. Key architecture decisions

- **Modular monolith before microservices:** simplest reliable delivery path for a student/portfolio prototype.
- **Streamlit for first web release:** rapid interactive visualization and Python integration.
- **Plotly for topology:** interactive graph-like layout without introducing a separate frontend stack in the first milestone.
- **SQLite for local prototype:** simple reproducible persistence; replace if deployment needs durable multi-user storage.
- **Synthetic railway scenarios plus separate NSL-KDD evaluation:** avoid presenting generic benchmark performance as railway-specific validation.
