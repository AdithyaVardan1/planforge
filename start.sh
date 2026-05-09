#!/bin/bash
# Start both backend and frontend servers for PlanForge.
# Usage: ./start.sh
# The ANTHROPIC_API_KEY can be set as an env var or placed in backend/.env

set -e
REPO="$(cd "$(dirname "$0")" && pwd)"

# Backend
echo "[PlanForge] Starting backend on http://localhost:8000 ..."
cd "$REPO/backend"
"$REPO/backend/.venv/bin/uvicorn" main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Frontend
echo "[PlanForge] Starting frontend on http://localhost:5173 ..."
cd "$REPO/frontend"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:5173"
echo ""
echo "  Press Ctrl+C to stop both servers."
echo ""

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM
wait
