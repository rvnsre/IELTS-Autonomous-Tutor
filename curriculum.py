"""Original offline drills and skill-specific teaching instructions."""
SKILLS = {
"reading": "Teach skimming, scanning, paraphrase matching, True/False/Not Given and evidence location. Require a quotation or explanation after each answer.",
"writing": "Distinguish Academic Task 1 reports from General Task 1 letters. Task 2: thesis, argument, evidence and cohesion. Give rubric-specific feedback and a revision task.",
"listening": "Use original scripts, prediction, distractors, spelling and note completion. Text practice is not audio assessment.",
"speaking": "Simulate Parts 1, 2 and 3, develop answers with examples, and correct grammar and vocabulary. Do not assess pronunciation without audio.",
"grammar": "Diagnose errors, explain the rule, contrast examples, and require a corrected sentence followed by retrieval practice.",
"vocabulary": "Teach collocations, word families, register, paraphrases and contextual retrieval, not isolated memorisation.",
"mock": "Use original questions, withhold solutions until submission, distinguish practice feedback from official scores."
}
DRILLS = [
("grammar","She ___ to university every day. (go/goes)","goes","Third-person singular takes -s."),
("grammar","If I ___ more time, I would study. (had/have)","had","Second conditional uses past simple."),
("grammar","The results ___ published yesterday. (was/were)","were","Plural subject requires were."),
("grammar","I have lived here ___ 2020. (since/for)","since","Since introduces a starting point."),
("vocabulary","Complete: ___ a decision. (make/do)","make","Make a decision is a collocation."),
("vocabulary","Complete: ___ research. (conduct/build)","conduct","Conduct research is academic usage."),
("vocabulary","Complete: a significant ___ in prices. (increase/increasing)","increase","A noun follows the adjective."),
("vocabulary","Complete: ___ evidence. (strong/heavy)","strong","Strong evidence is the usual collocation."),
("reading","Text: The library closes at six on Fridays. Claim: It closes at six on Fridays. True/False/Not Given?","true","The statement matches the text."),
("reading","Text: The library closes at six on Fridays. Claim: It closes at eight on Fridays. True/False/Not Given?","false","The statement contradicts the text."),
("reading","Text: The library closes at six on Fridays. Claim: It has 500 books. True/False/Not Given?","not given","The number of books is not stated."),
("reading","Text: Cycling reduced travel costs but took longer. What increased: time or cost?","time","Took longer means more time.")
]
def instruction(mode):
    return SKILLS[mode]
def normalise(s):
    return " ".join(s.casefold().strip().rstrip(".").split())
def correct(answer, expected):
    return normalise(answer)==normalise(expected)
def select_drills(mode, attempts):
    pool=[(i,d) for i,d in enumerate(DRILLS) if mode=="all" or d[0]==mode]
    return sorted(pool,key=lambda pair: (attempts.get(pair[0],(0,0))[1]-attempts.get(pair[0],(0,0))[0],attempts.get(pair[0],(0,0))[0],pair[0]))
