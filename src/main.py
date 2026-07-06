from pathlib import Path

current_directory = str(Path(__file__).parent) + "/billboard"
root = Path(__file__).parent / "billboard"

transition_count = {}
last_chord = None
notes = ["A","B","C","D","E","F","G"]

def chord_search(bar, prev_chord):
    chords = bar.split()
    x = len(chords)
    for y in range(0,x):
        if chords[y] == ".":
            continue
        elif chords[y] == "N":
            prev_chord = None
            continue
        elif prev_chord == chords[y]:
            continue
        elif prev_chord is None:
            prev_chord = chords[y]
            continue
        transition = prev_chord + "-" + chords[y]
        print(transition)
        if transition_count.get(transition) is None:
            transition_count[transition] = 1
        else:
            transition_count[transition] += 1
        prev_chord = chords[y]
    return prev_chord

for file_path in root.rglob("0154/salami_chords.txt"):
    with file_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            cnt = line.count("|") - 1
            if cnt > 0:
                while cnt > 0:
                    x = line.find("|")
                    x += 1
                    y = line.find("|", x)
                    chords = line[x:y].strip()
                    last_chord = chord_search(chords, last_chord)
                    line = line[y:]
                    cnt -= 1
        last_chord = None
    print(file_path)