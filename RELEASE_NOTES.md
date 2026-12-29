# CampusTimetable v2.6.0-beta.3

This testing release combines clash notifications, typo-tolerant timetable search and an experimental offline query model. It includes fictional examples. No separate model patch is needed.

## Try it

- Drag a session to preview overlapping teachers, rooms and groups. The editor shows the actual overlap and scheduling constraints. Same-batch conflicts are now detected during drag.
- Ask “Shou lab 06”, then “What about Friday?”. Direct booking counts and weekday utilisation appear separately.
- Ask “Which lab is the busiest?” or “Who handles Robotics?”. The bundled model routes supported questions. Answers use live records. Edits still require review.
- Import a structured table using Import_template.csv. Download weekly timetables as Word or landscape PDF.

## Installation and upgrade

Download the ZIP for Windows, macOS or Linux, or the unsigned Windows installer. Compare SHA-256 hashes with SHA256SUMS.txt before use. Install Python 3.12 with pip and venv. Package access is needed on first setup. Run Launch.cmd on Windows, `sh Launch.command` on macOS or `sh Launch.sh` on Linux from Application. See GETTING_STARTED.md.

For upgrades, stop the server and back up the entire folder. Test in a separate folder first. Copy Application contents into your existing installation, keeping campus.db, its sidecars and .venv. Restart and reload the browser. Restore the full backup with the server stopped to roll back.

## Limitations

The experimental model classified 28 of 35 held-out synthetic questions correctly before safeguards. Check the displayed room, period and interpretation. No automatic learning or open-ended conversation. Native Windows and macOS testing remains outstanding. Keep deployments private. Use fictional data in reports.
