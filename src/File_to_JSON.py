from pathlib import Path
import numpy
import json

current_directory = str(Path(__file__).parent) + "/billboard"
root = Path(__file__).parent / "billboard"
all_songs = []
failed = []
seen = set()
dupes = []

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
        try:
            time = 0.0
            song = {} 
            sectioncnt, cnt, time = 0,0,0
            chords = None
            segments, tonic, metre = [],[],[]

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
                    metre =  line
                elif line.lower().startswith("# tonic:"):
                    line = line[len("# tonic:"):].strip()
                    tonic.append([line,time, "tonic starts at next line's time"])
                elif line.strip() == "":
                    continue
                else:
                    if "|" in line:
                        x = line.find("|")
                        x += 1
                        y = line.rfind("|")
                        c = line[x:y].strip()
                        chords = chord_search(c)
                        line = line[:x].strip()
                    time, section = process_start(line)
                    if chords == None:
                        segments.append({"start":time, "section":section, "chord":None})
                        sectioncnt += 1
                    else:
                        #print(chords)
                        for chord in chords:
                            segments.append({"start":time, "section":section, "chord":chord})
                        chords = None
            for x in range(len(segments)-1):
                if segments[x]["start"] < segments[x+1]["start"]:
                    for b in range(cnt,x+1):
                        segments[b]["end"] = segments[x+1]["start"]
                    cnt = x+1
            if {"title": song["title"], "artist": song["artist"]} not in all_songs:
                all_songs.append({"title": song["title"], "artist": song["artist"]})
            song["tonic"] = tonic
            song["metre"] = metre
            song["segments"] = segments
            title = song["title"]
            artist = song["artist"]
            key = f"{title}_{artist}"
            if key in seen:
                dupes.append(key)
            seen.add(key)
            save = Path(__file__).parent / "JSON files" / f"{title}_{artist}.json"
            with save.open("w", encoding="utf-8") as f:
                json.dump(song, f, indent=2)
        except Exception as e:
            failed.append((file_path, str(e)))

print(f"Failed: {len(failed)}")
for fp, err in failed:
    print(fp, "->", err)

with open("song_list.txt", "w")as f:
    for g in all_songs:
        f.write(f"{g["title"]}:\t {g["artist"]}\n")
dupes = sorted(dupes)
with open("dupes.txt", "w")as f:
    for dupe in dupes:
        print(dupe)
        f.write(f"{dupe}\n")



