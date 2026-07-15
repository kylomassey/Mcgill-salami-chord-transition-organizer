from pathlib import Path
import mir_eval as mir
import numpy
import json

current_directory = str(Path(__file__).parent) + "/billboard"
root = Path(__file__).parent / "billboard"

transition_count = {}
matrix = numpy.zeros((24,24))
last_chord = None
notes = ["A","B","C","D","E","F","G"]

def chord_check(x):
    try:
        root, chord, bass = mir.chord.encode(x)
    except mir.chord.InvalidChordException:
        return -1
    if chord[3] == chord[4]:
        return -1
    return root * 2 if chord[4] else root * 2 + 1

def chord_search(line):
    chords = []
    bars = line.split("|")
    for item in bars:
        chords.extend(item.split())
    return chords

def process_start(line):
    text = line.split()
    time = 0
    section = None
    for x in range(len(text)):
        item = text[x].strip(",")
        if x == 0:
            time = float(item)
        elif len(item) > 1:
            section = item
    return time, section

for file_path in root.rglob("salami_chords.txt"):
    with file_path.open(encoding="utf-8") as f:
        song = {}
        totaltime = 0.0
        chords = None
        segments = []
        sectioncnt = 0
        for line in f:
            line = line.strip()
            if line.lower().startswith("# title:"):
                line = line[8:].strip()
                song["title"] = line
            elif line.lower().startswith("# artist:"):
                line = line[len("# artist:"):].strip()
                song["artist"] =  line
            elif line.lower().startswith("# metre:"):
                line = line[len("# metre:"):].strip()
                song["metre"] =  line
            elif line.lower().startswith("# tonic:"):
                line = line[len("# tonic:"):].strip()
                song["tonic"] =  line
            elif line.strip() == "":
                pass
            else:
                if "|" in line:
                    x = line.find("|")
                    x += 1
                    y = line.find("|", x)
                    c = line[x:y].strip()
                    chords = chord_search(c)
                    line = line[:x].strip()
                time, section = process_start(line)
                if chords == None:
                    segments.append({"start":time, "section":section, "chord":"none"})
                    sectioncnt += 1
                else:
                    for chord in chords:
                        segments.append({"start":time, "section":section, "chord":chord})
                
    print(file_path)


