@echo off
title FoodGuard AI Platform Launcher
echo ===================================================
echo   Starting FoodGuard AI Platform (Backend ^& Frontend)
echo ===================================================

echo [1/2] Starting Backend Server (FastAPI on Port 8000)...
start "FoodGuard Backend" cmd /k "cd /d %~dp0 && python -m uvicorn backend.app.main:app --reload --port 8000"

echo [2/2] Starting Frontend Server (React Vite)...
start "FoodGuard Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ===================================================
echo   Both services are launching in separate windows!
echo   - Frontend: http://localhost:3000 (or :5173)
echo   - Backend:  http://localhost:8000
echo   - Swagger:  http://localhost:8000/docs
echo ===================================================
