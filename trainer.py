"""Offline adaptive practice; no API or model download required."""
import argparse, sqlite3
from pathlib import Path
from curriculum import DRILLS, correct, select_drills
def run(mode="all",count=8):
    folder=Path.home()/".ielts-tutor"
    folder.mkdir(exist_ok=True)
    with sqlite3.connect(folder/"training.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS attempts (id INTEGER, passed INTEGER)")
        stats={i:(n,p) for i,n,p in db.execute("SELECT id,COUNT(*),SUM(passed) FROM attempts GROUP BY id")}
        total=passed=0
        for i,(_,question,answer,explanation) in select_drills(mode,stats)[:count]:
            print(question)
            try: response=input("> ")
            except (EOFError,KeyboardInterrupt): break
            if response.strip()=="/quit": break
            ok=correct(response,answer)
            total+=1; passed+=int(ok)
            db.execute("INSERT INTO attempts VALUES (?,?)",(i,int(ok)))
            db.commit()
            print(("Correct!" if ok else "Answer: "+answer)+" | "+explanation)
        print(f"Practice score: {passed}/{total}. Not an IELTS band.")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=["all","grammar","reading","vocabulary"],default="all")
    p.add_argument("--count",type=int,choices=range(1,13),default=8)
    a=p.parse_args(); run(a.mode,a.count)
if __name__=="__main__": main()
