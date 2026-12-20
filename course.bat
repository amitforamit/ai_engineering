@echo off
rem ============================================================================
rem  One entry point for this repo. Everything runs with the project's .venv.
rem  Usage:  course <command> [args]      (run from the repo root, or call by path)
rem ============================================================================
setlocal EnableExtensions
set "ROOT=%~dp0"
set "VPY=%ROOT%.venv\Scripts\python.exe"
set "CMD=%~1"
if "%CMD%"=="" set "CMD=help"

rem collect the remaining arguments
set "REST="
:collect
shift
if "%~1"=="" goto :dispatch
set REST=%REST% %1
goto :collect

:dispatch
if /i "%CMD%"=="help"  goto :help
if /i "%CMD%"=="setup" ( call "%ROOT%setup_env.bat" %REST% & goto :end )

if not exist "%VPY%" (
  echo The project environment .venv does not exist yet. Run:  setup_env.bat
  endlocal & exit /b 1
)
cd /d "%ROOT%"

if /i "%CMD%"=="build"  ( "%VPY%" tools\build_html.py %REST% & goto :end )
if /i "%CMD%"=="serve"  ( "%VPY%" tools\course_server.py %REST% & goto :end )
if /i "%CMD%"=="start"  goto :start
if /i "%CMD%"=="drills" goto :drills
if /i "%CMD%"=="notebooks" ( "%VPY%" tools\make_drill_notebooks.py %REST% & goto :end )
if /i "%CMD%"=="lint"   ( "%VPY%" -m ruff check tools 01-data-engineering\interview-prep\drills %REST% & goto :end )
if /i "%CMD%"=="test"   ( "%VPY%" -m pytest %REST% & goto :end )
if /i "%CMD%"=="python" ( "%VPY%" %REST% & goto :end )
if /i "%CMD%"=="pip"    ( "%VPY%" -m pip %REST% & goto :end )
if /i "%CMD%"=="shell"  ( start "ai_engineering (.venv)" cmd /k ""%ROOT%.venv\Scripts\activate.bat"" & goto :end )
if /i "%CMD%"=="info"   ( "%VPY%" -c "import sys; print(sys.executable); print(sys.version)" & "%VPY%" -m pip list & goto :end )
echo Unknown command: %CMD%
goto :help

:start
"%VPY%" tools\build_html.py
if errorlevel 1 goto :end
"%VPY%" tools\course_server.py %REST%
goto :end

:drills
set "FAIL=0"
pushd "%ROOT%01-data-engineering\interview-prep\drills"
for %%f in (0*.py) do (
  echo.
  echo ===== %%f =====
  "%VPY%" "%%f" || set "FAIL=1"
)
popd
if "%FAIL%"=="1" ( echo. & echo Some drills failed. & endlocal & exit /b 1 )
echo. & echo All drills passed.
goto :end

:help
echo.
echo   course setup [spark^|ai^|all]  create/update .venv (same as setup_env.bat)
echo   course build                 build the HTML site into html\
echo   course serve [--port N]      open the site with progress tracking (course DB)
echo   course start                 build, then serve
echo   course drills                run all interview-prep SQL drills (scripts)
echo   course notebooks [--force]   (re)create the interactive drill notebooks
echo   course lint                  ruff on tools and drills
echo   course test [args]           pytest
echo   course python [args]         run the project's Python, e.g. course python my_script.py
echo   course pip [args]            pip inside .venv, e.g. course pip install requests
echo   course shell                 new terminal with .venv activated
echo   course info                  interpreter path, version and installed packages
echo.
goto :end

:end
endlocal
