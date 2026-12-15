# HomeLab Infrastructure

I repurposed a laptop as a Debian server to host a modded Minecraft world for friends. The project gave me a practical systems problem. How do I update one service without interrupting the others, and how do I tell when something breaks?

**Status** · In operation since December 2026. This case study includes a runnable, offline monitoring exercise. It excludes the live configuration.

## System architecture

```mermaid
flowchart TD
    Client[Remote device] --> VPN[Tailscale]
    VPN --> Host[Debian host]
    Host --> Engine[Docker]
    Portainer[Portainer] -->|manages| Engine
    Engine --> Bot[ShonkBot]
    Engine --> Apps[Self-hosted services]
    Bot -.->|API integration in development| Controller[Crafty Controller]
    Controller --> Game[Minecraft server]
    Monitor[Uptime Kuma] -->|checks| Apps
    Dashboard[Homepage] -->|links to| Apps
```

The arrows show responsibilities. They omit network routes and access details. Homepage organizes links to services. Uptime Kuma checks availability independently of the dashboard.

## Engineering decisions

| Goal | Decision | Limit |
| --- | --- | --- |
| Update one component at a time | Run the Python Discord bot separately from the game server. Rebuild only the bot when changing its integration. | Both still depend on the same physical host. |
| Manage services remotely | Use Tailscale for private connectivity and Portainer for container management. | Reaching the host does not establish application health. |
| Diagnose a failed check | Compare the application response with container state and service logs. | A running container alone does not prove the application works. |

### A maintenance example

A change to the bot’s command handling required a new build. I rebuilt ShonkBot separately while Minecraft remained running. This reduced the scope of the change. A successful build still leaves a second question, whether Crafty Controller accepts the command. That needs a separate integration test.

## Run the monitoring exercise

Install Python 3.9 or later and Git. No server, account, packages, or network access are needed after cloning.

```sh
git clone https://github.com/aidanshonkwiler/HomeLab-Infrastructure.git
cd HomeLab-Infrastructure
python3 availability.py
python3 -m unittest -v
```

[availability.py](availability.py) reads [synthetic checks](checks.csv) and groups them by service. It reports successful samples, failed samples, missing checks, and the longest consecutive failure run. [Tests](test_availability.py) cover gaps, duplicates, malformed data, and recovery.

| Synthetic service | Passed | Failed | Missing | Longest failure run |
| --- | ---: | ---: | ---: | ---: |
| dashboard | 3 | 2 | 1 | 2 |
| game | 6 | 0 | 0 | 0 |

The dashboard fails two checks while the game passes both. Check the dashboard process before restarting the host. A missing sample breaks the observed failure run. Never count it as a success. These are exercise results, not measured uptime.

## Operational safeguards

- Keep service credentials and runtime settings outside version control. Review staged changes before each commit.
- Restrict administrative access separately from player access. Treat container management as a privileged operation.
- Avoid publishing logs, device names, account identifiers, connection details, and dashboard screenshots.
- Before changes, prepare a rollback and define an application-level health check.

## Next experiments

1. Measure recovery time during a controlled failure on a disposable replica.
2. Test restoring a backup to a clean environment and record the verification steps.
3. Compare an external check with a same-host check during a simulated host outage.
