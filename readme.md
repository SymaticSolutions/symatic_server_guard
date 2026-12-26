# Symatic Server Guard

Symatic Server Guard is a root-oriented Linux server security and resource-monitoring toolkit.

It contains:

- `symatic_guard`: interactive and daemon-based checks for network connections, SSH authentication spikes, systemd services, CPU and memory use, fileless processes, suspicious paths, and sustained high CPU use.
- `symatic_cpu_reaper`: a standalone systemd-managed process that detects and terminates suspicious or sustained high-CPU processes.
- `symatic_cpu_reaper.service`: the systemd unit used to run the CPU reaper continuously.

The scripts write UTC timestamped events to `/var/log/symatic_guard.log` and `/var/log/symatic_cpu_reaper.log`.

## Features

### Symatic Guard

- Detects established external TCP/UDP connections and fileless processes.
- Checks SSH authentication failures in `/var/log/auth.log`, `/var/log/secure`, or journald.
- Warns when core services are inactive and red-flags configured services that are active.
- Tracks long-running processes with high CPU, high memory use, fileless executables, or paths in `/tmp`, `/var/tmp`, or `/dev/shm`.
- Tracks sustained CPU use across multiple scans.
- Protects active SSH login IP addresses, loopback/link-local addresses, configured green IPs and CIDRs.
- Supports temporary or permanent Firewalld rich-rule blocks.
- Supports manually or automatically red-flagging IP addresses with TTL expiry.
- Can quarantine a systemd service unit by stopping and disabling it and moving its unit file to `/root/symatic_guard_quarantine`.
- Provides interactive actions to inspect findings, block or green-flag IPs, remove flags, kill a PID, quarantine a unit, and tail the log.

### Symatic CPU Reaper

- Polls processes periodically with `ps`.
- Protects configured system services and command-line prefixes.
- Immediately SIGKILLs processes that are fileless or match a configured miner signature.
- Terminates processes that exceed the CPU threshold for the configured minimum age and required consecutive samples.
- Uses SIGTERM and then SIGKILL when a process is not in a suspicious temporary/shared-memory location.
- Uses SIGKILL immediately for a high-CPU process running from a suspicious temporary/shared-memory location.

## Requirements

- Linux with Python 3.
- Root access. Network blocking, process termination, service quarantine, and systemd installation require elevated permissions.
- Systemd for the included CPU reaper service unit.
- Firewalld for IP blocking and for the included green/red IP workflows.
- The following commands: `ps`, `ss`, `systemctl`, `firewall-cmd`, `grep`, `tail`, `who`, and, where applicable, `journalctl`.
- `/var/log/auth.log` or `/var/log/secure` for authentication-log checks. If neither exists, `symatic_guard` falls back to `journalctl -u sshd`.

The scripts are designed primarily for servers that use Firewalld and systemd. They are not drop-in replacements for a supported endpoint protection platform or a host intrusion detection system.

## Installation

### 1. Review and test the scripts

Review the source and default protected lists before installing it:

```bash
sudo less {project_directory}/symatic_server_guard/symatic_guard
sudo less {project_directory}/symatic_server_guard/symatic_cpu_reaper
sudo less {project_directory}/symatic_server_guard/symatic_cpu_reaper.service
```

### 2. Install Symatic Guard

```bash
sudo install -o root -g root -m 0755 \
  {project_directory}/symatic_server_guard/symatic_guard \
  /usr/local/bin/symatic_guard
```

On its first run, Symatic Guard creates:

- `/var/lib/symatic_guard/flags.json`
- `/var/lib/symatic_guard/ptr_cache.json`
- `/root/symatic_guard_quarantine`
- `/var/log/symatic_guard.log`

Review `/var/lib/symatic_guard/flags.json` before enabling automatic blocking or CPU reaping.

### 3. Install the CPU Reaper

```bash
sudo install -o root -g root -m 0755 \
  {project_directory}/symatic_server_guard/symatic_cpu_reaper \
  /usr/local/bin/symatic_cpu_reaper

sudo install -o root -g root -m 0644 \
  {project_directory}/symatic_server_guard/symatic_cpu_reaper.service \
  /etc/systemd/system/symatic-cpu-reaper.service

sudo systemctl daemon-reload
sudo systemctl enable symatic-cpu-reaper.service
```

Do not start the reaper until the configuration is reviewed. The defaults are:

| Setting | Default |
|---|---:|
| Poll interval | 60 seconds; minimum 15 seconds |
| Minimum process age | 300 seconds |
| CPU threshold | 85% |
| Required CPU samples | 5 |
| Termination grace period | 3 seconds |
| Fileless process handling | Enabled |

Create or edit `/etc/symatic_cpu_reaper.json` as needed:

```json
{
  "poll_interval_seconds": 60,
  "min_age_seconds": 300,
  "cpu_threshold": 85.0,
  "samples_required": 5,
  "kill_grace_seconds": 3,
  "kill_fileless_immediately": true,
  "green_procs": [],
  "protected_cmdline_prefixes": [],
  "miner_comm_patterns": []
}
```

An incomplete JSON object can replace individual defaults; omit keys that should retain their default values. Invalid JSON disables the user configuration and logs a warning while continuing with defaults.

Then start and verify the service:

```bash
sudo systemctl start symatic-cpu-reaper.service
sudo systemctl status symatic-cpu-reaper.service
sudo tail -n 50 /var/log/symatic_cpu_reaper.log
```

Stop or disable it when troubleshooting:

```bash
sudo systemctl stop symatic-cpu-reaper.service
sudo systemctl disable symatic-cpu-reaper.service
```

## How to Use

### Interactive scan

Run Symatic Guard interactively:

```bash
sudo /usr/local/bin/symatic_guard
```

The menu refreshes findings and provides these actions:

- `i`: inspect an item and optionally red-flag, green-flag, remove a flag, or kill its PID.
- `r`: red-flag and permanently block an IP.
- `g`: green-flag an IP.
- `u`: remove an IP from the green/red lists and optionally remove its Firewalld rule.
- `q`: add a unit to red units and quarantine it.
- `k`: send SIGTERM to a PID.
- `t`: show the Symatic Guard log.
- `Enter`: refresh.
- `x`: exit.

### One-time scan

```bash
sudo /usr/local/bin/symatic_guard --scan
```

The exit status is `1` when any finding has `RED` severity and `0` otherwise.

Enable automatic socket blocking for a one-time scan:

```bash
sudo /usr/local/bin/symatic_guard --scan --auto-block
```

Enable the Symatic Guard CPU reaping path for a one-time scan:

```bash
sudo /usr/local/bin/symatic_guard --scan --reap-cpu
```

Both options can be used together:

```bash
sudo /usr/local/bin/symatic_guard --scan --auto-block --reap-cpu
```

### Daemon mode

Run every 5 minutes:

```bash
sudo /usr/local/bin/symatic_guard --daemon
```

Run every 60 seconds or with automatic actions:

```bash
sudo /usr/local/bin/symatic_guard --daemon --interval 60
sudo /usr/local/bin/symatic_guard --daemon --interval 300 --auto-block
sudo /usr/local/bin/symatic_guard --daemon --interval 300 --reap-cpu
sudo /usr/local/bin/symatic_guard --daemon --interval 300 --auto-block --reap-cpu
```

Daemon mode enforces a minimum interval of 30 seconds, even if `--interval` is set lower.

### Configuration

Symatic Guard stores its mutable configuration in `/var/lib/symatic_guard/flags.json`. Default settings include:

- SSH authentication warning threshold: 50 failures in 30 minutes.
- SSH authentication red threshold: 200 failures in 30 minutes.
- Red IP TTL: 72 hours.
- CPU reaping enabled.
- Minimum CPU process age: 300 seconds.
- CPU threshold: 85%.
- Required CPU streak samples: 3 daemon ticks.
- Maximum 10 automatic blocks per scan.
- Runtime-first Firewalld blocking.
- Automatic SSH-IP red-flags: disabled.

## Logs

View recent Guard events:

```bash
sudo tail -n 100 /var/log/symatic_guard.log
```

View recent reaper events:

```bash
sudo tail -n 100 /var/log/symatic_cpu_reaper.log
```

Monitor the CPU reaper service:

```bash
sudo journalctl -u symatic-cpu-reaper.service -f
sudo systemctl status symatic-cpu-reaper.service
```

## Limitations

- Detection is heuristic and can produce false positives or miss real threats.
- CPU percentage and process age are sampled from `ps`; short spikes can be missed or prolonged CPU use can occur between samples.
- The standalone reaper is independent of Symatic Guard and has its own configuration and default thresholds.
- The standalone reaper's default protected and miner lists can be replaced if corresponding JSON keys are set to empty arrays.
- Firewalld rich rules are required for IP blocking; the scripts do not implement nftables or iptables fallback blocking.
- Permanent blocking reloads Firewalld and may affect the whole host.
- Quarantine actions stop and disable a unit and move its unit file outside `/etc/systemd/system`; restored/recovered services require manual review.
- Process termination can disrupt legitimate workload, database operations, mail services, web processes, and administrative tools.
- External peer classification can be incomplete because reverse DNS, logs, and `/proc` information may be unavailable or misleading.
- Authentication-log parsing assumes the configured timezone behavior and may depend on distro-specific log formats.
- The scripts do not continuously scan the disk for malware, cryptographically verify binaries, or provide patch management.
- The scripts do not guarantee that a service will remain available after a process or IP is blocked.
- The CPU reaper does not remove malicious files or investigate how a process was started.
- Running Symatic Guard in daemon mode requires a separate systemd or process-supervisor configuration; no Symatic Guard service unit is included.
- The reaper and Symatic Guard may issue competing kill decisions if both are enabled.

## Safety Recommendations

- Test first with `--scan` and interactive mode.
- Add known administrative, application, database, and backup hosts to `green_ips` or `green_cidrs`.
- Add known server binaries to the protected process lists before enabling reaping.
- Enable `--auto-block` and `--reap-cpu` only after verifying protected IPs and processes.
- Back up Firewalld and systemd configuration before testing quarantine actions.
- Monitor logs and systemd status after installation.
- Run changes through a maintenance window on production systems.

## Disclaimer of No Responsibility

This software is provided **as-is**, without warranty of any kind, express or implied. The authors, contributors, distributors, and maintainers accept no responsibility or liability for:

- data loss, service interruption, denied access, or unintended process termination;
- Firewalld rules or IP blocks that are added, removed, retained, or incorrectly classified;
- quarantined or disabled systemd units;
- malware, attackers, outages, or resource exhaustion that the scripts fail to detect or prevent;
- false positives, false negatives, configuration mistakes, or operational decisions based on script output;
- damage to servers, applications, databases, virtual machines, containers, networks, or customer services;
- any direct, indirect, incidental, special, exemplary, or consequential losses arising from the use or inability to use this script.

You are solely responsible for reviewing the source, testing in a non-production environment, securing backups, validating protected resources, and deciding whether to enable blocking or reaping actions. Use of this script is entirely at your own risk.
