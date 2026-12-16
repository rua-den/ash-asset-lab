@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "GODOT_COMMAND=%~1"
if not defined GODOT_COMMAND if defined GODOT_EXE set "GODOT_COMMAND=%GODOT_EXE%"
if not defined GODOT_COMMAND (
    where.exe Godot_v4.7.2-stable_win64_console >nul 2>nul && set "GODOT_COMMAND=Godot_v4.7.2-stable_win64_console"
)
if not defined GODOT_COMMAND (
    where.exe godot >nul 2>nul && set "GODOT_COMMAND=godot"
)
if not defined GODOT_COMMAND (
    echo Godot 4.7.2 not found on PATH.
    echo Run Start-Kagari-D-Preview.cmd "C:\path\to\Godot_v4.7.2-stable_win64_console.exe"
    pause
    popd
    exit /b 1
)
"%GODOT_COMMAND%" --rendering-method gl_compatibility --resolution 1280x720 --audio-driver Dummy --path "%CD%\godot_scratch" --script "%CD%\scripts\kagari_d_preview\preview.gd"
set "GODOT_EXIT=%ERRORLEVEL%"
if not "%GODOT_EXIT%"=="0" (
    echo Preview stopped with exit code %GODOT_EXIT%. Check the Godot path and version above.
    pause
)
popd
exit /b %GODOT_EXIT%

