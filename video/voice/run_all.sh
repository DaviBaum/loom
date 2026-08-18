#!/usr/bin/env bash
# End-to-end: install + clone + synthesize every model. Each model is independent
# (its own venv reusing the system CUDA torch); a failure in one never blocks others.
cd "$(dirname "$0")" || exit 1
REF="reference/ref_a_01m30.wav"
log(){ echo "[$(date +%H:%M:%S)] $*"; }

run_model(){          # $1=venv  $2=pip-pkg  $3.. = synth arg-sets (pipe-joined)
  local venv="$1" pkg="$2"; shift 2
  log "=== $venv: create venv + pip install $pkg ==="
  python -m venv --system-site-packages "$venv" 2>&1 | tail -1
  local PY="$venv/Scripts/python.exe"
  "$PY" -m pip install -q --upgrade pip 2>&1 | tail -2
  if "$PY" -m pip install "$pkg" 2>&1 | tail -3; then
    log "$pkg installed"
  else
    log "!!! $pkg INSTALL FAILED — skipping"; return
  fi
  for args in "$@"; do
    log ">>> synth: $args"
    # shellcheck disable=SC2086
    if "$PY" synth.py $args --ref "$REF" 2>&1 | tail -20; then
      log "OK: $args"
    else
      log "!!! synth FAILED: $args"
    fi
  done
}

export COQUI_TOS_AGREED=1
log "########## VOICE CLONE RUN — 4 outputs expected ##########"

run_model ".venv-chatterbox" "chatterbox-tts" "--model chatterbox" "--model chatterbox --emotive"
run_model ".venv-f5"         "f5-tts"         "--model f5"
run_model ".venv-xtts"       "coqui-tts"      "--model xtts"

log "########## DONE ##########"
ls -la out/ 2>&1
