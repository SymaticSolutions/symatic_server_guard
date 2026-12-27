# Security Policy

## Supported versions

Only version **1.0** is currently supported. Upgrade to the latest published version before reporting an issue.

## Reporting a vulnerability

Please do not report exploitable vulnerabilities in a public issue. Use GitHub's **Report a vulnerability** option in this repository's **Security** tab to submit a private vulnerability report.

Include the affected version, operating system, relevant configuration, reproduction steps, and potential impact. Do not include credentials, private keys, or unrelated personal data.

If private vulnerability reporting is unavailable, contact the repository maintainers privately through a verified channel listed on the repository profile. Avoid public disclosure until maintainers have had a reasonable opportunity to investigate and prepare a fix.

## Scope

The scripts require elevated privileges and can terminate processes, block IP addresses, disable services, and move service unit files. Findings and safeguards are heuristic; report issues that could cause unexpected privileged actions or materially weaken those safeguards.
