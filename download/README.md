# Forgiving TFT in Noisy Prisoner's Dilemma

## Overview
This repository simulates repeated Prisoner's Dilemma games to test a hypothesis about robust strategies under action noise. It compares standard Tit-for-Tat (TFT) against a forgiving variant (ForgTFT) in self-play and tournament settings.

## Files
- `simulation.py`: The main Python script to run experiments. Uses NumPy and Pandas.
- `results.csv`: Raw average payoffs from 50 runs per matchup (self-play and tournament averages).
- `gaps.csv`: Computed performance gaps between ForgTFT and TFT.
- `paper.md`: A short paper explaining the methods, hypothesis, and results.

## Running the Experiments
1. Install dependencies: `pip install numpy pandas`
2. Run `python simulation.py` to regenerate results (uses seed 42 for reproducibility).

## Key Findings
- ForgTFT outperforms TFT in self-play under noise by 0.41–0.45 points.
- Tournament gap narrows but favors TFT slightly.

See `paper.md` for details.
