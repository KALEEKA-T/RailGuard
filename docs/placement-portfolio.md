# RailGuard Placement Portfolio Plan

## Positioning statement

**RailGuard — a cloud-deployed railway cyber-defence digital twin** demonstrates a complete secure software delivery path: synthetic telemetry simulation, explainable intrusion detection, asset-aware incident prioritization, safe response simulation, automated testing, containerization, and hardened cloud deployment.

Target roles:
- Junior Cloud Security Engineer
- DevSecOps / Platform Engineer (entry level)
- SOC Analyst / Detection Engineer
- Junior Cloud / Linux Engineer

## What a reviewer should be able to verify

| Skill area | RailGuard evidence |
|---|---|
| Cybersecurity | Detection rules, event evidence, incident lifecycle, threat model, metrics |
| Cloud | VM provisioning, network rules, TLS, persistent storage, backups |
| DevOps | Git workflow, GitHub Actions, Docker, health checks, release/rollback |
| Linux | SSH keys, permissions, systemd/Docker operations, logs |
| Software engineering | Modular package, schemas, tests, documentation |
| ML literacy | Reproducible train/test pipeline, metrics, benchmark caveats |

## Recommended live demo story (3 minutes)

1. Open the fictional network at baseline.
2. Launch a seeded synthetic reconnaissance or traffic-surge scenario.
3. Step through events and show impacted assets/links.
4. Open an alert and explain the rule evidence and asset criticality.
5. Trigger a **simulated-only** containment playbook.
6. Show the audit record and reset the twin.
7. Briefly show CI passing and the cloud deployment architecture.

## Resume bullet template

Use only after the work is actually completed and measured:

- Built **RailGuard**, a Python-based railway cyber-defence digital twin with deterministic synthetic traffic scenarios, explainable rule-based detection, and asset-aware incident prioritization.
- Containerized and deployed the application to **[verified cloud platform]**, configuring **[verified TLS/network controls]**, persistent storage, and health checks.
- Implemented CI with **[verified tests/lint/build jobs]** and evaluated **[model]** on **[dataset/split]**, achieving **[measured metrics]**.

Do not insert unverified uptime, accuracy, user counts, security claims or cloud costs.

## Evidence checklist

- [ ] Public GitHub repository with meaningful commit history
- [ ] CI workflow and successful run
- [ ] Tests and coverage report
- [ ] Architecture and threat-model documents
- [ ] Screenshots and short demo recording
- [ ] Public HTTPS URL (if deployed)
- [ ] Sanitized cloud network configuration evidence
- [ ] Backup and restore test
- [ ] Reproducible ML evaluation report
- [ ] Runbook and rollback instructions

## Interview preparation

Be ready to explain a request from browser to Streamlit through DNS, HTTPS, Nginx and the application; how OCI ingress rules and the host firewall differ; why port 8501 is not public; how Docker volumes preserve SQLite; how CI prevents broken changes reaching deployment; how false-positive rate differs from precision; and why NSL-KDD is not railway-specific.
