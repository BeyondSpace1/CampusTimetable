Unicode true
!include "MUI2.nsh"
Name "CampusTimetable 2.1.0"
OutFile "CampusTimetable-2.1.0-Setup.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\CampusTimetable"
VIProductVersion "2.1.0.0"
VIAddVersionKey "ProductName" "CampusTimetable"
VIAddVersionKey "FileDescription" "CampusTimetable per-user setup (Python required)"
VIAddVersionKey "FileVersion" "2.1.0"
VIAddVersionKey "LegalCopyright" "2026 BeyondSpace1 and contributors"
!define MUI_WELCOMEPAGE_TEXT "Install CampusTimetable for the current Windows user. Install Python 3.12 with pip and Tk first. First setup needs internet access to install dependencies. After installation, use Configure in the Start menu to create an administrator."
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Section
 SetOutPath "$INSTDIR"
 File "index.html"
 File "welcome.html"
 File "server.py"
 File "seed.py"
 File "rules.py"
 File "requirements.txt"
 File "Start.cmd"
 File "Setup.cmd"
 File "README.md"
 File "LICENSE"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 CreateDirectory "$SMPROGRAMS\CampusTimetable"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\Configure.lnk" "$INSTDIR\Setup.cmd"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\Start server.lnk" "$INSTDIR\Start.cmd"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
SectionEnd
Section "Uninstall"
 Delete "$INSTDIR\index.html"
 Delete "$INSTDIR\welcome.html"
 Delete "$INSTDIR\server.py"
 Delete "$INSTDIR\seed.py"
 Delete "$INSTDIR\rules.py"
 Delete "$INSTDIR\requirements.txt"
 Delete "$INSTDIR\Start.cmd"
 Delete "$INSTDIR\Setup.cmd"
 Delete "$INSTDIR\README.md"
 Delete "$INSTDIR\LICENSE"
 Delete "$INSTDIR\Uninstall.exe"
 Delete "$SMPROGRAMS\CampusTimetable\Configure.lnk"
 Delete "$SMPROGRAMS\CampusTimetable\Start server.lnk"
 Delete "$SMPROGRAMS\CampusTimetable\Uninstall.lnk"
 RMDir "$SMPROGRAMS\CampusTimetable"
 RMDir "$INSTDIR"
SectionEnd
