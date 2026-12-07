# Language detection with character n-grams

How much can four characters tell you about a language? This [Python notebook](LID.ipynb) learns a frequency table for each language in WiLI-2018. Given a passage, it slides a four-character window across the text and returns the three languages that best explain those fragments.

![An animated four-character window slides across “Heute scheint die Sonne” while the three highest-scoring languages update after each fragment.](docs/german-windows.gif)

**Follow one sentence.** The first window reads `heut`, the next reads `eute`, and the third reads `ute·` (the dot marks a space). At each step the classifier adds that fragment’s log score to every language’s running total. Common fragments can fit several languages. Watch how the ranking changes as the sentence supplies more evidence.

[See the final frame without animation](docs/german-result.png) · [Inspect all 20 ranking steps](docs/example.json)

These are scores computed from the WiLI-2018 training split. Higher values rank first, even when every score is negative. The values are scaled log-likelihoods, not confidence percentages.

## What the experiment found

The recorded evaluation placed the correct language in the **top three for 96.9%** of 117,500 test passages across 235 languages. Each language contributed 500 passages. The chart shows how much that result varied by language.

![Distribution of per-language top-three accuracy calculated from the recorded results](docs/evaluation.svg)

## How it works

1. Clean the training text, group it by language and count overlapping character 4-grams.
2. Estimate each fragment’s likelihood with add-one smoothing. Unseen fragments still receive a finite score.
3. Sum the log scores for a new passage under each language model and keep the three highest.

A cleaned input shorter than four characters produces no windows. All languages then tie, so the resulting order is uninformative.

## Run the notebook

Install the notebook dependencies with `python -m pip install jupyter pandas numpy matplotlib`. Download and extract [WiLI-2018 from Zenodo](https://zenodo.org/records/841984). In [LID.ipynb](LID.ipynb), replace the original absolute paths for `labels.csv` and the four train/test text and label files. Launch `jupyter notebook LID.ipynb` and execute the cells in order. Once the frequency tables are built, try a passage before running the full evaluation:

```python
schaetze(text_vorverarbeiten("Heute scheint die Sonne"), True)
```
