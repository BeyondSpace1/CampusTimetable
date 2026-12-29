# CampusTimetable 2.6.0-beta.2 | Cross-platform edition
Open Admin chat after signing in as administrator. See CHAT.md for examples and file imports. Word (.docx) and PDF export the current view. The first launch installs document components from addons.txt.


Use one server for all your devices. Extract to a writable, private local folder. The authenticated application and planner run on the host. Demo.html is a disposable demonstration. Keep the package and database private.

## Continuing on the same machine

Stop the server and back up the entire existing folder. Copy the CONTENTS of Application into the folder containing server.py. Keep campus.db, its sidecars and .venv. Run the launcher below. An active administrator skips first-run setup. Verify your current timetable and tickets. To roll back, stop the server and restore the full backup.

## Start the host

Use 64-bit Python 3.12 with pip and venv. Tk enables graphical QR enrollment. Initial dependency installation requires internet access or a configured package mirror. The planner works without OR-Tools. No network connection is needed for local scheduling after setup.

| Host | From Application |
| --- | --- |
| Windows | Double-click Launch.cmd. Alternatively use the included unsigned installer for a fresh installation. |
| macOS | In Terminal run sh Launch.command |
| Linux or Linux Mint | In Terminal run sh Launch.sh |
| Other Python hosts | Try python3 launch.py where all core dependencies and SQLite are available. Untested. |

On Debian, Ubuntu or Mint, install missing system components with sudo apt install python3 python3-venv python3-pip python3-tk. On macOS or Windows install Python from python.org if necessary. Run the application as a regular user. Use the sh command even if extraction removed executable permissions.

On first run create the administrator, scan the QR and enter the current six-digit code. For a headless server run python3 launch.py setup --manual in a private interactive terminal. Add the displayed setup key to the authenticator and keep it private. Use python3 launch.py start for subsequent service launches. The setup key should never appear in service logs.

Visit http://127.0.0.1:8765 on the host. Sign in with the next code. Stop with Ctrl+C. Use python3 launch.py check to check dependencies and run planner tests. Use python3 launch.py admin NAME for another administrator. Windows users can use py -3 instead of python3. For planner examples see PLANNER.md.

## Moving hosts

Stop the old server, close all database tools and back up the entire old folder. Extract Application on the new host. Before first launch, securely copy campus.db and any matching campus.db-wal and campus.db-shm sidecars together from the stopped server. Do not transfer .venv between operating systems. Start the new launcher, verify existing accounts and the timetable, and keep the old server stopped. Never run two servers on a shared database. A fresh empty folder creates a separate sample database.

## Browser access

For phone, tablet, Chromebook and other browser clients use the college HTTPS address after campus IT configures a LAN-only reverse proxy. Localhost on a phone refers to the phone. Do not expose the backend to the internet. See README.md and Caddyfile.example for configuration. Use a supported desktop browser for drag-and-drop and A4 landscape printing. Mobile devices are browser clients, not native server installations.

## Verification

Linux / Python 3.12 tested with first-run enrollment, server launch, restart and the seven built-in planner tests. Native Windows and macOS execution and the Windows installer still require testing. For other systems, library availability depends on OS, CPU architecture and Python version. The Caddy example is a template for campus IT.
