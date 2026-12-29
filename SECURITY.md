# Security policy

The current 2.3.x pilot accepts security fixes. Use GitHub's private vulnerability reporting option if available. Otherwise request a private contact channel from the maintainer without posting details. Never post credentials, invitations, QR codes, logs containing secrets or real schedules.

Use dedicated OS permissions, a trusted TLS reverse proxy and firewall rules limited to approved campus clients. Restrict the backend to loopback. Replace the sample hostname, private IP, subnet and certificate paths. Verify that the proxy overwrites X-SIT-IP. Restrict access to the application folder and backups. SQLite holds authenticator secrets and ticket text. Use disk encryption and test restore procedures. Avoid public internet exposure.

