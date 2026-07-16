from pathlib import Path
import mir_eval as mir
import numpy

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
        a = chord_check(prev_chord)
        if a != -1:
            b = chord_check(chords[y])
            if b != -1: 
                if transition_count.get(transition) is None:
                    transition_count[transition] = 1
                    matrix[a,b] += 1
                else:
                    transition_count[transition] += 1
                    matrix[a,b] += 1
        prev_chord = chords[y]
    return prev_chord

for file_path in root.rglob("1217/salami_chords.txt"):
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

print(matrix.sum())
smoothed = matrix + 1
transition_probs = smoothed / smoothed.sum(axis=1, keepdims=True)

p = 0.9
A = numpy.zeros((24, 24))
for i in range(24):
    off = transition_probs[i].copy()
    off[i] = 0
    off = off / off.sum() * (1 - p)
    A[i] = off
    A[i, i] = p

numpy.save("transition_matrix.npy", A)
numpy.savetxt("transition_matrix.txt", A, delimiter=",", fmt="%.6f")