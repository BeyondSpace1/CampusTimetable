# CampusTimetable 2.3.0 for Windows

[Get the installer](https://github.com/BeyondSpace1/CampusTimetable/releases/download/v2.3.0/CampusTimetable-2.3.0-Setup.exe) · [Get the ZIP](https://github.com/BeyondSpace1/CampusTimetable/releases/download/v2.3.0/CampusTimetable-2.3.0.zip) · [Checksums](https://github.com/BeyondSpace1/CampusTimetable/releases/download/v2.3.0/SHA256SUMS.txt)

## Install

1. Download the EXE and SHA256SUMS.txt from the same release. The installer is unsigned. Run the following in PowerShell in Downloads and compare the result with the installer line. Stop if it differs.

   ```powershell
   Get-FileHash .\CampusTimetable-2.3.0-Setup.exe -Algorithm SHA256
   ```

2. Run the installer. Read the MIT license. **I agree** continues. **Decline** closes the wizard before installing any application files.
3. Choose a writable, dedicated local folder. The initial default is `%LOCALAPPDATA%\CampusTimetable`. Avoid shared or synced drives. For an upgrade, stop the server with Ctrl+C, back up the entire existing installation, then choose that same folder. The installer replaces program files and preserves the database.
4. Leave **Create desktop shortcut** selected or clear it. Select **Install**. Expand the installation details to follow file extraction.
5. Choose **Open the installation folder**, **Try the interactive demo**, both or neither. Click **Finish**. You can return to the demo from the Start menu at any time.

## Try the demo

Open **Demo.html** in a modern browser. No Python, sign-in or server is required. Select LAB 6 and move Monday's Robotics session to an empty period. Try an occupied period to see a clash. Switch to Faculty, then select Print / PDF for A4 landscape. Refresh the page to reset. The demo runs in memory and does not access campus.db.

## Start a working installation

1. Install Python 3.12 with pip, venv and Tcl/Tk. Allow access to your Python package index during first setup. Have a TOTP authenticator ready.
2. Open **CampusTimetable** on the desktop or under Start → CampusTimetable. With the ZIP, extract everything first and run **Launch.cmd**. Keep this console open.
3. On first use choose an admin username and a 15–128 character password. Password input stays hidden. Scan the private QR code and enter the six-digit code. If the QR window is unavailable, enter the manual key as a time-based account. Never share the key or QR.
4. When the server prints its address visit [the local portal](http://127.0.0.1:8765/). Sign in with the next six-digit code. Future launches reuse the database. A new database begins with sample records.
5. Use **Invite reviewer** for read-only accounts with suggestion tickets. Stop the local server with Ctrl+C before closing the console. Start it once per host.

## What the folder contains

| File | Purpose |
|---|---|
| Launch.cmd | First-run setup and subsequent server startup |
| Setup.cmd / Start.cmd | Configure an administrator or start the configured server separately |
| Demo.html | Standalone disposable demo |
| server.py / rules.py / seed.py | Server, conflict checks and initial fictional data |
| welcome.html / index.html | Sign-in and timetable views |
| requirements.txt / .venv | Dependency list and generated Python environment |
| campus.db and sidecar files | Private accounts and schedules created on first setup |
| README.md / INSTALL.md / LICENSE | Project, installation and license information |
| Uninstall.exe | Installer only. Removes installed program files and managed shortcuts |

If the browser cannot connect, check that the console is still open and that port 8765 is available. If Python is missing, install it and reopen the shortcut. Use Configure for an additional administrator. On uninstall, database and environment files remain. Keep them private. See [security guidance](SECURITY.md) before any LAN deployment.


## Upgrade

Stop the server and back up the full application folder before updating. Select the existing installer folder or copy the ZIP contents into the existing application folder. Retain campus.db, its sidecars, and .venv. Launch once and refresh with Ctrl+F5. Check the schedule and accounts before retiring the backup.
