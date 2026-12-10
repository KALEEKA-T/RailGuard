# Oracle Cloud VM Deployment Runbook (planned target)

This runbook describes the intended deployment path. It does not mean a cloud VM has already been created or the app deployed.

## Before provisioning

1. Create/verify an OCI account and inspect the current Always Free eligibility and regional capacity.
2. In the OCI console, verify each resource is explicitly marked Always Free before creating it. Free capacity is not guaranteed; do not proceed if pricing is unclear.
3. Choose an Ubuntu image and a minimal VM shape that is currently eligible.
4. Create an SSH key pair and keep the private key local. Never commit it.
5. Configure network ingress for SSH from your trusted IP, plus TCP 80 and 443. Do not allow public ingress to 8501.
6. Record the VM public IP and region; do not publish private keys or account identifiers.

## VM hardening checklist

- Apply OS security updates.
- Create a non-root deployment user with narrowly scoped Docker permissions.
- Use SSH key authentication; confirm key login before disabling password authentication.
- Restrict SSH source IP where practical.
- Enable host firewall with default-deny inbound policy; allow only required ports.
- Keep OCI network security rules and host firewall rules consistent.
- Install Docker Engine from the official Docker repository.
- Configure time synchronization and log rotation.

## Build and run

From a trusted clone of the repository:

```bash
docker build -t railguard:local .
mkdir -p "$HOME/railguard-data"
docker run -d --name railguard \
  --restart unless-stopped \
  -p 127.0.0.1:8501:8501 \
  -v "$HOME/railguard-data:/app/data" \
  railguard:local
docker ps
docker logs --tail 100 railguard
```

The bind mount keeps application data outside the container layer. Confirm the app's database path is configured under `/app/data` before relying on persistence. Never mount secrets into a public image.

## Nginx and HTTPS

1. Install Nginx.
2. Copy `deploy/oracle-cloud/nginx-railguard.conf` to the Nginx sites configuration.
3. Replace the example hostname with a domain you control.
4. Point DNS A/AAAA records to the VM.
5. Obtain a certificate using a trusted ACME client such as Certbot.
6. Configure HTTP-to-HTTPS redirect and a TLS server block.
7. Verify the site externally; confirm 8501 is still not publicly reachable.

A domain is required for a conventional trusted public HTTPS certificate. If no domain is available, use a temporary demo URL/tunnel only with its own security review; do not expose an unauthenticated write-enabled app.

## Operations and recovery

- Configure Docker restart policy and inspect `docker logs`.
- Monitor VM memory, disk, CPU, service health and TLS certificate expiry.
- Back up the persistent data directory on a schedule.
- Perform a restore test into a separate directory before claiming backups work.
- Keep deployment image tags/version numbers and a rollback command.
- Update dependencies and rebuild/redeploy only after CI passes.

## Security notes

- Never commit SSH keys, OCI credentials, environment files, database files or real telemetry.
- Do not use real railway telemetry or connect the app to operational systems.
- Add authentication and authorization before enabling multi-user write operations.
- Keep Streamlit port 8501 bound to loopback behind Nginx.
- Always verify current OCI pricing/Always Free labels before provisioning.
