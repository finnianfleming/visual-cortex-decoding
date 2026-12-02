# Learning notebook on paper

Use a blank file for your own implementations. Preserve the reference run while working through the exercises. Record which attempts, explanations and results you produced yourself.

### 1 · From stimulus to population response

Primary visual cortex (V1) receives visual input through the thalamus. A bar's orientation is its axis. A drifting bar also has a direction of motion. If a cell's expected response depends on the axis, it is orientation selective. Its tuning curve is the conditional mean response f(θ) = E[r | θ]. A single trial samples around that curve. A response can arise at several orientations, especially when tuning is broad. Joint activity can resolve ambiguities. For example, an illustrative pair of cells with means (8, 2) at 0° and (2, 8) at 90° gives the decoder a relative pattern to use even when total activity is similar.

Encoding maps θ to expected responses. Decoding maps an observed population vector back to θ. Optical measurement, inference of activity and prediction each add assumptions. The biological pathway includes the stimulus, neuronal activity, calcium dynamics and measured fluorescence. Our decoder starts from a processed measurement near the end of that chain. Manipulating an input column in software only changes a prediction. Demonstrating causal necessity would require an intervention and a specified neural or behavioural outcome.

- [ ] Locate one cell and one presentation in the source matrix. Trace their indices after transposition.
- [ ] Using training rows only, reproduce one ten-degree tuning bin for cell 8466. What variation was lost by taking its mean?
- [ ] Explain how estimating a separate tuning curve on the test trials and feeding it to the model could reveal stimulus labels.

### 2 · Predict an angle

Let P = 180° and φ = 2πθ/P. Train on t = (cos φ, sin φ). For an output (u,v), recover θ̂ = P atan2(v,u)/(2π), wrapped into [0,P). Vector length can vary. A zero vector has undefined direction and the implementation assigns 0° by convention. For true 45°, t = (0,1). An output (0,0.4) still decodes to 45°. Vector MSE therefore penalises some errors in magnitude even when orientation is exact. For unit vectors, squared distance is 2 − 2 cos(φ̂ − φ). Direct scalar MSE would count the 179° to 1° example as 31,684 square degrees.

For observation i, signed error eᵢ = ((θ̂ᵢ − θᵢ + P/2) mod P) − P/2, in [−90°,90°). The exact half-period tie is assigned −90°. Define MAE = Σ|eᵢ|/n, median absolute error = median(|eᵢ|), and RMSE = √(Σeᵢ²/n). RMSE emphasises occasional large misses. For τ = 5° and 15°, the tolerance score is the fraction Σ1{|eᵢ| ≤ τ}/n. These are descriptive tight and broader tolerances on a 180° axis. Uniform random guessing gives expected fractions 2τ/P, respectively 5.6% and 16.7%. The constant uses the direction of the mean training target, which minimises mean squared chord distance. A circular median would target absolute angular loss directly.

- [ ] Implement signed error from memory. Hand-check (prediction, truth) pairs (1,179), (179,1), (200,20) and (90,0).
- [ ] Use just the test angles and saved predictions to reproduce the MAE for ridge, seed 17. Compare your result to the metrics table.
- [ ] Explain why a small output-vector norm might indicate ambiguity, and why its value is not a calibrated uncertainty.

### 3 · Separate fitting, selection and evaluation

Training estimates parameters. Validation chooses a penalty, epoch or PC count. The test block measures performance once those choices are fixed. A test response is transformed with training means and standard deviations. If training values are 0 and 2, their mean and population SD are 1 and 1. A later value of 10 transforms to 9. Including that later value when fitting the scale would let the future distribution affect training.

- [ ] Write a split function. Demonstrate that the three index sets are disjoint, chronological and separated by five trials. Check orientation coverage in each.
- [ ] Compute the constant prediction from training labels by hand in NumPy. Explain what happens if the training resultant is nearly zero.
- [ ] Give an example of session drift that a gap cannot remove. How would your split change if the research question concerned novel animals?

### 4 · Fit competing decoders

With standardised X (n × p) and unit targets T (n × 2), ridge minimises ||T − XW − b||²_F + α||W||²_F. W has shape p × 2. Shrinking weights stabilises fits when inputs are correlated. In centred coordinates its solution is (XᵀX + αI)⁻¹XᵀT. Numerical solvers solve a linear system. The two outputs form an affine readout, followed by the same nonlinear atan2 conversion used for the MLP.

The MLP computes W₂ ReLU(W₁x + b₁) + b₂. ReLU clips negative preactivations to zero. Different cells can therefore influence the readout differently in different activity ranges. An artificial hidden unit is a fitted mathematical feature. A neuron's measured activity is one input feature. Additional model flexibility can capture interactions or fit noise. Deciding between them requires held-out comparisons. Training cost is wall-clock time for model fitting and validation candidates. Inference cost is elapsed time for the whole prepared test matrix including angular conversion.

- [ ] Refit ridge for one alpha and compare its validation error to the log. Predict what extreme regularisation does to the output vectors.
- [ ] Write one PyTorch minibatch update yourself. Explain why taking atan2 during training is unnecessary here.
- [ ] Calculate the number of learned parameters in each model at 1,000 cells. Why could a short epoch budget change their comparison?

### 5 · Vary the number of neurons and PCs

A random permutation produces nested subsets without replacement. The first 10 cells also appear among the first 50 in that seed. The resulting paired difference uses the same trials and avoids confounding a change of model with a change of cells. Sample SD is √[Σ(mᵣ − m̄)²/(R−1)] for R = 3 subset MAEs. Each repetition comes from the same recording.

For centred training activity X = UΣVᵀ, the first k columns of V give orthogonal directions of maximum sample variance. The scores for a new response x are (x − μ)Vₖ, using the training coordinate system. Training variance retained is Σⱼ≤ₖ σⱼ² / Σⱼ σⱼ². Rank cannot exceed min(n_train−1,p). Imagine two independent activity axes with variances 100 and 1. If only the second changes with orientation, the first PC captures about 99% of variance and can still be useless for decoding. A supervised projection is an alternative that would itself need training and validation.

- [ ] Rebuild the first two subsets for seed 17. Check nesting and identical columns across model families.
- [ ] Use the saved validation table to recover the three selected dimensions. Explain why optimising explained variance alone would give a different rule.
- [ ] Pick one neighbouring pair of population sizes. Compute the paired change by seed before averaging. Explain why treating those three values as independent mice would invalidate an uncertainty claim.

### Oral defence and ownership

Close the notes. Use one actual result in every answer where appropriate.

1. What did the microscope measure, how did it become one input row, and what is the unit of generalisation?
2. Why double the rotation angle after folding it, and what error should 1° versus 179° produce?
3. Which quantities are fitted on which partitions, including the choice of PCA dimension?
4. Are five PCs equivalent to recording five cells? How do the two experiments distinguish those claims?
5. Where did nonlinear decoding help in this run? Which numerical result would you use to argue against a universal advantage?
6. Design a follow-up that tests generalisation to another animal when cell identities differ.

For each answer mark **independent**, **needed notes**, or **unable yet**, and record the calculation or code you can reproduce. Independent ownership is pending until you give an explanation or a fresh implementation. A defensible answer identifies the data unit, justifies the mathematical choice, points to measured evidence and describes a specific limitation.
