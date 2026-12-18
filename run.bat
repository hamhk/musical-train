@echo off
setlocal
pushd "%~dp0"
python -m depviz %*
set "result=%errorlevel%"
popd
exit /b %result%
