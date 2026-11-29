# Material Weakness

*A design language with known deficiencies.*

Material Weakness is a satirical design system for finance. It looks like the brand guidelines site a fintech company would publish, except every guideline is about making financial numbers look better than they are. Under the jokes, the site runs on real stock prices and two models: FinBERT from Hugging Face, and a small forecaster trained in PyTorch.

It's a Flask app, built as the final project for Python: Data Science.

## Running it

```bash
python3 start.py
```

That one command installs what's missing and downloads the data and models. Then it builds the color palette and opens the site at http://127.0.0.1:5050. The first run takes a few minutes because FinBERT is about 440 MB. After that it starts in a few seconds. Press Ctrl+C to stop it.

## The idea

I started out looking at finance datasets for something practical, like a trading dashboard or an SEC filings reader. The direction that stuck was a joke about design culture instead. Finance apps and dashboards make a lot of small choices that change how numbers feel. Start the y-axis just under the low point and a 2% bump looks like a rocket launch. A fake design system felt like the right way to point at those choices, since design systems are where companies write their rules down.

The satire only works if the data is honest, so every page ends with a "What actually happened" note that shows the plain numbers behind whatever the page just spun.

## The model: FinBERT

[FinBERT](https://huggingface.co/ProsusAI/finbert) (`ProsusAI/finbert`) is a BERT model that Prosus AI fine-tuned on financial news, so it labels text as positive, negative or neutral in a finance sense. "Shares fell 5%" reads as negative to it, and so does "cuts guidance", which a general sentiment model can miss.

FinBERT does most of the work on the site. It sizes the color palette and scores sentences on the Voice & Tone page. On the Neobank page it decides whether the fake app throws confetti, and on the Spin Dashboard a typed headline lets it pick the chart's mood.

## The data

The main dataset is [Twitter Financial News Sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment) (`zeroshot/twitter-financial-news-sentiment`, MIT license). It's a set of finance tweets and headlines that people labeled bearish, bullish or neutral. I use its validation split, 2,388 tweets.

Because the tweets come with human labels, the Foundations page can check FinBERT against them. It scores 300 tweets, sizes each color by how many tweets landed in that mood, and reports how often FinBERT agreed with the people who labeled them. On my run that was [fill in from the Foundations page]%, against [fill in]% for always guessing the most common label. The Neobank page also has a button that pulls a random real tweet from the dataset.

The charts use three years of daily stock prices for AAPL, NVDA, TSLA, JPM and PTON, downloaded from Yahoo Finance with the `yfinance` package. If that download fails, the site falls back to ACME, a made-up stock with simulated prices.

## The forecaster

The Spin Dashboard draws an "AI outlook" line, and that comes from a small network I built in PyTorch the same way we did in class. It takes the last 10 daily returns and predicts the next one, through layers of 64 and 32 neurons with ReLU in between and MSE loss. The data is split by time, first 80% for training and last 20% for testing, so the model never sees the future.

It doesn't beat guessing, and that's the honest result. I trained it in Google Colab on three years of real prices for AAPL, NVDA, TSLA, JPM and PTON. On the test period it got the next day's direction right 49.9% of the time, slightly worse than the 51.0% you'd get by always guessing "up." Its test MSE was 0.879, against 0.766 for just predicting the average return. The training loss kept falling while the test numbers didn't improve, so the model was memorizing noise in the training years rather than learning a pattern. That's normal for daily stock moves, and the site leans into it. The dashboard labels the forecast "Very High" confidence while the footnote shows these numbers.

## How it got built

The first version had a plain docs-site look. The second borrowed from two places I like. One was Porto Rocha's identity for Hiro, which has typed ASCII imagery, a mono wordmark and a file-tree menu. The other was Samaya's site, for the deep blue and the pastel folders that stack as you scroll. The fonts are Geist, Geist Mono and Geist Pixel, all free and included in the repo.

The biggest technical problem showed up when I ran it on my own laptop. PyTorch has no versions for Intel Macs on recent Python, so nothing would install. Instead of changing computers, I moved everything the website runs onto NumPy. The forecaster is still trained in PyTorch, but its weights are saved as plain arrays and the site does the math itself in `ml/forecast.py`. FinBERT got the same treatment in `ml/finbert.py`, which reads the model file directly and runs all 12 transformer layers with NumPy. I checked it against Hugging Face's own version and the outputs match. The upside is that the site now runs on any computer with Python.

After that, I cut the setup down to one command. `start.py` checks what's missing, gets it, and skips anything already done.

## Pages

| Page | What it does | Data | Model |
| --- | --- | --- | --- |
| Foundations | Brand colors sized by the mood of real tweets | Twitter Financial News Sentiment | FinBERT |
| Voice & Tone | Scores how vague and corporate a sentence sounds | Text you type | FinBERT plus word lists |
| Spin Dashboard | One stock shown four ways, from honest to Investor Day | Daily stock prices | PyTorch forecaster, FinBERT |
| Neobank Mode | A parody fintech app reacts to a headline | Your text or a random tweet | FinBERT |
| Terminal vs. App | Everything at once vs. one flattering number | Daily stock prices | PyTorch forecaster |

## Limits

FinBERT was trained on news sentences, and tweets are shorter and messier, so it gets some of them wrong. The forecaster is a demo, not a trading tool. PyTorch won't install on my laptop, so I trained it in Google Colab with `notebooks/train_forecaster.ipynb` and copied the saved weights into `models/`.

## Project layout

- `start.py` sets everything up and runs the site
- `app.py` has the Flask routes, and `ml/` holds the data and model code
- `templates/` and `static/` are the HTML, CSS and JavaScript
- `scripts/` downloads prices, trains the forecaster and builds the palette
- `notebooks/train_forecaster.ipynb` walks through training step by step
