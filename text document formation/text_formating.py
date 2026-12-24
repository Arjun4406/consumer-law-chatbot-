import os
import re
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(BASE_DIR, "acts.txt")

with open(file_path, "r", encoding="utf-8") as file:
    raw = file.read()


# 1. Cleaning
text = raw.split("STATEMENT OF OBJECTS AND REASONS")[0]   # ye law ka part nahi hai
text = re.sub(r"^\s*IndiaCode\s*\n(\s*\d{1,2}\s*\n)?", "", text, flags=re.M)  # header + page no.
text = re.sub(r"^\s*\d\. (Ins|Subs)\. by Act.*$", "", text, flags=re.M)        # footnotes
text = re.sub(r"\bdate1\b", "date", text)
text = re.sub(r"\d\[ ?", "", text).replace("]]", "")     # amendment markers
text = re.sub(r"[ \t]+", " ", text)

# 2. Har section ka start dhoondo (1, 2, 3... sequence me)
starts, pos = [], 0
for n in range(1, 108):
    m = re.compile(rf"^ ?{n}\. +([A-Z][^—]{{3,250}}?)\. ?—", re.M).search(text, pos)
    if not m:
        print("Section nahi mila:", n)
        continue
    starts.append((n, " ".join(m.group(1).split()), m.start()))
    pos = m.end()

chapters = [(m.start(), m.group(1), " ".join(m.group(2).split()))
            for m in re.finditer(r"^ ?CHAPTER ([IVX]+)\s*\n(.+)$", text, re.M)]

def join_lines(s):
    # PDF ki tooti lines jodo, par (1), (a), (i) wali list alag rakho
    s = re.sub(r"\n\s*\n", "\n", s)
    s = re.sub(r"\n(?! ?\(|Provided|Explanation)", " ", s)
    return re.sub(r" +", " ", s).strip()

def split_big(body, limit=3000):
    # sirf (1), (2), (3)... se pehle todo, taaki koi clause beech me na kate
    parts, cur = [], ""
    for block in re.split(r"\n(?= ?\(\d+\) )", body):
        if cur and len(cur) + len(block) > limit:
            parts.append(cur.strip()); cur = ""
        cur += block + "\n"
    return parts + [cur.strip()]

# 3. Har section ki alag file (bada ho to parts me)
out = Path(os.getenv("KNOWLEDGE_BASE_DIR"))
out.mkdir(parents=True, exist_ok=True)

for i, (n, title, start) in enumerate(starts):
    end = starts[i + 1][2] if i + 1 < len(starts) else len(text)
    body = re.split(r"^ ?CHAPTER [IVX]+", text[start:end], flags=re.M)[0]
    ch = [c for c in chapters if c[0] < start]
    ch_no, ch_name = ch[-1][1:] if ch else ("", "")

    parts = split_big(join_lines(body))
    for p, part in enumerate(parts, 1):
        suffix = f"_part_{p}" if len(parts) > 1 else ""
        content = (
            f"Consumer Protection Act, 2019\n"
            f"Chapter {ch_no}: {ch_name}\n"
            f"Section {n}: {title}" + (f" (Part {p} of {len(parts)})" if len(parts) > 1 else "") + "\n\n"
            f"{part}\n"
        )
        (out / f"section_{n}{suffix}.txt").write_text(content, encoding="utf-8")

print(len(starts), "sections ki files ban gayi:", out.resolve())
