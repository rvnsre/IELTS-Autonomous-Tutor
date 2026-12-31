import tkinter as tk
from tkinter import ttk
import threading, queue, subprocess, sys, json, textwrap
from tutor import ask, prompt, clean

def lesson(raw):
    try:
        obj=json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())
        pages=obj["pages"]
        if not isinstance(pages,list): raise ValueError()
        result=[]
        for p in pages[:8]:
            if not isinstance(p,dict): continue
            result.append((str(p.get("title","Lesson"))[:100],str(p.get("text",""))[:1800],str(p.get("highlight",""))[:100]))
        if result: return result
    except (ValueError,KeyError,TypeError,AttributeError): pass
    return [("IELTS lesson",clean(raw)[:3000],"")]

class Teacher:
    def __init__(self,root):
        self.root=root; self.q=queue.Queue(); self.busy=False; self.pages=[]; self.index=0; self.generation=0; self.speech=None
        self.history=[prompt("grammar")]
        root.title("IELTS V4 | Live Teacher"); root.geometry("1100x760")
        self.mode=tk.StringVar(value="grammar"); self.voice=tk.BooleanVar(value=True)
        bar=ttk.Frame(root); bar.pack(fill="x",padx=12,pady=8)
        ttk.Combobox(bar,textvariable=self.mode,values=("grammar","reading","writing","listening","speaking","vocabulary","mock"),state="readonly").pack(side="left")
        ttk.Checkbutton(bar,text="Voice",variable=self.voice).pack(side="left")
        ttk.Button(bar,text="Previous",command=lambda:self.navigate(-1)).pack(side="right")
        ttk.Button(bar,text="Next",command=lambda:self.navigate(1)).pack(side="right")
        ttk.Button(bar,text="Stop voice",command=self.stop_voice).pack(side="right")
        self.canvas=tk.Canvas(root,bg="#f8fafc",highlightthickness=0); self.canvas.pack(fill="both",expand=True,padx=12)
        self.canvas.create_text(30,40,anchor="nw",text="Ask your IELTS teacher a question.",font=("Arial",24),fill="#17365d")
        self.status=tk.StringVar(value="Ready | Local AI by default")
        ttk.Label(root,textvariable=self.status).pack(fill="x",padx=12)
        bottom=ttk.Frame(root); bottom.pack(fill="x",padx=12,pady=12)
        self.entry=ttk.Entry(bottom); self.entry.pack(side="left",fill="x",expand=True); self.entry.bind("<Return>",lambda e:self.submit())
        ttk.Button(bottom,text="Ask",command=self.submit).pack(side="left")
        ttk.Button(bottom,text="Mic (8 sec)",command=self.record).pack(side="left")
        self.root.after(60,self.poll); root.protocol("WM_DELETE_WINDOW",self.close)
    def stop_voice(self):
        if self.speech and self.speech.poll() is None: self.speech.terminate()
        self.speech=None
    def close(self):
        self.stop_voice(); self.root.destroy()
    def submit(self):
        question=self.entry.get().strip()
        if self.busy or not question: return
        self.entry.delete(0,"end"); self.busy=True; self.stop_voice(); self.status.set("Preparing lesson...")
        mode=self.mode.get()
        messages=[prompt(mode)]+self.history[1:][-8:]+[{"role":"user","content":question+"\nReturn JSON only: {\"pages\":[{\"title\":\"short title\",\"text\":\"short explanation with examples, max 100 words\",\"highlight\":\"key rule\"}]}. Use 1-4 pages."}]
        def work():
            try: self.q.put(("lesson",(question,ask(messages))))
            except Exception as e: self.q.put(("error",str(e)))
        threading.Thread(target=work,daemon=True).start()
    def record(self):
        if self.busy: return
        self.stop_voice(); self.busy=True; self.status.set("Recording for 8 seconds, then transcribing locally...")
        def work():
            try:
                import sounddevice as sd
                from faster_whisper import WhisperModel
                audio=sd.rec(128000,samplerate=16000,channels=1,dtype="float32"); sd.wait()
                model=WhisperModel("base",device="cpu",compute_type="int8")
                segments,_=model.transcribe(audio.flatten(),vad_filter=True)
                self.q.put(("mic"," ".join(s.text for s in segments).strip()))
            except Exception as e: self.q.put(("error",str(e)))
        threading.Thread(target=work,daemon=True).start()
    def poll(self):
        try:
            while True:
                kind,value=self.q.get_nowait(); self.busy=False
                if kind=="error": self.status.set("Error: "+value)
                elif kind=="mic":
                    self.entry.delete(0,"end"); self.entry.insert(0,value); self.status.set("Review transcription, then Ask.")
                else:
                    question,raw=value
                    self.history=(self.history+[{"role":"user","content":question},{"role":"assistant","content":raw[:8000]}])[-9:]
                    self.pages=lesson(raw); self.index=0; self.render()
        except queue.Empty: pass
        self.root.after(60,self.poll)
    def navigate(self,delta):
        if self.pages:
            self.index=max(0,min(len(self.pages)-1,self.index+delta)); self.render()
    def render(self):
        self.stop_voice(); self.generation+=1; token=self.generation
        title,body,key=self.pages[self.index]; self.canvas.delete("all")
        width=max(300,self.canvas.winfo_width()-70)
        self.canvas.create_text(35,30,anchor="nw",text=title,font=("Arial",25,"bold"),fill="#17365d",width=width)
        self.canvas.create_line(35,75,min(width,450),75,fill="#2563eb",width=3)
        item=self.canvas.create_text(35,100,anchor="nw",text="",font=("Arial",17),fill="#172033",width=width)
        words=body.split()
        def animate(i):
            if token!=self.generation: return
            self.canvas.itemconfigure(item,text=" ".join(words[:i]))
            if i<len(words): self.root.after(55,lambda:animate(i+1))
            elif key:
                y=self.canvas.bbox(item)[3]+20
                mark=self.canvas.create_text(45,y,anchor="nw",text=key,font=("Arial",17,"bold"),fill="#b91c1c",width=width-20)
                x1,y1,x2,y2=self.canvas.bbox(mark)
                self.canvas.create_rectangle(x1-8,y1-5,x2+8,y2+5,outline="#dc2626",width=2)
                self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        animate(1)
        self.status.set(f"Page {self.index+1}/{len(self.pages)}")
        if self.voice.get():
            self.speech=subprocess.Popen([sys.executable,"voice_out.py",title+". "+body],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
if __name__=="__main__":
    root=tk.Tk(); Teacher(root); root.mainloop()
