import os, json, urllib.request, urllib.error, argparse, sqlite3, time, re
from pathlib import Path
from curriculum import instruction
from urllib.parse import urlsplit

MODES = ("reading","writing","listening","speaking","grammar","vocabulary","mock")
class TutorError(Exception): pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def config():
    url=os.getenv("IELTS_URL","http://localhost:11434/v1/chat/completions")
    p=urlsplit(url)
    local=p.hostname in ("localhost","127.0.0.1","::1")
    model=os.getenv("IELTS_MODEL","qwen2.5:3b")
    if p.username or p.password or p.fragment or p.query or not p.hostname:
        raise TutorError("Invalid API URL")
    if p.scheme!="https" and not (local and p.scheme=="http"):
        raise TutorError("HTTPS required for remote API")
    if (not local or model.endswith(":cloud")) and os.getenv("IELTS_ALLOW_CLOUD")!="1":
        raise TutorError("Cloud disabled. Set IELTS_ALLOW_CLOUD=1 to consent to sending lessons.")
    return url, model, os.getenv("IELTS_API_KEY","")

def ask(messages):
    url,model,key=config()
    headers={"Content-Type":"application/json"}
    if key: headers["Authorization"]="Bearer "+key
    data=json.dumps({"model":model,"messages":messages,"temperature":0.4,"max_tokens":1200,"stream":False}).encode()
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:
        with opener.open(urllib.request.Request(url,data,headers),timeout=90) as response:
            raw=response.read(2_000_001)
        if len(raw)>2_000_000: raise TutorError("API response too large")
        answer=json.loads(raw)["choices"][0]["message"]["content"]
        if not isinstance(answer,str) or not answer.strip(): raise TutorError("Empty AI response")
        return answer
    except urllib.error.HTTPError as e:
        raise TutorError(f"API HTTP {e.code}; check model, endpoint and credentials") from None
    except (OSError,ValueError,KeyError,IndexError,TypeError):
        raise TutorError("API unavailable or invalid response; check server and model") from None

def prompt(mode,level="B1",exam="academic"):
    if mode not in MODES: raise ValueError("Unknown mode")
    return {"role":"system","content":f"You are an IELTS {exam} tutor. Learner level {level}. Mode: {mode}. Skill protocol: {instruction(mode)} Teach British English, explain errors in Azerbaijani. One original exercise at a time; wait for answer, then explain corrections. In mock mode withhold answers until submission. Writing feedback: task response, coherence, vocabulary, grammar. Never claim official band scores or assess pronunciation from text."}

def clean(text):
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]","",text)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--level",choices=["A1","A2","B1","B2","C1","C2"],default="B1")
    parser.add_argument("--exam",choices=["academic","general"],default="academic")
    parser.add_argument("--doctor",action="store_true")
    args=parser.parse_args()
    if args.doctor:
        try: print(clean(ask([{"role":"user","content":"Reply OK"}]))); return 0
        except TutorError as e: print(e); return 1
    mode="reading"; history=[prompt(mode,args.level,args.exam)]
    db=None
    try:
        folder=Path.home()/".ielts-tutor"; folder.mkdir(exist_ok=True)
        db=sqlite3.connect(folder/"progress.sqlite")
        db.execute("CREATE TABLE IF NOT EXISTS practice (mode TEXT, ts INTEGER)")
        db.commit()
    except (OSError,sqlite3.Error):
        if db: db.close()
        db=None
        print("Progress storage unavailable; continuing without it.")
    print("IELTS Tutor V3 | /help /mode /reset /stats /quit")
    try:
        while True:
            user=input(f"{mode}> ").strip()
            if user=="/quit": break
            if user=="/help": print("Modes: "+", ".join(MODES)); continue
            if user=="/stats":
                print(db.execute("SELECT mode,COUNT(*) FROM practice GROUP BY mode").fetchall() if db else "Unavailable"); continue
            if user=="/reset": history=[prompt(mode,args.level,args.exam)]; continue
            if user.startswith("/mode "):
                chosen=user[6:].strip().lower()
                if chosen not in MODES: print(", ".join(MODES)); continue
                mode=chosen; history=[prompt(mode,args.level,args.exam)]; user="Start a practice lesson."
            elif user.startswith("/"): print("Unknown command. /help"); continue
            if not user: continue
            if len(user)>12000: print("Input too long (12000 characters)."); continue
            msg={"role":"user","content":user}
            try: answer=ask(history+[msg])
            except TutorError as e: print(e); continue
            history=[history[0]]+(history[1:]+[msg,{"role":"assistant","content":answer[:16000]}])[-12:]
            print(clean(answer))
            if db:
                try: db.execute("INSERT INTO practice VALUES (?,?)",(mode,int(time.time()))); db.commit()
                except sqlite3.Error: print("Could not save progress.")
    except (EOFError,KeyboardInterrupt): print("\nSession ended.")
    finally:
        if db: db.close()
    return 0
if __name__=="__main__": raise SystemExit(main())
