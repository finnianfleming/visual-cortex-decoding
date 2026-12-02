# Decoding the 360 Neuromatch stimulus-angle bins

**Finding.** At 1,000 sampled cells, ridge decoded held-out rotations to 3.90° mean absolute circular error. The small ReLU network scored 7.11°. Increasing ridge's population to 5,000 cells reduced its error to 2.14°. Each score describes interpolation among previously normalised, averaged responses in the teaching archive. [Data audit](../data/README.md) · [Neuromatch tutorial](https://compneuro.neuromatch.io/tutorials/W1D5_DeepLearning/student/W1D5_Tutorial1.html)

### Design and verification

The checksum-verified matrix has 360 rows and 23,589 columns. One row gives one-degree bin means across presentations. We decoded the supplied label from 0° through 359° with a 360° period. This choice retains the distinction between opposite rotations without assuming the file identifies a particular direction of motion. For a label θ in radians, fit (cos θ, sin θ) and recover the rotation with atan2. A prediction of 200° for 20° has absolute error 180° on this task and 0° on the GT3 axial task.

We chose the split before model fitting. Treat each pair of antipodal angles as a group. Within each successive ten-degree sector of the first half-circle, randomly assign six pairs to training, two to validation and two to test (seed 2201). This yields 216/72/72 bins distributed around the circle. An unseen bin can have nearby training angles, so the task estimates interpolation. The training circular mean vector cancels by design and the baseline uses its defined fallback of 0°. Every test pair also spans 180°, so any constant achieves exactly 90° MAE.

Nested random neuron subsets used seeds 17, 29 and 43. At a given size each decoder saw the same cells and bins. Scaling and PCA used training rows. Within each cell subset, validation MAE selected ridge alpha from 1, 100 and 1,000 and the 32-unit network checkpoint from epochs 5, 10, 20 and 40. PCA used the same 1,000 inputs as plain ridge, with dimensions selected by validation for the headline comparison. The largest allowed centred rank is 215. The full configuration is recorded with the outputs. [Configuration](../configs/neuromatch.json) · [Validation scores](../results/neuromatch/validation.csv)

### Held-out results

The ± values are sample SD over the three neuron subsets. Each model uses the same 72 test bins, with equal weight per bin. Median, RMSE and within-tolerance fractions are averaged over per-subset scores.

| Decoder at 1,000 cells | MAE ± SD | Median error | RMSE | Within 5° | Within 15° |
|---|---:|---:|---:|---:|---:|
| Constant (no cells) | 90.00° | 90.00° | 104.37° | 4.2% | 9.7% |
| Ridge | 3.90° ± 0.29° | 3.19° | 4.85° | 69.9% | 99.5% |
| PCA + ridge | 4.09° ± 0.33° | 3.37° | 5.14° | 65.7% | 99.5% |
| ReLU network | 7.11° ± 0.82° | 6.14° | 8.89° | 44.0% | 91.7% |

At 1,000 cells all three network fits selected the last evaluated epoch. All three plain ridge fits selected the largest penalty. A broader search would be a new experiment. The results establish which prespecified training procedures worked better on these bins. They leave open whether a different network or training budget could close the gap.

| Cells | Ridge MAE ± SD (°) | Network MAE ± SD (°) |
|---:|---:|---:|
| 10 | 59.00 ± 9.24 | 57.62 ± 7.46 |
| 50 | 16.77 ± 2.67 | 16.64 ± 1.60 |
| 100 | 11.05 ± 1.64 | 11.94 ± 1.67 |
| 250 | 6.84 ± 0.92 | 7.33 ± 0.95 |
| 500 | 4.38 ± 0.50 | 6.92 ± 0.82 |
| 1,000 | 3.90 ± 0.29 | 7.11 ± 0.82 |
| 2,500 | 2.56 ± 0.31 | — |
| 5,000 | 2.14 ± 0.24 | — |

The drop from 2,500 to 5,000 cells was 0.42°. Gains diminished across the upper end of this sweep, with further improvement still visible at the limit tested. The network sweep ended at 1,000 cells by design. [Population curve](../results/neuromatch/figures/population.png)

| Retained PCs | Cumulative training variance | PCA + ridge test MAE ± SD |
|---:|---:|---:|
| 2 | 17.9% | 87.61° ± 3.54° |
| 5 | 32.1% | 20.56° ± 3.32° |
| 10 | 47.7% | 4.73° ± 0.57° |
| 20 | 60.1% | 4.14° ± 0.15° |
| 50 | 74.5% | 3.99° ± 0.32° |
| 100 | 87.6% | 4.08° ± 0.35° |

The first two PCs captured almost one fifth of response variance and produced near-baseline decoding. Ten PCs carried substantially more recoverable rotation information. Moving from 50 to 100 PCs increased variance retained while mean test MAE increased slightly. Validation chose 50, 100 and 100 PCs across the three subsets. All PC scores still depend on measuring the sampled 1,000 cells. [Dimension curve](../results/neuromatch/figures/dimensions.png) · [Variance curve](../results/neuromatch/figures/variance.png)

### What follows from these measurements

The educational archive has already averaged away within-bin variability and applied normalisation across stimuli. Training-only transformations in this project preserve the original preprocessing dependency. The source gives no trial counts for weighting the bins or estimating single-trial precision. One split and three cell subsets support a descriptive comparison. They give no animal-level uncertainty or causal evidence about how V1 reads out orientation. Between the GT3 and tutorial runs, recording, endpoint, angular period, split and observation count all change. Attributing a difference in MAE to averaging alone would require applying both pipelines to the same underlying trials.

Two CPU runs produced identical predictions for all 61 evaluated conditions. An independent calculation using the phase of exp(i(θ̂−θ)) reproduced all five saved metrics with maximum absolute discrepancy below 3 × 10⁻¹⁴. [Results and predictions](../results/neuromatch/) · [Eight figures in PNG and PDF](../results/neuromatch/figures/)

**Ownership exercise.** Using only the saved predictions and observed labels, recompute the 1,000-cell ridge MAE for seed 17. Then explain (1) why an antipodal pair makes the constant baseline exact, (2) why 72 held-out bins cannot demonstrate accuracy on 72 new trials, and (3) how you would isolate the effect of averaging using a single recording.
