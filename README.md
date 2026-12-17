# What happens when radiation flips bits in a neural network?

Final mini project for ENGR-E399/599 (Microelectronics Radiation Effects and Reliability) at Indiana University.
By Logan Shaffer and Rice Genyk.

## The short version

Radiation can flip a stored bit from 0 to 1 (or 1 to 0). That's called a single event upset, or SEU. We wanted to see what that does to a neural network, since its weights just sit in memory the whole time it runs.

So we trained a small network to read handwritten digits (the MNIST dataset), flipped bits in its weights on purpose, and watched what happened to its accuracy. Then we tried two ways to protect the weights.

## What we found

- The network starts at **97.44%** accuracy.
- Almost all the damage comes from **one bit**: bit 30, the top exponent bit. One flip there drops accuracy to 56.6% on average, and as low as 8.9%. Flips in the other 31 bits barely do anything.
- The damage is almost always **silent**. Only 0.5% of exponent flips caused an error you could actually catch (a NaN or Inf).
- About **300 random flips** is enough to push the network down to random guessing (around 11%).
- **SEC-DED Hamming code** (21.9% extra memory) fixed every single-bit flip, even with 1,000 of them.
- **Selective TMR** (56.3% extra memory, protecting just the sign and exponent bits) did better when two neighboring bits flipped at once: 96.1% vs. 92.3% accuracy after 1,000 hits.

## What's in here

| File | What it is |
|---|---|
| `seu_nn.ipynb` | All the code. Trains the network, runs the three experiments, and makes the graphs. |
| `src/` | Our results: 4 graphs, 3 CSV files of raw data, and `summary.txt` |
| `slides/SEU_NN_Weights_Slides.pdf` | Our final slides |
| `lab_notebook.pdf` | Our dated lab notebook |
| `make_slide_figures.py` | Redraws the graphs for the slides from the CSVs |
| `slide_figures/` | The graphs we used in the slides |

## How to run it

1. Open the notebook in Google Colab: https://colab.research.google.com/drive/1t6H3iG-VHfT77wVvUQkuLNVtdsb5lZTj
2. Click **Runtime → Run all**. No GPU needed. MNIST downloads by itself.
3. Give it a few minutes. When it's done, the graphs and data show up in a `results/` folder (Files on the left side of Colab).

We used a fixed random seed (0), so you should get the same numbers we did.

To redraw the slide graphs from our saved data: `python make_slide_figures.py src slide_figures`

## The three experiments

1. **Which bit matters?** We flipped each of the 32 bits in 100 random weights, one at a time (3,200 runs).
2. **How many flips does it take?** We threw 1 to 1,000 random bit flips at the weights, 30 runs each.
3. **Do the fixes work?** We compared no protection, SEC-DED and selective TMR against 10 to 1,000 single-bit and two-bit hits, 20 runs each.

## A few terms

- **Sign / exponent / mantissa:** the three parts of a 32-bit float. Bit 31 is the sign, bits 30–23 are the exponent (the scale), and bits 22–0 are the mantissa (the precise digits).
- **Masked:** the flip didn't change any of the network's answers.
- **Silent data corruption (SDC):** some answers changed, and nothing warned us.
- **Detected:** the network spat out NaN or Inf, which a simple check would catch.
- **SEC-DED Hamming (39,32):** adds 7 check bits to each 32-bit weight. Fixes any 1-bit error and catches any 2-bit error. If it catches a 2-bit error, we set that weight to 0.
- **Selective TMR:** keeps 3 copies of the sign and exponent bits and takes a majority vote when reading them.

## Limits

This is a software simulation. It doesn't model the actual physics of a particle hitting a chip, and we only flipped bits in the weights (not in the logic or anywhere else). It's also one small network, so bigger ones could behave differently.

## Who did what

- **Logan Shaffer:** code, experiments, slides
- **Rice Genyk:** research, background, slides

Built with Python, PyTorch, NumPy, Matplotlib and Google Colab.
