# CampusTimetable

[![Version](https://img.shields.io/badge/release-v2.3.0-12675f)](https://github.com/BeyondSpace1/CampusTimetable/releases/tag/v2.3.0) [![License](https://img.shields.io/badge/license-MIT-345488)](LICENSE) [![Contributions](https://img.shields.io/badge/contributions-welcome-7643aa)](CONTRIBUTING.md)

**One weekly schedule for every lab, teacher and section.** Move a practical once and print the updated sheets from the same record. Runs locally with Python, Flask and SQLite.

[Windows installer](https://github.com/BeyondSpace1/CampusTimetable/releases/download/v2.3.0/CampusTimetable-2.3.0-Setup.exe) · [Project ZIP](https://github.com/BeyondSpace1/CampusTimetable/releases/download/v2.3.0/CampusTimetable-2.3.0.zip) · [Release notes](CHANGELOG.md) · [Contribute](CONTRIBUTING.md) · [Report a bug](https://github.com/BeyondSpace1/CampusTimetable/issues/new)

## Try it in five minutes

Install Python 3.12 with pip, venv and Tk. First setup needs package access. Use an authenticator that supports six-digit TOTP codes. The demo uses fictional data and has no default password.

<details open>
<summary><strong>Windows · installer or ZIP</strong></summary>

[Step-by-step installer guide and folder map](INSTALL.md)

1. Verify the unsigned EXE against the release checksums. Read the MIT license and choose **I agree** to continue or **Decline** to exit.
2. Select a dedicated folder, choose the optional desktop shortcut and click **Install**.
3. On **Finish**, open the installation folder and try the interactive demo. The demo requires only a browser. ZIP users can extract and open **Demo.html** directly.
4. For persistent schedules, launch **CampusTimetable** from the desktop or Start menu, or run **Launch.cmd** from the extracted ZIP. Set up your administrator and scan the QR code.
5. Leave the console open and sign in at [the local portal](http://127.0.0.1:8765/) with the next authenticator code. Stop the server with Ctrl+C.

Back up your installation while stopped before upgrading. Uninstall retains local data and the virtual environment.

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

## Weekly subject timetables

Choose **Subjects** to see Monday through Saturday against periods P1–P10. Parallel groups share a cell. Switch between merged sessions and individual periods. Filter by semester and print the result in landscape. Related subjects can be selected together or individually. For example, SEC Tech, SEC test and SEC Tech Test are distinct. Where SEC Tech exists, its separate test option is available even before the first booking. Select it and use **+ Add session** as an administrator when the schedule is available.

Scheduled periods include parallel sessions and Saturdays. Empty options do not reserve a room or add hours. The room utilisation rules below still apply.

## Teaching hours and utilisation

One occupied 50-minute period counts as **one teaching hour**. A two-period practical counts as two hours even when displayed in a merged cell. Simultaneous bookings in the same view count once per period. Count Monday through Friday only. Cap each day at eight hours. The combined Sports / SRC / EDC / Innovation / Library block and Service Learning stay visible but contribute zero hours. A concurrent class or test still counts. PBL, mentoring and Hack-o-Week count as usual. Empty slots and lunch alone add no hours.

**Weekly utilisation = total utilised hours ÷ 60 × 100.** Weekly capacity stays at 60 even though Saturday is shown for reference only. For example, 37 weekday hours give 61.7% utilisation. The screen and printed timetable use the same calculation.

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

The pilot uses Monday–Saturday, ten periods and semester codes II, IV and VI. Each slot covers 50 minutes. Use groups such as II-A, II-A1 or VI-@DS. Separate co-teachers with a slash. A dash marks an unassigned room or teacher. The same weekday rules apply to shared activities on lab sheets. Cross-elective membership requires manual review.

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


