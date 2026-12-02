# What a single V1 recording supports

**Experiment.** We decoded the relative orientation of a drifting grating from trial-level responses of mouse GT3. Of 4,442 presentations, the earliest 3,109 trained the decoders, 661 selected settings and the final 662 measured performance. Five trials were omitted at each transition. The final block contained 41–74 examples per 15° orientation band. All comparisons used these same trials. [Recording and citations](../data/README.md) · [Protocol](protocol.md)

### Held-out performance

Each learned model used the same three 1,000-cell subsets. The table gives the mean of the three per-subset metrics. SD is the sample SD of MAE over these subsets. The constant uses only training labels, so it has one result. Median is the mean of the per-subset medians.

| Decoder | MAE ± SD (°) | Median (°) | RMSE (°) | Within 5° | Within 15° |
|---|---:|---:|---:|---:|---:|
| Training circular mean | 44.95 | 46.94 | 51.69 | 6.2% | 16.8% |
| Ridge | 4.35 ± 0.07 | 3.45 | 5.97 | 67.0% | 98.8% |
| PCA + ridge | 4.20 ± 0.32 | 3.27 | 5.55 | 68.1% | 98.5% |
| 32-unit ReLU network | 4.33 ± 0.13 | 3.54 | 5.70 | 66.6% | 98.6% |

The network beat ridge in two of three 1,000-cell subsets. Its mean paired MAE advantage was 0.011°. This recording offers little basis for choosing between them at that size. For the three subsets in seed order, validation chose 100, 10 and 5 PCs. Their mean test score describes the **selection procedure**. Reporting the lowest point on the test curve would answer a different question. All three plain ridge fits selected the largest alpha and all three networks selected the earliest evaluated epoch. The comparison is conditional on those finite searches.

On this CPU run, the mean 1,000-cell ridge and network fit/search times were 0.154 s and 0.943 s. Mean prediction times for the 662-row block were 1.07 ms and 0.70 ms. These are single wall-clock measurements per subset with precomputed features. PCA decomposition, scaling, disk I/O and projection are excluded, so the PCA fit-time column cannot establish an end-to-end speed advantage. [Metrics](../results/metrics.csv) · [Validation record](../results/validation.csv)

### Population size

| Cells | Ridge MAE ± SD (°) | Network MAE ± SD (°) |
|---:|---:|---:|
| 10 | 28.88 ± 6.35 | 27.62 ± 6.89 |
| 50 | 12.84 ± 0.46 | 11.07 ± 1.04 |
| 100 | 8.70 ± 0.32 | 7.66 ± 0.12 |
| 250 | 6.36 ± 0.56 | 5.82 ± 0.53 |
| 500 | 5.26 ± 0.18 | 4.83 ± 0.29 |
| 1,000 | 4.35 ± 0.07 | 4.33 ± 0.13 |

Ten-cell subsets already outperformed the mean-label predictor on average, with appreciable sensitivity to which cells were sampled. At 50 cells the network's mean advantage was 1.77°. Increasing the sample from 500 to 1,000 cells still reduced ridge MAE by 0.91°. The smaller marginal gain is evidence for diminishing returns over the tested range. The curve does not locate a biological saturation point. [Population figure](../results/figures/population.png)

### PCA dimensionality at 1,000 cells

| Retained PCs | Training variance, mean | Test MAE ± SD (°) |
|---:|---:|---:|
| 2 | 9.3% | 22.21 ± 0.46 |
| 5 | 15.3% | 4.44 ± 0.50 |
| 10 | 20.7% | 4.27 ± 0.36 |
| 20 | 26.4% | 4.68 ± 0.07 |
| 50 | 35.5% | 4.37 ± 0.15 |
| 100 | 45.4% | 4.26 ± 0.21 |

Moving from two to five components substantially improved angular prediction. Later components always increased captured variance, while prediction error sometimes increased. Five PCs are combinations of all 1,000 measured cells. A decoder with five input scores still needs those cells to construct them. [Dimensionality figure](../results/figures/dimensions.png) · [Variance figure](../results/figures/variance.png)

### Reading the evidence

The [training tuning curves](../results/figures/tuning.png) show three cells selected by random index before evaluating their tuning. The [heatmap](../results/figures/activity.png) shows how their neighbours in the random subset collectively cover different angles. Display bins average trials for legibility. The decoders receive individual responses. In the [scatter plots](../results/figures/predictions.png), points near opposite corners can be close on the orientation circle. The [error distribution](../results/figures/errors.png) accounts for that boundary. [Four-model comparison](../results/figures/comparison.png)

This is an exploratory within-session result for one moving stimulus family. Physiology, motion, spontaneous state and measurement noise can all affect the recorded response. Time blocking tests transfer to one later interval, and imposes a particular state distribution. Three overlapping subsets and a fixed network seed cannot quantify uncertainty across animals, sessions or network initialisations. The experiment measures recoverable orientation under specific decoders, without estimating mutual information, causal necessity, behaviour, or exact spike timing. Its angular MAE and the original paper's discrimination thresholds have different definitions. The study also cannot determine the biological population's intrinsic dimensionality. [Original study](https://doi.org/10.1016/j.cell.2021.03.042)
