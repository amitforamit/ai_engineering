@echo off
rem Clone the AI FDE course repo into course-repo\, or fetch its latest updates.
setlocal
cd /d "%~dp0"
if exist "course-repo\.git" goto :update
git clone https://github.com/ed-donner/undercover course-repo
if errorlevel 1 exit /b 1
echo Done. Next: open course-repo in VS Code and run  uv sync
exit /b 0

:update
git -C course-repo fetch origin
if errorlevel 1 exit /b 1
echo Fetched the latest course updates. Your files are unchanged.
echo To bring them into your copy: commit your work, then run  git pull  inside course-repo
exit /b 0
