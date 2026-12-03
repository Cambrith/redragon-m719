@echo off
setlocal
set "ROOT=%~dp0.."
set "APP=%ROOT%\native\run.pyw"

if exist "C:\msys64\ucrt64\bin\pythonw.exe" (
    start "" "C:\msys64\ucrt64\bin\pythonw.exe" "%APP%" %*
    exit /b 0
)
if exist "C:\msys64\mingw64\bin\pythonw.exe" (
    start "" "C:\msys64\mingw64\bin\pythonw.exe" "%APP%" %*
    exit /b 0
)
where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw "%APP%" %*
    exit /b 0
)
where python >nul 2>nul
if %errorlevel%==0 (
    python "%ROOT%\native\run.py" %*
    exit /b %errorlevel%
)

echo Python with GTK4 and PyGObject was not found.
echo Install dependencies with MSYS2 UCRT64 using scripts\setup-windows-msys2.sh
pause
exit /b 1
