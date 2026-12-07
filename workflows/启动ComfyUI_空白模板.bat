@echo off
rem ============================================================
rem  AI Image Generation launcher (ComfyUI official line)
rem  2026-09-12 - for local Anima image generation
rem  Starts ComfyUI (port 8188) then opens browser automatically
rem ============================================================
set "H3_DIR=<COMFY_SUITE>"

rem ------------------------------------------------------------
rem Network policy (2026-09-21). No env vars to remember anymore:
rem   proxy alive  -> use it (needed to download new preprocessor weights once)
rem   proxy absent -> HF_HUB_OFFLINE=1, reuse the local cache, never hang
rem Override: set COMFY_PROXY_PORT=xxxx   or   set COMFY_NO_PROXY=1 (force offline)
rem Same logic as tools_.../verify_pony_v2_ladder.py proxy_policy()
rem ------------------------------------------------------------
set "PPORT=7899"
if not "%COMFY_PROXY_PORT%"=="" set "PPORT=%COMFY_PROXY_PORT%"
if not "%COMFY_NO_PROXY%"=="1" (
  %SystemRoot%\System32\curl.exe -s -o nul --max-time 2 -x http://127.0.0.1:%PPORT% https://huggingface.co
  if not errorlevel 1 (
    set "HTTP_PROXY=http://127.0.0.1:%PPORT%"
    set "HTTPS_PROXY=http://127.0.0.1:%PPORT%"
    set "NO_PROXY=127.0.0.1,localhost"
    echo [net] proxy on %PPORT% - downloads will go through it
  ) else (
    set "HF_HUB_OFFLINE=1"
    set "TRANSFORMERS_OFFLINE=1"
    echo [net] no proxy - offline mode, local weight cache only
  )
) else (
  set "HF_HUB_OFFLINE=1"
  set "TRANSFORMERS_OFFLINE=1"
  echo [net] COMFY_NO_PROXY=1 - forced offline mode
)

echo ============================================
echo   AI Image Generation - ComfyUI
echo   URL: http://127.0.0.1:8188
echo   Pick a workflow: ComfyUI left panel ^> Workflows (anima/sdxl <TARGET_CHAR>, linked 2026-09-22)
echo   (open it in the browser AFTER this window says ready)
echo ============================================

start "ComfyUI-8188" /D "%H3_DIR%" cmd /c "launch_official.bat"
start "" /min cmd /c "timeout /t 25 /nobreak >nul & start http://127.0.0.1:8188"

echo Browser will open in ~25 seconds. This window can be closed.
timeout /t 5 /nobreak >nul
