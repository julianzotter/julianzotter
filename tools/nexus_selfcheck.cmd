@echo off
rem NEXUS Selbsttest (Windows): startet tools\nexus_selfcheck.py aus der Repo-Wurzel.
rem Bericht: reports\selfcheck\selfcheck_<host>_<zeit>.md
cd /d "%~dp0.."
where py >nul 2>nul && (py -3 -I tools\nexus_selfcheck.py %*) || (python -I tools\nexus_selfcheck.py %*)
echo.
echo Fertig. Bericht liegt in reports\selfcheck\
pause
