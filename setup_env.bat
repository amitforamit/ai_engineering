@echo off
rem ============================================================================
rem  Creates the project's virtual environment in .venv (repo root) and installs
rem  the packages. Run it once; run it again any time requirements change.
rem
rem    setup_env.bat          core packages (requirements.txt)
rem    setup_env.bat spark    + local PySpark (requirements-spark.txt, needs Java 17+)
rem    setup_env.bat ai       + the AI course packages (02-ai-engineering, large download)
rem    setup_env.bat all      everything above
rem ============================================================================
setlocal EnableExtensions
cd /d "%~dp0"
set "VENV=%~dp0.venv"
set "VPY=%VENV%\Scripts\python.exe"
set "EXTRA=%~1"

if exist "%VPY%" goto :have_venv

rem ---- find a Python 3.10+ interpreter (prefer 3.13, which your other envs use)
set "PYCMD="
py -3.13 -c "import sys" >nul 2>&1 && set "PYCMD=py -3.13"
if not defined PYCMD if exist "C:\Python313\python.exe" set "PYCMD=C:\Python313\python.exe"
if not defined PYCMD py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "PYCMD=py -3"
if not defined PYCMD python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "PYCMD=python"
if not defined PYCMD (
  echo [ERROR] No Python 3.10+ found. Install Python 3.13 from python.org, then run this again.
  goto :fail
)
echo Creating virtual environment in .venv using: %PYCMD%
%PYCMD% -m venv "%VENV%"
if errorlevel 1 goto :fail

:have_venv
echo Using %VPY%
"%VPY%" -m pip install --upgrade pip
if errorlevel 1 goto :fail
"%VPY%" -m pip install -r requirements.txt
if errorlevel 1 goto :fail

if /i "%EXTRA%"=="spark" goto :spark
if /i "%EXTRA%"=="all"   goto :spark
goto :after_spark
:spark
echo Installing local PySpark (needs Java 17+ for running Spark)...
"%VPY%" -m pip install -r requirements-spark.txt
if errorlevel 1 goto :fail
:after_spark

if /i "%EXTRA%"=="ai"  goto :ai
if /i "%EXTRA%"=="all" goto :ai
goto :after_ai
:ai
echo Installing AI course packages (this can take a while)...
if exist "02-ai-engineering\agentic-ai-bootcamp\requirements.txt" (
  "%VPY%" -m pip install -r "02-ai-engineering\agentic-ai-bootcamp\requirements.txt"
  if errorlevel 1 goto :fail
)
if exist "02-ai-engineering\llm-engineering\requirements.txt" (
  "%VPY%" -m pip install -r "02-ai-engineering\llm-engineering\requirements.txt"
  if errorlevel 1 goto :fail
)
:after_ai

rem ---- register the env as a notebook kernel ("Python (ai_engineering)")
"%VPY%" -m ipykernel install --user --name ai-engineering --display-name "Python (ai_engineering)" >nul 2>&1

echo.
echo Done. The environment is ready in .venv
echo   course build    build the HTML site
echo   course start    build + open the site with progress tracking
echo   course help     all commands
endlocal
exit /b 0

:fail
echo.
echo [ERROR] Setup failed. Read the message above; fix it and run setup_env.bat again.
endlocal
exit /b 1
