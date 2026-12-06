@echo off
cd /d "%~dp0\.."
if not exist .env (copy .env.example .env & echo Edit .env and rerun setup.bat & exit /b 0)
call npm install || exit /b 1
call npm run db:init || exit /b 1
call npm test || exit /b 1
call npm run build || exit /b 1
call npm run dev
