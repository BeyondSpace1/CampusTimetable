Unicode true
!include "MUI2.nsh"
!include "LogicLib.nsh"
Name "CampusTimetable 2.6.0-beta.3"
OutFile "CampusTimetable-2.6.0-beta.3-Setup.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\CampusTimetable"
InstallDirRegKey HKCU "Software\CampusTimetable" "Folder"
VIProductVersion "2.6.0.3"
VIAddVersionKey "ProductName" "CampusTimetable"
VIAddVersionKey "FileDescription" "CampusTimetable per-user setup (Python required for server)"
VIAddVersionKey "FileVersion" "2.6.0-beta.3"
VIAddVersionKey "LegalCopyright" "2026 BeyondSpace1 and contributors"
ShowInstDetails show

!define MUI_LICENSEPAGE_BUTTON "I &agree"
!define MUI_LICENSEPAGE_TEXT_BOTTOM "Choose I agree to continue. Decline closes setup without installing CampusTimetable."
!define MUI_PAGE_CUSTOMFUNCTION_SHOW LicenseShown
!insertmacro MUI_PAGE_LICENSE "LICENSE"
!define MUI_PAGE_CUSTOMFUNCTION_SHOW DirectoryShown
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE CheckFolder
!define MUI_DIRECTORYPAGE_TEXT_TOP "Choose a dedicated writable folder. For an upgrade, stop the server and select the existing folder. The interactive demo needs only a browser. The server requires Python 3.12 with pip and Tk."
!insertmacro MUI_PAGE_DIRECTORY
!define MUI_COMPONENTSPAGE_TEXT_TOP "The application and demo are included. Choose whether to create a desktop shortcut for the current user."
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_TEXT "Try the demo without an account or Python. Demo changes reset on reload. For saved schedules, use the desktop shortcut or Start menu to set up the server."
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Open the installation folder"
!define MUI_FINISHPAGE_RUN_FUNCTION OpenFolder
!define MUI_FINISHPAGE_SHOWREADME
!define MUI_FINISHPAGE_SHOWREADME_TEXT "Try the interactive demo"
!define MUI_FINISHPAGE_SHOWREADME_FUNCTION OpenDemo
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
 IfSilent 0 +2
 Abort
FunctionEnd
Function LicenseShown
 GetDlgItem $0 $HWNDPARENT 2
 SendMessage $0 ${WM_SETTEXT} 0 "STR:&Decline"
FunctionEnd
Function DirectoryShown
 GetDlgItem $0 $HWNDPARENT 2
 SendMessage $0 ${WM_SETTEXT} 0 "STR:Cancel"
FunctionEnd
Function CheckFolder
 FindFirst $1 $2 "$INSTDIR\*.*"
 IfErrors ok
 again:
 StrCmp $2 "" empty
 StrCmp $2 "." more
 StrCmp $2 ".." more
 FindClose $1
 Goto occupied
 more:
 FindNext $1 $2
 IfErrors empty again
 empty:
 FindClose $1
 Goto ok
 occupied:
 IfFileExists "$INSTDIR\Uninstall.exe" 0 reject
 IfFileExists "$INSTDIR\seed.py" 0 reject
 IfFileExists "$INSTDIR\server.py" 0 reject
 IfFileExists "$INSTDIR\Start.cmd" 0 reject
 MessageBox MB_YESNO|MB_ICONQUESTION "Update the application files in $INSTDIR? Stop the server and back up your data first. Your database will be retained." IDYES ok
 Abort
 reject:
 MessageBox MB_ICONEXCLAMATION "Choose an empty folder or an existing CampusTimetable installation."
 Abort
 ok:
 ClearErrors
 SetOutPath "$INSTDIR"
 IfErrors failed
 GetTempFileName $0 "$INSTDIR"
 IfErrors failed
 Delete "$0"
 Return
 failed:
 MessageBox MB_ICONEXCLAMATION "Cannot write here. Choose a folder you own."
 Abort
FunctionEnd
Function OpenFolder
 ExecShell "open" "$INSTDIR"
FunctionEnd
Function OpenDemo
 ExecShell "open" "$INSTDIR\Demo.html"
FunctionEnd
Section "CampusTimetable and interactive demo" Core
 SectionIn RO
 SetOutPath "$INSTDIR"
 File "index.html"
 File "welcome.html"
 File "server.py"
 File "launch.py"
 File "GETTING_STARTED.md"
 File "test_planner.py"
 File "CONTRIBUTING.md"
 File "RELEASE_NOTES.md"
 File "MODEL_CARD.md"
 File "test_search.py"
 File "test_micro.py"
 File "timetable_lm.json"
 File "timetable_nlp.py"
 File "Caddyfile.example"
 File "planner.py"
 File "CHAT.md"
 File "Import_template.csv"
 File "chat.py"
 File "downloads.py"
 File "addons.txt"
 File "test_chat.py"
 File "PLANNER.md"
 File "seed.py"
 File "rules.py"
 File "requirements.txt"
 File "Start.cmd"
 File "Setup.cmd"
 File "Launch.cmd"
 File "README.md"
 File "CHANGELOG.md"
 File "LICENSE"
 File "Demo.html"
 File "INSTALL.md"
 File "SECURITY.md"

 WriteUninstaller "$INSTDIR\Uninstall.exe"
 WriteRegStr HKCU "Software\CampusTimetable" "Folder" "$INSTDIR"
 CreateDirectory "$SMPROGRAMS\CampusTimetable"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\CampusTimetable.lnk" "$INSTDIR\Launch.cmd"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\Configure.lnk" "$INSTDIR\Setup.cmd"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\Start server.lnk" "$INSTDIR\Start.cmd"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\Interactive demo.lnk" "$INSTDIR\Demo.html"
 CreateShortcut "$SMPROGRAMS\CampusTimetable\Uninstall.lnk" "$INSTDIR\Uninstall.exe"

SectionEnd
Section "Create desktop shortcut" Shortcut
 CreateShortcut "$DESKTOP\CampusTimetable.lnk" "$INSTDIR\Launch.cmd"
 WriteRegStr HKCU "Software\CampusTimetable" "Shortcut" "$INSTDIR"
SectionEnd
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
 !insertmacro MUI_DESCRIPTION_TEXT ${Core} "Local scheduling server, setup scripts, source files and browser demo."
 !insertmacro MUI_DESCRIPTION_TEXT ${Shortcut} "Start setup on first use and launch your local server afterward."
!insertmacro MUI_FUNCTION_DESCRIPTION_END
Section "Uninstall"
 ReadRegStr $0 HKCU "Software\CampusTimetable" "Shortcut"
 StrCmp $0 "$INSTDIR" 0 +3
 Delete "$DESKTOP\CampusTimetable.lnk"
 DeleteRegValue HKCU "Software\CampusTimetable" "Shortcut"
 ReadRegStr $0 HKCU "Software\CampusTimetable" "Folder"
 StrCmp $0 "$INSTDIR" 0 skiplinks
 DeleteRegValue HKCU "Software\CampusTimetable" "Folder"
 Delete "$SMPROGRAMS\CampusTimetable\CampusTimetable.lnk"
 Delete "$SMPROGRAMS\CampusTimetable\Configure.lnk"
 Delete "$SMPROGRAMS\CampusTimetable\Start server.lnk"
 Delete "$SMPROGRAMS\CampusTimetable\Interactive demo.lnk"
 Delete "$SMPROGRAMS\CampusTimetable\Uninstall.lnk"
 RMDir "$SMPROGRAMS\CampusTimetable"
 skiplinks:
 Delete "$INSTDIR\index.html"
 Delete "$INSTDIR\welcome.html"
 Delete "$INSTDIR\server.py"
 Delete "$INSTDIR\launch.py"
 Delete "$INSTDIR\GETTING_STARTED.md"
 Delete "$INSTDIR\test_planner.py"
 Delete "$INSTDIR\CONTRIBUTING.md"
 Delete "$INSTDIR\RELEASE_NOTES.md"
 Delete "$INSTDIR\MODEL_CARD.md"
 Delete "$INSTDIR\test_search.py"
 Delete "$INSTDIR\test_micro.py"
 Delete "$INSTDIR\timetable_lm.json"
 Delete "$INSTDIR\timetable_nlp.py"
 Delete "$INSTDIR\Caddyfile.example"
 Delete "$INSTDIR\planner.py"
 Delete "$INSTDIR\CHAT.md"
 Delete "$INSTDIR\Import_template.csv"
 Delete "$INSTDIR\chat.py"
 Delete "$INSTDIR\downloads.py"
 Delete "$INSTDIR\addons.txt"
 Delete "$INSTDIR\test_chat.py"
 Delete "$INSTDIR\PLANNER.md"
 Delete "$INSTDIR\seed.py"
 Delete "$INSTDIR\rules.py"
 Delete "$INSTDIR\requirements.txt"
 Delete "$INSTDIR\Start.cmd"
 Delete "$INSTDIR\Setup.cmd"
 Delete "$INSTDIR\Launch.cmd"
 Delete "$INSTDIR\README.md"
 Delete "$INSTDIR\CHANGELOG.md"
 Delete "$INSTDIR\LICENSE"
 Delete "$INSTDIR\Demo.html"
 Delete "$INSTDIR\INSTALL.md"
 Delete "$INSTDIR\SECURITY.md"
 Delete "$INSTDIR\Uninstall.exe"
 RMDir "$INSTDIR"
SectionEnd

