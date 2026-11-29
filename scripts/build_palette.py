"""Build the Foundations color palette with FinBERT. start.py runs this for you.

FinBERT scores 300 tweets from the Hugging Face dataset (see ml/dataset.py). Each color's size is
the share of tweets FinBERT put in that mood, and the most confident tweet becomes the example.
Because people labeled every tweet, this also checks how often FinBERT agrees with them.

If the dataset couldn't be downloaded, it falls back to data/sample_10k_sentences.txt
(sentences written in a 10-K style, not real quotes) and skips the accuracy check.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ml import dataset  # noqa: E402
from ml.sentiment import get_sentiment  # noqa: E402

N = 300

if dataset.is_downloaded():
    sample = dataset.load().sample(min(N, len(dataset.load())), random_state=22)
    texts, human = sample["text"].tolist(), sample["sentiment"].tolist()
    source = "Twitter Financial News Sentiment (Hugging Face)"
else:
    texts = [s.strip() for s in (ROOT / "data" / "sample_10k_sentences.txt").read_text().splitlines()
             if s.strip()]
    human = None
    source = "Sample sentences written in 10-K style"

print(f"      scoring {len(texts)} texts with FinBERT...")
results = [(t, get_sentiment(t)) for t in texts]
engine = results[0][1]["source"] if results else "none"

#accuracy against the human labels, and the baseline of always guessing the most common label
accuracy = baseline = None
if human:
    accuracy = sum(r["label"] == h for (_, r), h in zip(results, human)) / len(human)
    baseline = max(human.count(lab) for lab in set(human)) / len(human)
    print(f"      FinBERT matched the human labels {accuracy:.0%} of the time "
          f"(always guessing the most common label: {baseline:.0%})")

#the joke names for each mood
TOKENS = {
    "positive": {"name": "Guidance Green", "hex": "#00B37E",
                 "usage": "For headlines, growth numbers, and anything that beat last quarter."},
    "neutral": {"name": "Cautious Optimism Blue", "hex": "#2337E6",
                "usage": "For body copy, risk factors and forward-looking statements."},
    "negative": {"name": "Write-Down Red", "hex": "#E5484D",
                 "usage": "Save it for competitors. If you have to use it, keep it under 8pt."},
}

palette = []
for label, token in TOKENS.items():
    matches = [(t, r["scores"].get(label, 0)) for t, r in results if r["label"] == label]
    share = len(matches) / len(results) if results else 0
    example = max(matches, key=lambda m: m[1])[0] if matches else None
    palette.append({**token, "label": label, "share": round(share, 3),
                    "count": len(matches), "example": example})

out = {"source": source, "engine": engine, "n": len(results), "accuracy": accuracy,
       "baseline": baseline, "palette": palette}
(ROOT / "data" / "palette.json").write_text(json.dumps(out, indent=2))
for p in palette:
    print(f"      {p['name']:<24} {p['share']:.0%}")
