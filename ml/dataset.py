"""The Hugging Face dataset: Twitter Financial News Sentiment (zeroshot/twitter-financial-news-sentiment).

2,388 finance tweets and headlines (the validation split), each labeled by people as bearish,
bullish or neutral. MIT license. start.py downloads it once to data/finance_tweets.csv.

The site uses it two ways:
    - the Foundations palette scores a sample with FinBERT and checks FinBERT against the human labels
    - Neobank Mode's "random headline" button pulls a real tweet from it
"""
from pathlib import Path

import pandas as pd

URL = ("https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment"
       "/resolve/main/sent_valid.csv")
PATH = Path(__file__).resolve().parent.parent / "data" / "finance_tweets.csv"

#the dataset's numbers -> FinBERT's words
LABELS = {0: "negative", 1: "positive", 2: "neutral"}   #0 bearish, 1 bullish, 2 neutral


def download():
    from ml.finbert import _download   #same downloader FinBERT uses (handles Mac certificates)
    PATH.parent.mkdir(parents=True, exist_ok=True)
    _download([URL], PATH)


def is_downloaded():
    return PATH.exists()


_cache = {}


def load():
    """The tweets as a DataFrame with columns text, label (0/1/2) and sentiment (word)."""
    if "df" not in _cache:
        df = pd.read_csv(PATH)
        df["sentiment"] = df["label"].map(LABELS)
        _cache["df"] = df.dropna(subset=["text", "sentiment"]).reset_index(drop=True)
    return _cache["df"]


def random_row():
    row = load().sample(1).iloc[0]
    return {"text": row["text"], "human_label": row["sentiment"]}
