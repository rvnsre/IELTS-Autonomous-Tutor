# IELTS Autonomous Tutor V2
Local-first IELTS practice CLI by Collective Human. Python 3.10+; core has no third-party dependencies.

## Setup
Install Python and Ollama from their official websites. Start Ollama and run:
```sh
ollama pull qwen2.5:3b
python tutor.py --doctor
python tutor.py --level B1 --exam academic
```
On Linux/macOS use python3 if needed. Windows: start.bat. Linux/macOS: sh start.sh.
Commands: /help, /mode reading (or writing, listening, speaking, grammar, vocabulary, mock), /reset, /stats, /quit.
Progress counts successful AI exchanges, not proficiency; stored locally in ~/.ielts-tutor/progress.sqlite. Delete that file to reset counts.

## Providers
Default local Ollama endpoint http://localhost:11434/v1/chat/completions. For LM Studio set IELTS_URL to its local chat completions endpoint and IELTS_MODEL to its loaded model ID. For remote OpenAI-compatible endpoints set IELTS_URL, IELTS_MODEL, IELTS_API_KEY and IELTS_ALLOW_CLOUD=1 using environment variables. Remote mode sends lesson messages to the provider and may cost money. No automatic cloud fallback. Local server configuration must itself be trusted; use a downloaded local model for offline operation. HTTPS required for remote endpoints.

## Whiteboard
Run python whiteboard.py (Tkinter required; on some Linux systems install python3-tk). Manual drawing only. No autonomous desktop control or audio assessment yet. Listening and speaking are text-based practice. Mock mode is AI-guided, not a standardized timed exam. Band estimates are unofficial.

## Tests
python -m unittest discover -s tests -v
CI checks Python on Windows, macOS and Linux. Real model and GUI tests require a local installation.
