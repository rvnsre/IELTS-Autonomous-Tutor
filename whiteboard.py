import tkinter as tk
def main():
    root=tk.Tk(); root.title("IELTS Whiteboard"); root.geometry("1000x650")
    toolbar=tk.Frame(root); toolbar.pack(fill="x")
    canvas=tk.Canvas(root,bg="white"); canvas.pack(fill="both",expand=True)
    last=[None]; color=["#1749b0"]
    def start(e): last[0]=(e.x,e.y)
    def draw(e):
        if last[0]:
            canvas.create_line(*last[0],e.x,e.y,fill=color[0],width=3,capstyle="round")
        last[0]=(e.x,e.y)
    canvas.bind("<Button-1>",start); canvas.bind("<B1-Motion>",draw)
    tk.Button(toolbar,text="Clear",command=lambda:canvas.delete("all")).pack(side="left")
    for c in ("#1749b0","#d02020","#222222"):
        tk.Button(toolbar,text=c,fg=c,command=lambda c=c:color.__setitem__(0,c)).pack(side="left")
    root.mainloop()
if __name__=="__main__": main()
