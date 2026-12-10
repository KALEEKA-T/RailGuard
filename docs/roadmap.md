# RailGuard Implementation and Placement Roadmap

## Outcome

Build and demonstrate one end-to-end defensive engineering product: a fictional railway digital twin that simulates telemetry, detects suspicious patterns, manages incidents, and is securely deployed through an automated DevSecOps workflow.

The target role family is **Cybersecurity + Cloud + DevOps**. Prioritize working evidence over feature count.

## Phase 0 — Baseline and engineering hygiene

**Deliverables**
- [ ] Confirm clean clone and repeatable local setup.
- [ ] Organize domain logic into a framework-independent `railguard/` package.
- [ ] Add typed schemas and input validation.
- [ ] Add Ruff lint/format configuration and pytest baseline.
- [ ] Add GitHub Actions CI for install + lint + tests.
- [ ] Add contribution, environment and secret-handling instructions.

**Acceptance evidence:** clean CI run from a fresh clone; no secrets in repository.

## Phase 1 — Digital twin and scenario engine

**Deliverables**
- [ ] Typed fictional railway assets and communication links.
- [ ] Interactive topology with selected-asset details.
- [ ] Deterministic normal, DoS-like, Probe-like, R2L-like and U2R-like scenarios.
- [ ] Event-by-event playback and reset.
- [ ] Propagate simulated impact across connected links using a documented graph rule.
- [ ] Record scenario ID, seed, event timestamps and asset transitions.

**Acceptance evidence:** recorded demo showing baseline → scenario → affected assets/links → reset. All records visibly labelled synthetic.

## Phase 2 — Cybersecurity detection and incident workflow

**Deliverables**
- [ ] Common detector interface and normalized event schema.
- [ ] Explainable rule detections with evidence.
- [ ] Asset criticality-aware, bounded risk score with component breakdown.
- [ ] Correlation/deduplication and incident lifecycle.
- [ ] SQLite persistence, migrations and audit log.
- [ ] Incident investigation view and exportable incident report.
- [ ] Reversible simulated response playbooks only.

**Acceptance evidence:** a scenario produces a traceable alert → incident → simulated response → audit history.

## Phase 3 — ML research and measurement

**Deliverables**
- [ ] Authorized offline dataset loader with strict schema and limits.
- [ ] NSL-KDD preprocessing pipeline with leakage-safe train/test separation.
- [ ] Random Forest baseline and saved model metadata.
- [ ] Rule-only vs ML-only vs hybrid comparison.
- [ ] Confusion matrix, per-class precision/recall/F1, macro-F1, detection rate, false-positive rate and inference time.
- [ ] Separate benchmark report from synthetic railway scenario report.

**Acceptance evidence:** reproducible experiment command and report; no railway-specific accuracy claim from NSL-KDD.

## Phase 4 — Containerization and CI/CD

**Deliverables**
- [ ] Dockerfile using a supported Python image and non-root runtime user.
- [ ] Docker health check and graceful restart behaviour.
- [ ] GitHub Actions: tests, lint, build container on push/PR.
- [ ] Add dependency review/update workflow.
- [ ] Document image tagging and release process.
- [ ] Optional: publish image to GitHub Container Registry only after CI is green.

**Acceptance evidence:** image builds reproducibly; local Docker run passes health check; CI logs linked in README.

## Phase 5 — Cloud and operational security

**Target:** OCI Ubuntu VM on Always Free resources only if currently eligible and available. Verify pricing/eligibility in the account before creating resources; free capacity is not guaranteed.

**Deliverables**
- [ ] Provision VM with SSH key and least-open network rules.
- [ ] Restrict SSH ingress to administrator IP where practical.
- [ ] Install Docker and configure non-root operational access.
- [ ] Deploy versioned image with persistent data volume.
- [ ] Configure Nginx reverse proxy and HTTPS.
- [ ] Keep app port 8501 private; expose only 80/443 and required SSH.
- [ ] Configure restart policy, health checks and log rotation.
- [ ] Add backup schedule and perform a restore test.
- [ ] Add resource, certificate and service monitoring.
- [ ] Document rollback and recovery procedures.
- [ ] Verify cost labels and configure cost alerts; never assume a resource is free without checking.

**Acceptance evidence:** public HTTPS demo; sanitized architecture/security-group screenshots; service survives VM/container restart; restore test recorded.

## Phase 6 — Portfolio and interview readiness

**Deliverables**
- [ ] README with architecture, features, setup, screenshots and demo URL.
- [ ] 2–3 minute demo video: topology, attack-like simulation, detection, investigation, simulated containment, reset.
- [ ] Threat model and security controls.
- [ ] CI badge and test evidence.
- [ ] Deployment runbook and incident-response runbook.
- [ ] ML experiment report with limitations.
- [ ] Resume bullets using measured, verifiable outcomes.
- [ ] Interview notes explaining design trade-offs and failure scenarios.

**Acceptance evidence:** a reviewer can clone or open the demo, reproduce a scenario, inspect an incident, and understand how it is deployed and secured.

## Suggested 6-week schedule

| Week | Main focus | Demonstrable result |
|---|---|---|
| 1 | Domain models, twin, simulator, tests | Repeatable digital twin demo |
| 2 | Detection, risk, incident workflow | Traceable alert-to-incident flow |
| 3 | ML pipeline and evaluation | Reproducible model comparison |
| 4 | Docker, CI, quality gates | Green CI and working container |
| 5 | OCI VM, TLS, hardening, persistence | Secure public deployment |
| 6 | Monitoring, recovery, docs, demo | Placement-ready portfolio package |

Adjust the pace to available study hours; do not skip tests or security controls to meet the calendar.

## Definition of done

A feature is done only when:
1. It works from a clean checkout.
2. Core behaviour has automated tests.
3. Errors and empty states are handled.
4. Documentation matches actual behaviour.
5. No secrets are committed.
6. It introduces no live railway connectivity or real response side effects.
7. Claims are supported by test, deployment or experiment evidence.

## Interview topics this project should prepare you to explain

- TCP/IP, DNS, HTTP/HTTPS, ports, reverse proxies and firewalls.
- Linux users, permissions, processes, systemd, logs and SSH hardening.
- Detection engineering, false positives/negatives, precision/recall and dataset leakage.
- Asset criticality, threat modelling, incident lifecycle and auditability.
- Docker images/containers/volumes, CI pipelines, health checks and rollback.
- Cloud networking, least privilege, persistence, backups, monitoring and cost controls.
- Why a modular monolith was chosen over microservices for this project.
