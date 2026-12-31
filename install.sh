#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; assert sys.version_info >= (3,10)' 2>/dev/null; then
  case "$(uname -s)" in
    Darwin) if command -v brew >/dev/null 2>&1; then brew install python; else echo 'Install Python 3.10+ from python.org and rerun.'; exit 1; fi ;;
    Linux) if command -v apt-get >/dev/null 2>&1; then sudo apt-get update && sudo apt-get install -y python3; elif command -v dnf >/dev/null 2>&1; then sudo dnf install -y python3; elif command -v pacman >/dev/null 2>&1; then sudo pacman -S --needed python; else echo 'Install Python 3.10+ and rerun.'; exit 1; fi ;;
    *) echo 'Unsupported OS'; exit 1 ;;
  esac
fi
python3 -c 'import sys; assert sys.version_info >= (3,10)'
python3 -m unittest discover -s tests -v
if command -v ollama >/dev/null 2>&1 && ollama pull qwen2.5:3b; then
  exec python3 tutor.py
fi
echo 'AI unavailable. Starting offline training. Install/start Ollama for AI mode: https://ollama.com/download'
exec python3 trainer.py
