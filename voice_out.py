import sys
import pyttsx3
if __name__=="__main__":
    engine=pyttsx3.init()
    engine.setProperty("rate",155)
    engine.say(sys.argv[1])
    engine.runAndWait()
