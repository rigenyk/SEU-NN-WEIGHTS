# SEU Fault Injection in Neural Network Weights

Final mini project for ENGR-E399/599 (Microelectronics Radiation Effects and Reliability), Indiana University.  
Logan Shaffer, Rice Genyk

Software fault-injection simulation testing how single event upsets (SEUs) in FP32 weights affect an MNIST classifier, and comparing SEC-DED Hamming (39,32) and selective TMR (sign + exponent bits) as mitigations.

## Files
- `seu_nn.ipynb` - Main notebook: trains the MNIST model, runs all three fault-injection experiments, and outputs plots/CSVs.
- `make_slide_figures.py` - Regenerates the presentation figures from the saved CSV data.
- `src/` - Raw experiment CSVs, generated plots, and `summary.txt`.
- `slide_figures/` - Figures used in the presentation deck.
- `slides/SEU_NN_Weights_Slides.pdf` - Final presentation slides.
- `lab_notebook.pdf` - Project lab notebook.

## Running the Code
Open `seu_nn.ipynb` in Google Colab: https://colab.research.google.com/drive/1ZrkKUCJAR89f8gsnILLBegf1I8qT3ABu?usp=sharing

Select **Runtime > Run all** (CPU is fine, MNIST downloads automatically). Results save to `results/`. Random seed is fixed to `0`. A rerun on different Colab hardware can differ slightly from our saved results in `src/` (e.g. baseline 97.35% vs. 97.44%).

To regenerate the slide figures locally from the saved data:
```bash
python make_slide_figures.py src slide_figures
```

## Summary of Results
- Baseline accuracy: 97.44%
- Single-bit sensitivity (3,200 runs): Bit 30 (MSB of exponent) accounts for almost all accuracy loss (56.6% mean, 8.9% worst case). Only 0.5% of exponent flips produced detectable NaN/Inf outputs; the rest caused silent data corruption.
- Multi-bit upsets: ~300 random flips degrade the network to random guessing (~11%).
- Mitigations: SEC-DED (21.9% memory overhead) corrected 100% of single-bit flips up to 1,000 hits. Under 2-bit adjacent upsets, selective TMR (56.3% overhead) retained 96.1% accuracy vs. 92.3% for SEC-DED at 1,000 hits.

## Contributions
- Logan Shaffer: simulation code, experiments, slides
- Rice Genyk: background research, slides
