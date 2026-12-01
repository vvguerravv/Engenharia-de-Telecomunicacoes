@echo off
cd /d "%~dp0"
set PSIM="C:\Program Files\Powersim\PSIM9.0.3_TrialX64\PsimCmd.exe"
echo ===== Teste 1: netlist do professor =====
%PSIM% -i "%~dp0regulador_prof.cct" -o "%~dp0regulador_prof.txt" > log1.txt 2>&1
type log1.txt
echo.
echo ===== Teste 2: amplificador com op amp ideal =====
%PSIM% -i "%~dp0amp_ideal.cct" -o "%~dp0amp_ideal.txt" > log2.txt 2>&1
type log2.txt
echo.
echo ===== Teste 3: amplificador com op amp level-1 =====
%PSIM% -i "%~dp0amp_level1.cct" -o "%~dp0amp_level1.txt" > log3.txt 2>&1
type log3.txt
echo.
echo Terminou. Pode fechar.
pause
