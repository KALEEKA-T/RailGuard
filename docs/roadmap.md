# RailGuard Implementation Roadmap

## Product objective

Deliver a web-based digital twin that makes a fictional railway network explorable, supports repeatable cyber-traffic scenarios, shows detection impact on simulated assets, and provides evidence-backed investigation. The digital twin is the main user experience; charts and metrics support it rather than define it.

## Milestones

### M0 — Repository and engineering baseline
- [x] Create public GitHub repository.
- [x] Add initial synthetic traffic generator and rule detector.
- [x] Add initial unit tests.
- [x] Document target architecture and staged delivery.
- [ ] Add CI workflow, formatting, type checks, and coverage.
- [ ] Establish versioned configuration and schema validation.

**Exit criteria:** clean install, repeatable tests, documented commands.

### M1 — Digital twin foundation
- [ ] Define typed asset and communication-link models.
- [ ] Create fictional railway topology configuration.
- [ ] Render interactive topology in the web app.
- [ ] Select an asset to inspect metadata, criticality, links, and state.
- [ ] Add healthy/degraded/alert state legend.
- [ ] Add reset-to-baseline control.

**Exit criteria:** user can explore the fictional network and understand its assets and links without reading raw logs.

### M2 — Scenario simulation and playback
- [ ] Add scenario profiles: normal, DoS-like, Probe-like, R2L-like, U2R-like.
- [ ] Add deterministic seed and scenario run ID.
- [ ] Associate simulated flows with topology links and target assets.
- [ ] Add play, pause, step, and reset controls (or a simple event-by-event replay first).
- [ ] Display event timeline and affected asset overlay.
- [ ] Test deterministic output and topology association.

**Exit criteria:** a user can launch a scenario and observe reproducible simulated events affect the twin.

### M3 — Detection and risk engine
- [ ] Formalize a detector interface and structured detection schema.
- [ ] Expand explainable rules and test boundary conditions.
- [ ] Add event correlation and deduplication.
- [ ] Define documented risk formula and component breakdown.
- [ ] Show why an asset's simulated risk changed.
- [ ] Add detector unit and integration tests.

**Exit criteria:** each alert links to evidence, detector rationale, and asset context.

### M4 — Incident investigation and simulated response
- [ ] Add SQLite schema and migrations.
- [ ] Persist runs, events, detections, incidents, and response audit records.
- [ ] Add incident lifecycle: new, investigating, contained (simulated), resolved.
- [ ] Add incident detail page with timeline and evidence.
- [ ] Add previewable simulated playbooks (isolate asset, simulated block, escalate).
- [ ] Ensure every response is reversible and has no real system side effects.

**Exit criteria:** user can investigate an alert, run a safe simulated playbook, and review the audit trail.

### M5 — ML and dataset evaluation
- [ ] Add NSL-KDD-compatible preprocessing adapter.
- [ ] Validate feature schema and categorical encoding.
- [ ] Train a baseline Random Forest using training data only.
- [ ] Evaluate only on held-out test data.
- [ ] Report confusion matrix, per-class precision/recall/F1, macro F1, detection rate, false-positive rate, and runtime.
- [ ] Compare rule-only, ML-only, and hybrid approaches.
- [ ] Keep generic NSL-KDD benchmark results separate from synthetic railway scenario results.
- [ ] Record model version and experiment configuration.

**Exit criteria:** repeatable experiment reports with no test-set leakage and clearly stated dataset limitations.

### M6 — Product hardening and release
- [ ] Add CSV import limits and robust validation.
- [ ] Add app-level error handling and empty states.
- [ ] Add accessibility checks and responsive layout.
- [ ] Add CI test workflow and dependency review.
- [ ] Add screenshots/GIF of the digital twin using synthetic data.
- [ ] Deploy a demo with explicit data persistence limitations.
- [ ] Write demo walkthrough and threat-model limitations.

**Exit criteria:** a reviewer can install or open the demo, run a scenario, inspect an incident, and reproduce the documented evaluation.

## Suggested delivery order

Prioritize M1 → M2 → M3 → M4 → M5 → M6. Do not spend time on a polished metrics dashboard before the topology, scenario playback, and investigation workflow are useful.

## Definition of done

A milestone is complete only when:
1. Its acceptance criteria are demonstrated in the app.
2. Automated tests cover core domain behavior.
3. Documentation and screenshots match the implementation.
4. No live railway connectivity or real response side effects have been introduced.
5. Claims about ML performance are backed by a reproducible held-out evaluation.
