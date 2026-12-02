# Material Weakness

*A design language with known deficiencies.*

Material Weakness is a satirical design system for finance. It looks like the brand guidelines site a fintech company would publish, except every rule is about making financial numbers look better than they are.

The project makes one claim: **the way a number is designed changes what people believe about it.** The site applies its design rules to real stock charts, then tests them on people with a small experiment.

It's a Flask app, built as the final project for Python: Data Science.

## Running it

```bash
python3 start.py
```

That one command installs what's missing and downloads the data and models. Then it builds the color palette and opens the site at http://127.0.0.1:5050. The first run takes a few minutes because FinBERT is about 440 MB. After that it starts in a few seconds. Press Ctrl+C to stop it.

## Using the site

The home page has a short "Start here" guide, and each page opens with a blue box explaining what to do there. The best order is to take the test first, before seeing how the charts are built, then try the Spin Dashboard. Every text box has example buttons, so you can try everything without typing. Nothing you type is saved, only your two answers on the test.

## The idea

Money has always been designed. Banks built marble lobbies so people would trust them with their savings. Annual reports open with calm photos and one big confident number. Trading terminals look dense on purpose, because looking complicated reads as expertise. Fintech apps went the other way, with soft colors, rounded cards, friendly copy and confetti when you buy a stock. Each style is a way of telling you how to feel about money before you've read a single number.

Today a lot of those decisions live in design systems. A design system is the site where a company documents its colors, type, components and tone of voice, so every screen looks and sounds the same. They read as neutral, practical documents. In finance, though, the same rules decide which time period a chart shows and how confident a forecast sounds.

Material Weakness is one of these sites, except it says the quiet part out loud. Its guidelines include rules like "Y-axes should start wherever the story starts" and "Red is reserved for competitors." Each page turns one rule into a working component built on real stock prices and real finance headlines. The experiment then checks whether those rules actually change what people would do with their money.

The satire only works if the data is honest, so every page ends with a "What actually happened" note that shows the plain numbers behind whatever the page just spun.

## Pages

| Page | What it does | Data | Model |
| --- | --- | --- | --- |
| Spin Dashboard | One stock drawn four ways, with the tricks listed | Daily stock prices | PyTorch forecaster |
| Would you buy it? | Each visitor rates one randomly chosen version, then sees everyone's answers | Visitor answers in SQLite | Permutation test |
| Terminal vs. App | Everything at once vs. one flattering number | Daily stock prices | PyTorch forecaster |
| Design rules | Colors, type, voice, and an app screen that changes with the news | Twitter Financial News Sentiment | FinBERT |

## Spin Dashboard

Pick a stock and a mood, and the same prices get drawn differently. Honest shows the full period with the axis from zero. Investor Day finds the best stretch of the past year, starts the y-axis just under its low, and adds an "AI outlook" line. Earnings Miss smooths the prices with a 30-day average and stretches the y-axis to more than double the peak, so drops look flat. Layoff Week hides the past and shows only the forecast. Each chart lists the tricks it used.

The prices are three years of daily closes for AAPL, NVDA, TSLA, JPM and PTON, downloaded from Yahoo Finance with `yfinance`. If that download fails, the site falls back to ACME, a made-up stock with simulated prices.

## Would you buy it?

Each visitor sees one chart of the same stock, with the name hidden as "This stock," in a randomly assigned version: Honest, Investor Day or Earnings Miss. They answer two questions on a 1 to 5 scale. How likely would you be to buy it, and how did it do over the time shown? Then the page reveals which version they saw and what really happened, and shows everyone's answers so far.

Answers go into a SQLite file (`data/experiment.db`) through Flask, and each browser only answers once. The results compare Investor Day with Honest using a permutation test: it shuffles who was in which group 10,000 times and counts how often a gap as big as the real one shows up by chance. To show the results without taking the test, open `/experiment?results=1`. You can also download every answer as a CSV.

Results from my class: [fill in n, the Investor Day vs. Honest difference, and the p-value].

## The forecaster

The "AI outlook" line comes from a small network I built in PyTorch the same way we did in class. It takes the last 10 daily returns and predicts the next one, through layers of 64 and 32 neurons with ReLU in between and MSE loss. The data is split by time, first 80% for training and last 20% for testing, so the model never sees the future.

It doesn't beat guessing, and that's the honest result. I trained it in Colab with `notebooks/train_forecaster.ipynb`. On the test period it got the next day's direction right 49.9% of the time, slightly worse than the 51.0% you'd get by always guessing "up." Its test MSE was 0.879, against 0.766 for just predicting the average return. The training loss kept falling while the test numbers didn't improve, so the model was memorizing noise rather than learning a pattern. That's normal for daily stock moves, and the site leans into it. The dashboard labels the forecast "Very High" confidence while the footnote shows these numbers.

## Design rules

This page is the design system itself. [FinBERT](https://huggingface.co/ProsusAI/finbert) (`ProsusAI/finbert`) is a BERT model fine-tuned on financial news, so it labels text as positive, negative or neutral in a finance sense. It does three jobs here.

The color palette is sized by FinBERT's read of 300 tweets from [Twitter Financial News Sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment) (`zeroshot/twitter-financial-news-sentiment`, MIT license), finance tweets that people labeled bearish, bullish or neutral. Because the tweets come with human labels, the page also checks FinBERT against them. On my run it agreed [fill in]% of the time, against [fill in]% for always guessing the most common label.

The voice checker scores how on brand a sentence is. Hedge words like "may" and "anticipate" add points, buzzwords like "synergy" add more, and plain facts lose them. The mood-based app screen reacts to a headline with confetti or a pep talk, depending on FinBERT's label.

## How it got built

The look borrows from two places I like. One was Porto Rocha's identity for Hiro, which has typed ASCII imagery, a mono wordmark and a file-tree menu. The other was Samaya's site, for the deep blue and the pastel folders that stack as you scroll. The fonts are Geist, Geist Mono and Geist Pixel, all free and included in the repo.

The biggest technical problem showed up when I ran it on my own laptop. PyTorch has no versions for Intel Macs on recent Python, so nothing would install. Instead of changing computers, I moved everything the website runs onto NumPy. The forecaster is still trained in PyTorch, but its weights are saved as plain arrays and the site does the math itself in `ml/forecast.py`. FinBERT got the same treatment in `ml/finbert.py`, which reads the model file directly and runs all 12 transformer layers with NumPy. I checked it against Hugging Face's own version and the outputs match.

An earlier version also measured hedging in 10-K filings and trained a "lie detector" on Misviz, a dataset of real misleading charts. I cut both to keep the project about design and finance. Misviz also needs approval from its authors to download, which didn't fit the deadline.

## Limits

The experiment is small, and the visitors are mostly classmates who know the site is a joke, which probably makes them more skeptical than a real investor. FinBERT was trained on news sentences, and tweets are shorter and messier. The forecaster is a demo, not a trading tool.

## Project layout

- `start.py` sets everything up and runs the site
- `app.py` has the Flask routes, and `ml/` holds the data and model code
- `ml/spin.py` builds the four chart moods, and `ml/experiment.py` stores and analyzes the experiment
- `templates/` and `static/` are the HTML, CSS and JavaScript
- `scripts/` downloads prices, trains the forecaster and builds the palette
- `notebooks/train_forecaster.ipynb` trains the forecaster in Colab
