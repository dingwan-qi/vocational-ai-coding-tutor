@echo off
setlocal
cd /d "%~dp0"
echo [INFO] 请先在原来的终端按 Ctrl+C 停止旧的 8002 服务。
echo [INFO] 正在清理旧 class 并重新编译启动综合智能测评服务...
call gradlew.bat clean bootRun
endlocal
