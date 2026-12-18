@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist .git (
  echo Repozitorij uzhe inicializirovan.
  exit /b 1
)
where git >nul 2>nul
if errorlevel 1 (
  echo Git ne ustanovlen. Skachaite: https://git-scm.com/download/win
  pause
  exit /b 1
)
set /p NAME=Vashe imya: 
set /p EMAIL=Vasha pochta: 
set /p URL=Ssylka na pustoj repozitorij GitHub: 
git config user.name "%NAME%"
git config user.email "%EMAIL%"
git init
git branch -M main
git add depviz/__init__.py src/depviz/__init__.py run.bat src/depviz/errors.py src/depviz/config.py src/depviz/cli.py src/depviz/__main__.py main.py .gitignore tests/test_config.py examples/sample.txt
git commit -m "feat: stage 1 - CLI prototype with configuration and error handling"
git add src/depviz/npm.py src/depviz/semver.py tests/test_npm.py tests/test_semver.py
git commit -m "feat: stage 2 - collect direct npm dependencies from registry"
git add src/depviz/graph.py src/depviz/testrepo.py examples tests
git commit -m "feat: stage 3 - recursive DFS dependency graph, cycles, test repository mode"
git add src/depviz/loadorder.py
git commit -m "feat: stage 4 - dependency load order"
git add src/depviz/mermaid.py src/depviz/render.py src/depviz/asciitree.py README.md init_repo.sh upload.bat
git commit -m "feat: stage 5 - Mermaid, PNG and ASCII tree visualization"
git remote add origin %URL%
git push -u origin main
echo.
echo Gotovo. Proverte repozitorij na GitHub.
pause
