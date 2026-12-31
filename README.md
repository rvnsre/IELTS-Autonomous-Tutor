# IELTS Autonomous Tutor
Local-first IELTS practice CLI by Collective Human.

## Quick start
Install Python 3.10+ and Ollama, then run `ollama pull qwen2.5:3b` and `python tutor.py`.
For LM Studio or cloud OpenAI-compatible APIs set IELTS_URL, IELTS_MODEL and IELTS_API_KEY. Default URL is http://localhost:11434/v1/chat/completions. Cloud mode sends lesson messages to the selected provider.
Commands: /mode reading, writing, listening, speaking, grammar, vocabulary, mock; /reset; /quit.
Optional desktop whiteboard: python whiteboard.py. Install pyautogui for optional pointer demonstrations. Linux Wayland may block pointer automation; macOS requires accessibility permission.
AI feedback is unofficial, not a certified IELTS score. Listening and speaking currently use text-based practice; audio recording and assessment are not implemented.
