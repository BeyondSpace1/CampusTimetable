# v2.6.0-beta.3 · Drag-and-drop clash explanations

Show overlapping teachers, rooms, sections and shared options. Correct same-batch previews.
Also includes typo-tolerant chat search, session follow-ups and the experimental offline query model.

# v2.6.0-beta.2 · Public sample cleanup

Use neutral schedule headings and fictional examples throughout setup.

# v2.6.0-beta.1 · Admin chat and exports

Reviewed timetable edits, structured imports, local rescheduling, cross-platform launcher and Word and PDF exports. See CHAT.md for limits.

# v2.3.0 · Weekly subject timetables

Browse individual and combined subjects by semester in a Monday–Saturday grid. Parallel groups share a cell. Merged periods, editing, suggestions, drag and drop, and landscape printing work in the subject view. SEC Tech Test is distinct from SEC test. Subject totals count parallel bookings independently of room utilisation.

# v2.2.3 · Eight-hour daily cap

Exclude the combined Sports / SRC / EDC / Innovation / Library block and Service Learning from utilisation while retaining them on the schedule. Concurrent eligible bookings still count. Count up to eight hours per weekday and divide the weekly sum by 60.

# v2.2.2 · Weekday utilisation

Only Monday–Friday periods contribute to utilised hours. Include classes and displayed co-curricular activities once per occupied period, even when they coincide. Saturday stays visible and weekly capacity remains fixed at 60. This supersedes the v2.2.1 counting rule.

# v2.2.1 · Teaching hours and weekly utilisation

Daily and weekly totals count each occupied 50-minute period as one teaching hour. All timetable views, the offline demo and printouts show weekly utilisation as occupied hours divided by 60, expressed as a percentage. No database changes.

# v2.2.0 · Guided Windows installation

- Accept the MIT license to proceed or decline to exit before installation.
- Choose the destination and optional desktop shortcut.
- Open the folder and try a standalone browser demo from the finish screen.
- Launch.cmd guides first-time users through setup and starts the server on subsequent launches.
- [Installation guide](INSTALL.md) covers setup, upgrades and troubleshooting.

# v2.1.0 · First public pilot

The 2.x line continues the private prototype. This release adds QR-based admin enrollment, a manual fallback and retriable verification to the account and timetable features of v2.0.

- Filter by room, teacher, section or batch. Merge adjacent sessions and print landscape sheets.
- Check room, instructor and section clashes. Reject stale saves.
- Invite reviewers and collect change tickets.
- Start with 33 fictional records. No campus records or accounts are distributed.

The unsigned Windows installer requires Python 3.12 and first-run package access. The ZIP includes the same application and build source. Windows installation and campus LAN deployment still require on-device validation.


