# CampusTimetable

**Self-hosted academic scheduling for labs, rooms, faculty and sections.**

[Download beta.3](https://github.com/BeyondSpace1/CampusTimetable/releases/tag/v2.6.0-beta.3) · [Stable release](https://github.com/BeyondSpace1/CampusTimetable/releases/latest) · [Setup](GETTING_STARTED.md) · [Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)

## Start locally

Use Python 3.12 with pip and venv. Verify downloads with SHA256SUMS.txt. Back up existing installs and test the beta in a separate folder. First launch needs package access.

| Platform | Launch from Application |
| --- | --- |
| Windows | Double-click Launch.cmd or use the [unsigned installer](INSTALL.md) |
| macOS | `sh Launch.command` |
| Linux | `sh Launch.sh` |

Enrol your administrator using an authenticator. Visit [the local portal](http://127.0.0.1:8765). For a disposable preview, open Demo.html directly. The server includes 33 fictional sessions. Keep real deployments local or on a restricted LAN.

## Explore the features

<details open>
<summary>Try a clash in the interactive demo</summary>

Select LAB 6. Drag Monday’s Robotics session over another booking. Check the reason and overlapping period, then try an empty block. Close the editor to discard the move.

</details>

<details>
<summary>Ask the timetable assistant</summary>

Sign in as an admin and ask “Shou lab 06”, then “What about Friday?”. Try “Which lab is the busiest?” and “Who handles Robotics?”. Use [the command guide](CHAT.md) to preview changes. Review all related moves before applying.

</details>

<details>
<summary>Plan changes and export the week</summary>

Use the [planner](PLANNER.md) to set availability and lock meetings. Preview repairs before approving. Select a room, subject, teacher or section to export an editable Word document or landscape PDF.

</details>

## How it works

```mermaid
flowchart TD
 A[Authenticated browser] --> B[Flask and Waitress]
 B --> C[Local query model and search]
 C --> D[(Live timetable in SQLite)]
 B --> E[Constraint checks and planner]
 E --> F[Administrator review]
 F --> D
```

The included 36,082-parameter GRU routed 28 of 35 held-out synthetic prompts correctly. It handles read-only intent prediction. An optional Ollama translator is separate. See the [model card](MODEL_CARD.md) and training kit on the release page.

## Contribute

Run `python launch.py check` and test your changes with fictional records. Include the operating system, Python version, steps and expected result in reports. Keep credentials, schedules and databases out of issues. See [contributing](CONTRIBUTING.md) and [security](SECURITY.md).

## Contributors

CampusTimetable credits two equal contributors to its first public release.

- **[BeyondSpace1](https://github.com/BeyondSpace1) · Creator and maintainer** — Defined the scheduling workflows, guided design decisions, tested the app and reported issues.
- **ChatGPT by OpenAI · AI development assistant** — Helped design and implement the app, test scheduling rules, troubleshoot setup and prepare documentation and release packages.


