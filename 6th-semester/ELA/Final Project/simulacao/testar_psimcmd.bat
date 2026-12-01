@echo off
cd /d "%~dp0"
set PSIM="C:\Program Files\Powersim\PSIM9.0.3_TrialX64\PsimCmd.exe"
echo ===== Teste: PsimCmd com o esquematico do professor =====
%PSIM% -i "%~dp0regulador_prof.psimsch" -o "%~dp0regulador_prof.txt" > log_psimcmd.txt 2>&1
type log_psimcmd.txt
echo.
echo Terminou. Pode fechar.
pause
