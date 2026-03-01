#!/bin/bash

# Service manager for Parler TTS API
# Usage: ./start_server.sh [start|stop|status|restart|logs]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$SCRIPT_DIR/data/.server.pid"
LOG_FILE="$SCRIPT_DIR/data/server.log"
PORT=8000

# ── helpers ────────────────────────────────────────────────────────────────

_setup_env() {
    cd "$SCRIPT_DIR" || exit 1
    mkdir -p data

    if [ -d "venv" ]; then
        source venv/bin/activate
    else
        echo "🔧 Creating virtual environment..."
        python3 -m venv venv
        source venv/bin/activate
    fi

    if ! python3 -c "import fastapi" 2>/dev/null; then
        echo "📦 Installing dependencies..."
        pip install --upgrade pip -q
        pip install -r requirements.txt -q
        echo "✅ Dependencies installed"
    fi
}

_is_running() {
    [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null
}

# ── commands ───────────────────────────────────────────────────────────────

cmd_start() {
    if _is_running; then
        echo "⚠️  Server is already running (PID $(cat "$PID_FILE"))"
        echo "   Use: ./start_server.sh status"
        exit 0
    fi

    _setup_env

    echo "🚀 Starting Parler TTS API in background..."
    nohup python3 -m uvicorn app.main:app \
        --host 0.0.0.0 \
        --port "$PORT" \
        --log-level info \
        >> "$LOG_FILE" 2>&1 &

    echo $! > "$PID_FILE"
    echo "✅ Server started (PID $(cat "$PID_FILE"))"
    echo ""
    echo "📱 Access the application:"
    echo "   Web UI:    http://localhost:$PORT/"
    echo "   API Docs:  http://localhost:$PORT/docs"
    echo ""
    echo "   Logs:   ./start_server.sh logs"
    echo "   Status: ./start_server.sh status"
    echo "   Stop:   ./start_server.sh stop"
}

cmd_stop() {
    if ! _is_running; then
        echo "ℹ️  Server is not running"
        [ -f "$PID_FILE" ] && rm -f "$PID_FILE"
        return 0
    fi

    PID=$(cat "$PID_FILE")
    echo "🛑 Stopping server (PID $PID)..."
    kill "$PID"

    # Wait up to 10s for clean shutdown
    for i in $(seq 1 10); do
        kill -0 "$PID" 2>/dev/null || break
        sleep 1
    done

    if kill -0 "$PID" 2>/dev/null; then
        echo "⚠️  Graceful shutdown timed out — force killing..."
        kill -9 "$PID" 2>/dev/null
    fi

    rm -f "$PID_FILE"
    echo "✅ Server stopped"
}

cmd_status() {
    echo "═══════════════════════════════════════"
    echo "  Parler TTS — Service Status"
    echo "═══════════════════════════════════════"

    if _is_running; then
        PID=$(cat "$PID_FILE")
        echo "  Process : ✅ Running (PID $PID)"
    else
        echo "  Process : ❌ Not running"
        [ -f "$PID_FILE" ] && echo "  (stale PID file removed)" && rm -f "$PID_FILE"
        echo "═══════════════════════════════════════"
        exit 1
    fi

    # Hit the health endpoint
    HEALTH=$(curl -sf "http://localhost:$PORT/health" 2>/dev/null)
    if [ $? -eq 0 ]; then
        STATUS=$(echo "$HEALTH" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('status','?'))" 2>/dev/null)
        MODEL=$(echo "$HEALTH" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('model_loaded','?'))" 2>/dev/null)
        DEVICE=$(echo "$HEALTH" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('device','?'))" 2>/dev/null)
        echo "  API     : ✅ Responding"
        echo "  Status  : $STATUS"
        echo "  Model   : loaded=$MODEL"
        echo "  Device  : $DEVICE"
        echo "  URL     : http://localhost:$PORT/"
    else
        echo "  API     : ⏳ Not responding yet (model may still be loading)"
        echo "            Check logs: ./start_server.sh logs"
    fi
    echo "═══════════════════════════════════════"
}

cmd_restart() {
    cmd_stop
    sleep 1
    cmd_start
}

cmd_logs() {
    if [ ! -f "$LOG_FILE" ]; then
        echo "No log file found at $LOG_FILE"
        exit 1
    fi
    echo "📋 Tailing $LOG_FILE (Ctrl+C to stop)"
    echo ""
    tail -f "$LOG_FILE"
}

# ── dispatch ───────────────────────────────────────────────────────────────

case "${1:-}" in
    start)   cmd_start   ;;
    stop)    cmd_stop    ;;
    status)  cmd_status  ;;
    restart) cmd_restart ;;
    logs)    cmd_logs    ;;
    *)
        echo "Usage: ./start_server.sh [command]"
        echo ""
        echo "Commands:"
        echo "  start    Start the server in the background"
        echo "  stop     Stop the running server"
        echo "  status   Check server health and process status"
        echo "  restart  Stop then start the server"
        echo "  logs     Tail the server log file"
        echo ""
        echo "Files:"
        echo "  PID:  $PID_FILE"
        echo "  Log:  $LOG_FILE"
        ;;
esac
