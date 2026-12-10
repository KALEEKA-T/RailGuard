# RailGuard Architecture — Cybersecurity + Cloud + DevOps

## 1. Mission and placement objective

RailGuard is a defensive, web-based digital twin for a fictional railway network. It combines:
- **Cybersecurity:** synthetic telemetry, explainable detection, risk scoring, incident investigation, audit trails, and safe response simulation.
- **Cloud engineering:** Linux compute, network segmentation, least-privilege access, HTTPS, persistent storage, backups, and monitoring.
- **DevOps:** Git-based workflow, automated tests, container builds, CI, repeatable deployment, health checks, and operational runbooks.

The portfolio objective is to demonstrate a complete engineering lifecycle—not merely a dashboard or a deployed Python script.

**Safety boundary:** RailGuard uses fictional assets and synthetic events, plus authorized offline datasets. It must never connect to, scan, command, or modify real railway signalling, train-control, safety, or operational technology (OT) systems. Response playbooks affect simulated state only.

## 2. Architecture decisions

| Decision | Choice | Why |
|---|---|---|
| Application shape | Modular monolith | Easier to build, test, secure, and deploy as a student project; avoids premature microservices |
| Web UI | Streamlit + Plotly | Python-native interactive digital twin |
| Domain logic | Framework-independent Python package | Keeps simulation/detection testable outside the UI |
| Persistence | SQLite locally; durable managed/block storage for cloud deployment | Simple prototype with an explicit persistence plan |
| Detection | Explainable rules + scikit-learn model adapter | Demonstrates hybrid detection and measurable evaluation |
| Deployment | Docker image on an Ubuntu VM (OCI Always Free if eligible/available) | Shows Linux, cloud networking, containers, reverse proxy and operations |
| Edge / TLS | Nginx + HTTPS certificate | Keeps application port private behind a reverse proxy |
| Automation | GitHub Actions | Repeatable CI on every push and pull request |

## 3. Logical architecture

```mermaid
flowchart TB
  U[Analyst / Reviewer] --> HTTPS[HTTPS :443]
  HTTPS --> N[Nginx reverse proxy]
  N --> APP[RailGuard Streamlit application]
  APP --> DOMAIN[Framework-independent domain services]
  SIM[Synthetic scenario simulator] --> ING[Validation and normalization]
  CSV[Authorized offline CSV] --> ING
  ING --> DET[Detection interface]
  DET --> RULE[Rule engine]
  DET --> ML[ML inference adapter]
  RULE --> CORR[Correlation and asset-aware risk]
  ML --> CORR
  CORR --> CASE[Incident and audit service]
  CASE --> DB[(SQLite / persistent volume)]
  CASE --> TWIN[Digital twin state]
  TWIN --> APP
  APP --> PLAY[Simulated response playbooks]
  PLAY --> CASE
  GIT[GitHub repository] --> CI[GitHub Actions CI]
  CI --> IMAGE[Container build]
  IMAGE --> VM[Ubuntu cloud VM]
```

## 4. Application layers

### A. Presentation layer
- Railway topology, asset inventory, scenario controls, playback and event timeline.
- Incident queue and investigation detail.
- Detection comparison and evaluation reports.
- Clear labels for **synthetic**, **imported**, **ground truth**, and **model prediction** data.

### B. Domain layer (no Streamlit imports)
Suggested modules:
- `railguard/models.py`: typed asset, link, event, detection, incident and response models.
- `railguard/twin.py`: topology and simulated state transitions.
- `railguard/simulator.py`: deterministic scenario generation.
- `railguard/ingestion.py`: CSV schema validation and normalization.
- `railguard/detectors/base.py`: common detector interface.
- `railguard/detectors/rules.py`: explainable heuristic rules.
- `railguard/detectors/ml.py`: model loading and inference.
- `railguard/risk.py`: documented, bounded risk calculation.
- `railguard/incidents.py`: incident lifecycle and audit events.
- `railguard/storage.py`: repository abstraction and SQLite implementation.
- `railguard/response.py`: reversible simulated playbooks only.

Keep modules small and avoid putting business logic in `app.py`.

### C. Data and detection flow
1. User starts a named scenario with a reproducibility seed, or imports a permitted CSV.
2. Ingestion validates schema, types, allowed values, size and row count.
3. Normalized events receive provenance and a run ID.
4. Rule and ML detectors evaluate events independently.
5. Correlation groups related detections; risk uses severity, confidence (if calibrated), and fictional asset criticality.
6. Incident service records evidence and changes digital-twin state.
7. User investigates and may execute a clearly labelled simulated response.
8. All actions are auditable and reversible within the simulation.

### D. Cybersecurity research and evaluation
- Begin with transparent rules and synthetic test cases.
- Add NSL-KDD only as a **legacy generic IDS benchmark**, not as railway telemetry.
- Keep official benchmark results separate from generated railway-scenario results.
- Split training/validation/test before preprocessing; fit encoders/scalers on training data only.
- Exclude labels and leakage fields from features.
- Report confusion matrix, per-class precision/recall/F1, macro-F1, detection rate and false-positive rate with explicit denominators.
- Compare rule-only, ML-only and hybrid results; record model version, seed and configuration.

## 5. Cloud deployment architecture

### Target
A single Ubuntu VM on Oracle Cloud Infrastructure Always Free **if the account, region, capacity and current service terms qualify**. Always Free capacity and eligibility are not guaranteed. Do not assume all resources shown in the console are free; verify the cost label before provisioning.

### Request path
Internet → OCI network security rules → VM firewall → Nginx on TCP 80/443 → Docker-published loopback port → Streamlit on 8501.

- Expose only SSH (restricted to the administrator's current IP where practical), HTTP and HTTPS.
- Do not expose Streamlit port 8501 publicly.
- Use SSH keys; disable password SSH login after confirming key access.
- Run the container as a non-root user.
- Keep secrets outside Git and out of Docker image layers.
- Use a persistent volume for SQLite, with scheduled backups and restore testing.
- Configure Nginx TLS, security headers, request limits and access/error logs.
- Configure Docker restart policy and a health check.
- Monitor disk, memory, CPU, service health, certificate expiry and backup age.
- Add cloud budget/cost alerts where available; stop resources if billing is unclear.

### Storage caveat
A container's writable layer is not durable storage. Mount a persistent directory/volume for SQLite and back it up. If multi-user concurrent writes become a requirement, migrate to a managed relational database rather than stretching SQLite.

## 6. DevSecOps controls

| Area | Control | Evidence for portfolio |
|---|---|---|
| Source control | Feature branches, pull requests, reviewed commits | Commit history and PRs |
| CI | Install, lint, test on push/PR | Green GitHub Actions run |
| Dependencies | Pinned/reviewed dependencies; dependency update process | Requirements and CI logs |
| Code quality | Ruff formatting/linting; pytest | CI output |
| Container | Minimal Python base, non-root user, health check | Dockerfile and image |
| Secrets | Environment variables / secret store; never commit secrets | .gitignore and documented setup |
| Network | Least-open ingress; Nginx TLS; private app port | Sanitized network diagram |
| Operations | systemd/Docker restart, logs, backup/restore | Runbook and demo |
| Application | Input validation, upload limits, safe errors | Tests and threat model |

Do not claim a security scan, uptime target, or backup is operational until it has actually been run and evidenced.

## 7. Threat model (prototype)

Assets: synthetic event records, model artifacts, incident database, deployment secrets, cloud VM and GitHub repository.

Threats and mitigations:
- Malicious CSV / parser abuse → strict schema, size and row limits; never execute uploaded content.
- Secrets committed to Git → environment-based secrets, secret scanning, rotate any exposed credentials.
- Unauthorized app access → add authentication before exposing sensitive or write-enabled features publicly.
- Data loss → persistent volume, scheduled backups, restore drills.
- Excessive network exposure → default-deny ingress; only required ports.
- Dependency compromise → reviewed and updated dependencies; CI checks.
- Misleading ML output → explainability, benchmark caveats, held-out evaluation, confidence calibration.
- Unsafe response automation → simulated-only adapter; no shell, firewall, packet or OT actions.

## 8. Non-goals

- No real railway network connectivity or operational control.
- No production-grade railway safety certification.
- No active attack traffic generation or scanning.
- No claim that NSL-KDD validates railway-specific performance.
- No microservices/Kubernetes until measured scale or learning objectives justify them.

## 9. Architecture acceptance criteria

- Domain logic can be tested without launching Streamlit.
- Same scenario name and seed produce the same event sequence.
- Every detection links to evidence, detector identity and asset.
- Simulated response is reversible and has no host/network side effects.
- CI runs tests on every push and pull request.
- Cloud deployment exposes only HTTPS and required administrative access.
- State survives container restart when a persistent volume is mounted.
- Documentation distinguishes implemented features from planned features.
