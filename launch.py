"""CampusTimetable 2.6.0-beta.3. Common entry point for desktop and headless hosts."""
from pathlib import Path
import argparse, os, sqlite3, subprocess, sys
ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
os.umask(0o077)
WINDOWS = os.name == 'nt'
PYTHON = Path('Scripts/python.exe' if WINDOWS else 'bin/python')
def run(args, **kwargs):
    return subprocess.run([str(x) for x in args], check=True, **kwargs)

def interpreter():
    for folder in (ROOT/'.venv', ROOT/('.venv-'+sys.platform)):
        exe = folder/PYTHON
        if folder.exists():
            if not exe.is_file():
                continue
            try:
                run([exe,'-c','import sys;sys.exit(sys.version_info < (3,10))'],capture_output=True)
                return exe
            except (OSError,subprocess.CalledProcessError):
                continue
        print('Creating local Python environment in',folder,flush=True)
        run([sys.executable,'-m','venv',folder])
        return exe
    sys.exit('Existing Python environments are unusable. Back up the folder, move the .venv folders aside and retry. Keep campus.db.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',nargs='?',default='launch',choices=['launch','setup','start','admin','disable','check'])
    parser.add_argument('username',nargs='?')
    parser.add_argument('--manual',action='store_true',help='Enrol without a desktop display')
    args=parser.parse_args()
    if args.action=='disable' and not args.username:parser.error('Specify the account to disable')
    if args.username and args.action not in ('admin','disable'):parser.error('Use admin NAME or disable NAME')
    if args.manual:os.environ['SIT_MANUAL_TOTP']='1'
    exe=interpreter()
    probe=[exe,'-c','import flask,waitress,argon2,pyotp,qrcode,sqlite3']
    if subprocess.run(probe,capture_output=True).returncode:
        print('Installing core dependencies. Internet or a configured package mirror is required once.',flush=True)
        run([exe,'-m','pip','install','--disable-pip-version-check','-r','requirements.txt'])
        run(probe)
    if subprocess.run([exe,'-c','import docx,reportlab,pypdf,openpyxl,defusedxml'],capture_output=True).returncode:
        if subprocess.run([exe,'-m','pip','install','--disable-pip-version-check','--retries','1','-r','addons.txt']).returncode:
            print('Document support incomplete. Text chat, CSV and browser printing remain available. See CHAT.md.')
    if args.action=='check':
        run([exe,'-m','unittest','-v','test_planner','test_chat','test_search','test_micro'])
        run([exe,'-c','import server; print("Server modules OK")'])
        return
    if args.action in ('admin','disable'):
        run([exe,'server.py',args.action]+([args.username] if args.username else []))
        return
    db=ROOT/'campus.db'
    ready=False
    if db.exists():
        with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
            ready=bool(con.execute("SELECT 1 FROM users WHERE active=1 AND secret IS NOT NULL LIMIT 1").fetchone())
        con.close()
    if not ready:
        if args.action=='start':sys.exit('No active administrator. Run the launcher interactively first.')
        if not sys.stdin.isatty():sys.exit('Initial setup requires an interactive terminal.')
        run([exe,'server.py','admin'])
    elif args.action=='setup':
        print('Administrator already configured. Use launch.py admin NAME to add another.')
    if args.action!='setup':
        if WINDOWS:run([exe,'server.py'])
        else:os.execv(str(exe),[str(exe),'server.py'])

if __name__=='__main__':
    if sys.version_info<(3,10):sys.exit('Python 3.10 or newer required. Python 3.12 is recommended.')
    try:main()
    except KeyboardInterrupt:sys.exit(130)
    except (OSError,sqlite3.Error,subprocess.CalledProcessError) as e:
        sys.exit('Launch stopped: '+str(e)+'\nCheck the installation guide. Keep your database and backup.')
