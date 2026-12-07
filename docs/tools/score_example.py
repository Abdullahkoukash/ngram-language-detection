"""Recompute the README example from WiLI-2018's x_train.txt and y_train.txt.
Usage: python docs/tools/score_example.py /path/to/wili-2018 > docs/example.json
"""
import ast
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[2]
cells = json.loads((root / "LID.ipynb").read_text())["cells"]
# Use the notebook's normalization verbatim, without executing notebook I/O.
src = next("".join(c["source"]) for c in cells if "".join(c["source"]).startswith("def text_vorverarbeiten("))
env = {"re": re}
exec(compile(ast.parse(src), "notebook-normalization", "exec"), env)
clean = env["text_vorverarbeiten"]
data = Path(sys.argv[1])
by_language = defaultdict(list)
with (data / "x_train.txt").open(encoding="utf-8") as xs, (data / "y_train.txt").open(encoding="utf-8") as ys:
    for text, label in zip(xs, ys, strict=True):
        by_language[label.strip()].append(text)
sentence = "Heute scheint die Sonne"
text = clean(sentence)
windows = [text[i:i+4] for i in range(len(text)-3)]
# Keep just the query counts per language, plus the full shared vocabulary.
wanted = set(windows)
vocab, stats = set(), {}
parts = []
for lang, lines in by_language.items():
    corpus = clean(" ".join(lines))
    grams = (corpus[i:i+4] for i in range(len(corpus)-3))
    counts = Counter(grams)
    stats[lang] = (sum(counts.values()), {g: counts[g] for g in wanted})
    parts.append(corpus)
combined = clean(" " + " ".join(parts))
vocab.update(combined[i:i+4] for i in range(len(combined)-3))
scores = {lang: 0. for lang in stats}
steps = []
for gram in windows:
    for lang, (size, counts) in stats.items():
        scores[lang] += math.log2((1+counts[gram]) / (len(vocab)+size))
    steps.append([[k, scores[k]/len(stats)] for k in sorted(scores,key=scores.get,reverse=True)[:3]])
print(json.dumps(dict(sentence=sentence, windows=windows, rankings=steps), indent=2))
