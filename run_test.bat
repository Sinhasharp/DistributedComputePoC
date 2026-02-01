@echo off
echo ==================================================
echo   DistributedComputePoC - Verification Suite
echo ==================================================

echo [1/4] Stopping existing containers...
docker-compose down

echo [2/4] Building and Starting Cluster...
docker-compose up -d --build

echo [3/4] Waiting for initialization (10s)...
timeout /t 10 /nobreak

echo [4/4] Running Verification Script...
python tests/verify_system.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ TEST FAILED
    exit /b %errorlevel%
)

echo.
echo ✅ TEST PASSED
echo.
echo You can inspect the running cluster at http://localhost:8080/distribute
