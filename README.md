# Material Weakness

*A design language with known deficiencies.*

Material Weakness is a satirical design system for finance, built in Flask as my final project for Python: Data Science. It looks like the brand guidelines site a fintech company would publish, except every rule is about making financial numbers look better than they are. The project argues that the way a number is designed changes what people believe about it, and it tests that with a small experiment.

To run it:

```bash
python3 start.py
```

It installs anything missing and downloads the data and FinBERT, which is about 440 MB on the first run. Then the site opens at http://127.0.0.1:5050.

## Background

Finance has always used design to manage how people feel about money. Banks built marble lobbies to look trustworthy, and trading terminals look dense because complexity reads as expertise. Fintech apps went soft instead, with rounded cards and confetti when you buy a stock. A lot of these choices now live in design systems, which read as neutral style guides but end up deciding things like which time period a chart shows.

Material Weakness writes those unspoken rules down as if they were official guidelines ("Y-axes should start wherever the story starts"). Each page applies a rule to real data, and each one ends with a "What actually happened" note showing the plain numbers.

## Models

FinBERT ([`ProsusAI/finbert`](https://huggingface.co/ProsusAI/finbert)) is a BERT model fine-tuned on financial news. It labels text as positive, negative or neutral the way a finance reader would. When you type a headline on the Spin Dashboard, its label picks the chart mood. It also scores sentences in the voice checker and decides whether the parody app screen celebrates or calms you down.

The forecaster is a small PyTorch network I built the way we did in class. It takes the last 10 daily returns and predicts the next one, using two hidden layers (64 and 32 neurons, ReLU) and MSE loss. I split the data by time, training on the first 80% and testing on the last 20%, so it never sees the future. It doesn't beat guessing. On the test period it called the next day's direction right 49.9% of the time against 51.0% for always guessing "up," and its test MSE was 0.879 against 0.766 for predicting the average return. The training loss kept falling while test results didn't improve, so it was memorizing noise. The site uses that on purpose. The dashboard calls its forecast "Very High" confidence, and the note underneath shows these numbers.

## Data

Stock prices are three years of daily closes for AAPL, NVDA, TSLA, JPM and PTON, downloaded from Yahoo Finance with `yfinance`. If the download fails, the site falls back to ACME, a made-up stock with simulated prices.

For text I used [Twitter Financial News Sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment) (`zeroshot/twitter-financial-news-sentiment`, MIT license), 2,388 finance tweets from its validation split that people labeled bearish, bullish or neutral. FinBERT reads 300 of them to size the brand color palette, and because they have human labels, the site also checks how often FinBERT agrees. On my run it agreed [fill in]% of the time, against [fill in]% for always guessing the most common label.

The experiment collects its own data. Each visitor sees one randomly assigned version of the same chart (Honest, Investor Day or Earnings Miss) with the stock name hidden, and rates how likely they'd be to buy it. Answers are saved in SQLite, and a permutation test compares Investor Day with Honest. Results from my class: [fill in n, the difference and the p-value].

## Process

I chose the satirical direction over a more practical finance dashboard. The Spin Dashboard came first: one set of prices drawn four ways, each listing the tricks it used. The look borrows the ASCII imagery and file-tree menu from Porto Rocha's identity for Hiro, and the deep blue and stacked folders from Samaya's site. The fonts are the free Geist family.

The main technical problem was my laptop. PyTorch doesn't install on Intel Macs with recent Python, so I moved everything the website runs onto NumPy. The forecaster still trains in PyTorch in Colab, but its weights are saved as plain arrays and `ml/forecast.py` does the math. I rewrote FinBERT the same way in `ml/finbert.py`, which runs the model's 12 transformer layers in NumPy, and checked that its outputs match Hugging Face's version.

An earlier version also measured hedging in 10-K filings and planned a chart "lie detector" trained on Misviz, a dataset of misleading charts. I cut both to keep the focus on design and finance, and Misviz needed approval from its authors that wouldn't arrive before the deadline.

## Limits

The experiment is small, and most participants are classmates who know the site is a joke, so they're probably more skeptical than a real investor would be. FinBERT was trained on news sentences, and tweets are shorter and messier. The forecaster is a demo and shouldn't be used to trade.

## Project layout

- `start.py` sets everything up and runs the site
- `app.py` has the Flask routes, and `ml/` holds the data and model code
- `ml/spin.py` builds the four chart moods, and `ml/experiment.py` stores and analyzes the experiment
- `templates/` and `static/` are the HTML, CSS and JavaScript
- `scripts/` downloads prices, trains the forecaster and builds the palette
- `notebooks/train_forecaster.ipynb` trains the forecaster in Colab
