# Contributing

Thanks for helping improve Symatic Server Guard.

## Before contributing

- Search existing issues and pull requests before opening a new one.
- For security vulnerabilities, follow [SECURITY.md](SECURITY.md) instead of filing a public issue.
- Keep changes focused and explain their operational impact, especially if they affect process termination, Firewalld, or systemd.

## Local validation

Run these checks from the repository root:

```bash
python3 -m py_compile symatic_guard symatic_cpu_reaper
python3 -m unittest discover -s tests -v
```

Tests must not require root privileges, modify host firewall rules, kill processes, or alter systemd units. Do not validate destructive behavior against a production system.

## Pull requests

Include:

- A concise description of the change and the problem it addresses.
- Tests or checks performed.
- Any configuration, compatibility, or operational risks.
- README or changelog updates when user-visible behavior changes.

Use the existing style and avoid adding dependencies unless they are necessary.
