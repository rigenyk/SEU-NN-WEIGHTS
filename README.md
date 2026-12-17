# Single Event Upset Effects on Neural Network Weights in Memory

ENGR-E399/599 Microelectronics Radiation Effects and Reliability, Final Mini Project
Logan Shaffer, Rice Genyk

## What this project does

A small neural network (784 → 128 → 64 → 10) is trained to classify MNIST handwritten digits. Its 109,184 weights are stored as 32-bit IEEE-754 floats, and that block of weights is treated as the memory being hit by radiation. The notebook simulates single event upsets (SEUs) by flipping bits in those stored weights, measures the effect on classification accuracy, and tests two ways to protect the memory.

## Key results

- Baseline test accuracy: 97.44%
- One upset in exponent bit 30: mean accuracy 56.6% (worst run 8.9%); the other 31 bits leave mean accuracy unchanged
- Only 0.5% of exponent upsets produced a detectable NaN/Inf; almost all damage was silent
- SEC-DED (21.9% extra memory) and selective TMR (56.3%) both held 97.44% through 1,000 single-bit upsets; under 1,000 two-bit upsets, TMR kept 96.1% and SEC-DED 92.3%

## Files

| File | Contents |
|---|---|
| `seu_nn.ipynb` | The full simulation. Run top to bottom in Google Colab. |
| `results/fig1_accuracy_by_bit.png` | Mean accuracy after one SEU at each of the 32 bit positions |
| `results/fig2_outcomes_by_bit.png` | Share of masked / SDC / detected outcomes at each bit position |
| `results/fig3_accuracy_vs_upsets.png` | Accuracy as the number of random SEUs grows from 1 to 1,000 |
| `results/fig4_mitigation_comparison.png` | Unprotected vs. SEC-DED vs. selective TMR under single-bit and 2-bit upsets |
| `results/exp1_bit_position.csv` | Raw data for Experiment 1 (one row per injection) |
| `results/exp2_num_upsets.csv` | Raw data for Experiment 2 |
| `results/exp3_mitigation.csv` | Raw data for Experiment 3 |
| `results/summary.txt` | Baseline accuracy and per-bit summary |
| `make_slide_figures.py` | Redraws the four figures for the slides from the CSVs in `results/` |
| `slide_figures/` | The figures used in the slide deck |
| `slides/SEU_NN_Weights_Slides.pdf` | The final slide deck (PDF) |
| `lab_notebook.pdf` | Our dated lab notebook (proposal through final submission) |

## How to run

1. Open the notebook in Colab: https://colab.research.google.com/drive/1t6H3iG-VHfT77wVvUQkuLNVtdsb5lZTj (or go to https://colab.research.google.com and choose File → Upload notebook → `seu_nn.ipynb`).
2. Choose Runtime → Run all. No GPU is needed. MNIST downloads automatically.
3. The whole notebook runs in a few minutes. Figures and CSVs are written to the `results/` folder (left sidebar → Files).

All random choices use a fixed seed (`SEED = 0`), so rerunning gives the same results.

## Notebook cells

| Cell | What it does |
|---|---|
| 1 Setup | Imports, random seed, plot style |
| 2 Train | Loads MNIST, trains the network for 5 epochs with Adam, prints baseline accuracy |
| 3 Memory model | Flattens all weights into one float32 array; `flip_bits()` XORs chosen bits; `evaluate()` loads the memory back into the network, classifies all 10,000 test images, and labels the outcome |
| 4 Experiment 1 | Flips each bit position (0–31) in 100 random weights, one at a time |
| 5 Experiment 2 | Applies 1, 3, 10, 30, 100, 300 and 1,000 random upsets, 30 runs each |
| 6 Mitigations | SEC-DED Hamming (39,32) and selective TMR encode/decode, plus self-tests |
| 7 Experiment 3 | Compares the three schemes under single-bit upsets (SBU) and 2-bit adjacent upsets (MBU) |
| 8 Summary | Writes `results/summary.txt` |

## Definitions

- **Bit layout (IEEE-754 float32):** bit 31 = sign, bits 30–23 = exponent, bits 22–0 = mantissa.
- **Masked:** every prediction matches the fault-free run.
- **Silent data corruption (SDC):** at least one prediction changes and nothing flags it.
- **Detected failure:** the network outputs NaN or Inf.
- **SEC-DED Hamming (39,32):** 6 Hamming parity bits (positions 1, 2, 4, 8, 16, 32) plus 1 overall parity bit (position 0) per 32-bit weight. Corrects any single-bit error and detects any double-bit error. On a detected uncorrectable error, the weight is set to 0. Overhead 7/32 = 21.9%.
- **Selective TMR:** the sign bit and 8 exponent bits are stored three times and repaired by bitwise majority vote. Mantissa bits are unprotected. Overhead 18/32 = 56.3%.
- **Fault placement in Experiment 3:** upsets land uniformly across all physical bits, including check and copy bits, so a scheme that adds memory also adds target area.

## Assumptions and limits

- Faults are injected into weights only (not biases, activations or logic).
- Upsets are injected after training, into a static copy of the weights, as if the memory were hit while the device was in use.
- MBUs are modeled as two adjacent bits in the same stored word.
- This is a software simulation. It does not model charge collection, cross sections or real beam-test fluence.

To redraw the slide figures from the saved results: `python make_slide_figures.py results slide_figures`

## Tools

Python 3, PyTorch, NumPy, Matplotlib, Google Colab.

## Team contributions

- Logan Shaffer: code, experiments, slides
- Rice Genyk: research, background, slides
