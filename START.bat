@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
python -m pip install -q --disable-pip-version-check duckdb
echo.
echo 1 = run the main test   2 = run the final test   3 = show results   4 = find a model that works
set /p C=Type a number and press Enter: 
if "%C%"=="1" python run_exam.py --all --repeat 2
if "%C%"=="2" python run_exam.py --all --final --repeat 2
if "%C%"=="3" python run_exam.py --report
if "%C%"=="4" python run_exam.py --check
pause
