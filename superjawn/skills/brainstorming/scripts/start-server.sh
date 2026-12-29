#!/usr/bin/env bash
# Start the brainstorm server and output connection info
# Usage: start-server.sh [--project-dir <path>] [--host <bind-host>] [--url-host <display-host>] [--public-origin <origin>] [--foreground] [--background]
#
# Starts server on a random high port, outputs JSON with URL.
# Each session gets its own directory to avoid conflicts.
#
# Options:
#   --project-dir <path>  Store session files under <path>/.superpowers/brainstorm/
#                         instead of /tmp. Files persist after server stops.
#   --host <bind-host>    Host/interface to bind (default: 127.0.0.1).
#                         Use 0.0.0.0 in remote/containerized environments.
#   --url-host <host>     Hostname shown in returned URL JSON.
#   --public-origin <url> Exact HTTPS origin used through a trusted proxy/tunnel.
#   --foreground          Run server in the current terminal (no backgrounding).
#   --background          Force background mode (overrides Codex auto-foreground).

umask 077
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Parse arguments
PROJECT_DIR=""
FOREGROUND="false"
FORCE_BACKGROUND="false"
BIND_HOST="127.0.0.1"
URL_HOST=""
PUBLIC_ORIGIN=""
require_value() {
  if [[ $# -lt 2 || -z "$2" || "$2" == --* ]]; then
    echo "{\"error\": \"Missing value for $1\"}"
    exit 1
  fi
}
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project-dir)
      require_value "$@"
      PROJECT_DIR="$2"
      shift 2
      ;;
    --host)
      require_value "$@"
      BIND_HOST="$2"
      shift 2
      ;;
    --url-host)
      require_value "$@"
      URL_HOST="$2"
      shift 2
      ;;
    --public-origin)
      require_value "$@"
      PUBLIC_ORIGIN="$2"
      shift 2
      ;;
    --foreground|--no-daemon)
      FOREGROUND="true"
      shift
      ;;
    --background|--daemon)
      FORCE_BACKGROUND="true"
      shift
      ;;
    *)
      echo "{\"error\": \"Unknown argument: $1\"}"
      exit 1
      ;;
  esac
done

if [[ -z "$URL_HOST" ]]; then
  if [[ "$BIND_HOST" == "127.0.0.1" || "$BIND_HOST" == "localhost" ]]; then
    URL_HOST="localhost"
  else
    URL_HOST="$BIND_HOST"
  fi
fi

case "$BIND_HOST" in
  127.0.0.1|localhost|::1) ;;
  *)
    printf '%s\n' \
      'SECURITY WARNING: non-loopback binding exposes the companion server.' \
      'Use TLS (wss://) and access control through a trusted proxy or authenticated tunnel.' >&2
    ;;
esac

WINDOWS_SHELL="false"
case "$(uname -s 2>/dev/null)" in
  MSYS*|MINGW*|CYGWIN*) WINDOWS_SHELL="true" ;;
esac

# Codex, Cursor, and Git Bash on Windows stop background processes when the
# launching tool call ends. Run in the foreground there.
if [[ "$FORCE_BACKGROUND" != "true" ]]; then
  if [[ -n "${CODEX_CI:-}" || -n "${CURSOR_AGENT:-}" || "$WINDOWS_SHELL" == "true" ]]; then
    FOREGROUND="true"
  fi
fi

# Generate unique session directory
SESSION_ID="$$-$(date +%s)"

if [[ -n "$PROJECT_DIR" ]]; then
  # The script changes directory before it starts the server, so a relative
  # path must become absolute here.
  if ! PROJECT_DIR="$(CDPATH='' cd -- "$PROJECT_DIR" 2>/dev/null && pwd)"; then
    echo '{"error": "--project-dir does not exist"}'
    exit 1
  fi
  SESSION_DIR="${PROJECT_DIR}/.superpowers/brainstorm/${SESSION_ID}"
else
  SESSION_DIR="/tmp/brainstorm-${SESSION_ID}"
fi

STATE_DIR="${SESSION_DIR}/state"
PID_FILE="${STATE_DIR}/server.pid"
LOG_FILE="${STATE_DIR}/server.log"

# Create fresh session directory with content and state peers
mkdir -p "${SESSION_DIR}/content" "$STATE_DIR"

# Keep mockups and the session capability out of git.
if [[ -n "$PROJECT_DIR" && ! -e "${PROJECT_DIR}/.superpowers/.gitignore" ]]; then
  echo '*' > "${PROJECT_DIR}/.superpowers/.gitignore"
fi

cd "$SCRIPT_DIR" || exit 1

# Resolve the harness PID (grandparent of this script).
# $PPID is the ephemeral shell the harness spawned to run us, it dies
# when this script exits. The harness itself is $PPID's parent.
OWNER_PID="$(ps -o ppid= -p "$PPID" 2>/dev/null | tr -d ' ')"
if [[ -z "$OWNER_PID" || "$OWNER_PID" == "1" ]]; then
  OWNER_PID="$PPID"
fi

# The session directory argument lets stop-server.sh recognize this process.
#
# Foreground mode for environments that reap detached/background processes.
# `exec` replaces this bash process with node, preserving PID so the value
# already written to PID_FILE refers to the actual server process.
if [[ "$FOREGROUND" == "true" ]]; then
  echo "$$" > "$PID_FILE"
  exec env BRAINSTORM_DIR="$SESSION_DIR" BRAINSTORM_HOST="$BIND_HOST" BRAINSTORM_URL_HOST="$URL_HOST" BRAINSTORM_PUBLIC_ORIGIN="$PUBLIC_ORIGIN" BRAINSTORM_OWNER_PID="$OWNER_PID" node server.cjs "$SESSION_DIR"
fi

# Start server, capturing output to log file
# Use nohup to survive shell exit; disown to remove from job table
nohup env BRAINSTORM_DIR="$SESSION_DIR" BRAINSTORM_HOST="$BIND_HOST" BRAINSTORM_URL_HOST="$URL_HOST" BRAINSTORM_PUBLIC_ORIGIN="$PUBLIC_ORIGIN" BRAINSTORM_OWNER_PID="$OWNER_PID" node server.cjs "$SESSION_DIR" > "$LOG_FILE" 2>&1 &
SERVER_PID=$!
disown "$SERVER_PID" 2>/dev/null
echo "$SERVER_PID" > "$PID_FILE"

# Wait for server-started message (check log file)
for i in {1..50}; do
  if grep -q "server-started" "$LOG_FILE" 2>/dev/null; then
    # Verify server is still alive after a short window (catches process reapers)
    alive="true"
    for _ in {1..20}; do
      if ! kill -0 "$SERVER_PID" 2>/dev/null; then
        alive="false"
        break
      fi
      sleep 0.1
    done
    if [[ "$alive" != "true" ]]; then
      echo "{\"error\": \"Server started but was killed. Retry in a persistent terminal with: $SCRIPT_DIR/start-server.sh${PROJECT_DIR:+ --project-dir $PROJECT_DIR} --host $BIND_HOST --url-host $URL_HOST${PUBLIC_ORIGIN:+ --public-origin $PUBLIC_ORIGIN} --foreground\"}"
      exit 1
    fi
    grep "server-started" "$LOG_FILE" | head -1
    exit 0
  fi
  sleep 0.1
done

# Timeout - server didn't start
echo '{"error": "Server failed to start within 5 seconds"}'
exit 1
