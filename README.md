# CampusTimetable

[![Version](https://img.shields.io/badge/release-v2.1.0-12675f)](https://github.com/BeyondSpace1/CampusTimetable/releases/tag/v2.1.0) [![License](https://img.shields.io/badge/license-MIT-345488)](LICENSE) [![Contributions](https://img.shields.io/badge/contributions-welcome-7643aa)](CONTRIBUTING.md)

**One weekly schedule for every lab, teacher and section.** Move a practical once and print the updated sheets from the same record. Runs locally with Python, Flask and SQLite.

[Windows installer](https://github.com/BeyondSpace1/CampusTimetable/releases/download/v2.1.0/CampusTimetable-2.1.0-Setup.exe) · [Project ZIP](https://github.com/BeyondSpace1/CampusTimetable/releases/download/v2.1.0/CampusTimetable-2.1.0.zip) · [Release notes](CHANGELOG.md) · [Contribute](CONTRIBUTING.md) · [Report a bug](https://github.com/BeyondSpace1/CampusTimetable/issues/new)

## Try it in five minutes

Install Python 3.12 with pip, venv and Tk. First setup needs package access. Use an authenticator that supports six-digit TOTP codes. The demo uses fictional data and has no default password.

<details open>
<summary><strong>Windows · installer or ZIP</strong></summary>

1. Run the unsigned installer and choose **CampusTimetable → Configure** in Start. Alternatively extract the ZIP to a writable folder and run **Setup.cmd**. Verify the release checksums first.
2. Choose a username and a passphrase of at least 15 characters. Scan the private QR code and verify the current code. A manual key is available.
3. Choose **Start server** in Start or run **Start.cmd**. Leave the console open.
4. Open [your local portal](http://127.0.0.1:8765/) and sign in with the next code. Stop the server with Ctrl+C.

The installer places files under %LOCALAPPDATA%\CampusTimetable. Uninstall leaves the database and virtual environment in place. Back up the whole folder while stopped before upgrading.

</details>

<details>
<summary><strong>Linux and macOS · source setup</strong></summary>

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python server.py admin
.venv/bin/python server.py
```

Use the exact local URL printed in the console. Headless setup can display a private manual key. Keep console output confidential.

</details>

## Explore the demo

| Try this | What to look for |
|---|---|
| Open Rooms → LAB 6 | Monday's Robotics practical spans two periods. Choose Show periods to expand it. |
| Switch to Sections → II-A | Two batches use different rooms simultaneously. |
| Move an overlapping session into an occupied room | The preview identifies the conflict before saving. |
| Open a faculty view and print | Choose A4 landscape and disable browser headers and footers. |
| Invite a reviewer | A single-use invitation expires in 24 hours. Reviewers can submit tickets and print. |

<details>
<summary><strong>How scheduling works</strong></summary>

The pilot uses Monday–Saturday, ten periods and semester codes II, IV and VI. Each slot covers 50 minutes. Use groups such as II-A, II-A1 or VI-@DS. Separate co-teachers with a slash. A dash marks an unassigned room or teacher. Shared activities appear on lab sheets without changing utilisation. Cross-elective membership requires manual review.

```mermaid
flowchart TD
 A[Admin moves a session] --> B{Conflict or stale revision?}
 B -->|Yes| C[Review and retry]
 B -->|No| D[Save in SQLite]
 D --> E[Refresh and print]
 F[Reviewer submits ticket] --> G[Admin reviews request]
 G --> A
```

</details>

<details>
<summary><strong>Administration and deployment</strong></summary>

Run the environment's Python with **server.py admin NAME** or **server.py disable NAME** on the host. The database is created on first setup. Edit seed.py before first launch for different examples. A local schedule.json from the previous pilot takes precedence on first initialization. Never commit operational data.

The server listens on loopback. For a private LAN, review [the proxy example](Caddyfile.example) and [security notes](SECURITY.md) with your IT team. Set CAMPUS_ORIGIN to the exact trusted HTTPS origin without a trailing slash. Use one server process and local disk. This pilot has no independent security audit.

</details>

## Help shape the next release

Good first projects include keyboard scheduling, configurable periods and translated labels. [Start a discussion in an issue](https://github.com/BeyondSpace1/CampusTimetable/issues/new) or [read the contributor guide](CONTRIBUTING.md). Please use fictional examples.

Released under the [MIT License](LICENSE).


## Contributors

CampusTimetable credits two equal contributors to its first public release.

- **[BeyondSpace1](https://github.com/BeyondSpace1) · Creator and maintainer** — Defined the scheduling workflows, guided design decisions, tested the app and reported issues.
- **ChatGPT by OpenAI · AI development assistant** — Helped design and implement the app, test scheduling rules, troubleshoot setup and prepare documentation and release packages.
