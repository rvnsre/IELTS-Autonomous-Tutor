import os, json, urllib.request, urllib.error
from pathlib import Path
MODES = ("reading","writing","listening","speaking","grammar","vocabulary","mock")
def ask(messages):
    url = os.getenv("IELTS_URL","http://localhost:11434/v1/chat/completions")
    headers = {"Content-Type":"application/json"}
    key = os.getenv("IELTS_API_KEY")
    if key: headers["Authorization"] = "Bearer " + key
    data = json.dumps({"model":os.getenv("IELTS_MODEL","qwen2.5:3b"),"messages":messages,"temperature":0.4}).encode()
    with urllib.request.urlopen(urllib.request.Request(url,data,headers),timeout=120) as response:
        return json.load(response)["choices"][0]["message"]["content"]
def prompt(mode):
    return {"role":"system","content":f"You are an IELTS tutor for an Azerbaijani B1 learner. Mode: {mode}. Teach step by step, use British English, explain mistakes in Azerbaijani when needed. Give one exercise at a time, wait for answers, then provide specific feedback. Use original practice material. Any band estimate is unofficial. Never claim to assess pronunciation from text."}
def main():
    mode="reading"
    history=[prompt(mode)]
    print("IELTS Autonomous Tutor | /mode, /reset, /quit")
    while True:
        try: user=input(f"{mode}> ").strip()
        except (EOFError, KeyboardInterrupt): break
        if user=="/quit": break
        if user=="/reset": history=[prompt(mode)]; continue
        if user.startswith("/mode"):
            chosen=user[5:].strip()
            if chosen not in MODES: print(", ".join(MODES)); continue
            mode=chosen; history=[prompt(mode)]; user="Start a practice lesson."
        if not user: continue
        try:
            answer=ask([history[0]]+history[1:][-16:]+[{"role":"user","content":user}])
        except (OSError, ValueError, KeyError, IndexError) as exc:
            print("AI connection failed:",exc); continue
        history.extend([{"role":"user","content":user},{"role":"assistant","content":answer}])
        print(answer)
if __name__=="__main__": main()
