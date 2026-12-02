# Assistance and ownership record

| Stage | Contribution and evidence | Attribution |
|---|---|---|
| Project definition | Supplied question, scope, source links, model families, experiment families, metrics, time and hardware constraints | Student's brief |
| Data audit | Queried archive metadata, inspected both downloads, checked hashes and recorded licence, shapes and units | AI-assisted |
| Protocol | Selected GT3 drifting session by file size, axial target, blocked split and gap, three nested permutations, finite search grids and 1,000-cell cap | AI suggestions implemented for this run |
| Implementation | All new source, tests, configuration, dependency files, documentation and plot code in this project | AI-generated |
| Experiment | Ran validation baseline, then the fixed model/population/PCA grid on CPU. All metrics and plots derive from the downloaded biological data | AI-executed |
| Verification | Six tests passed including the actual recording. Recomputed all five test metrics from all 55 condition predictions with an alternative complex-phase error calculation. Maximum difference below 2 × 10⁻¹⁴. Second end-to-end CPU run returned identical predictions | AI-executed |
| Student's independently chosen implementation and design decisions | Pending student entries | Open |
| Student's independent reproduction and oral defence | Pending student run and answers | Open |

Neuromatch supplies the educational decoding setup, tuning-curve interpretation and averaged teaching file. Stringer and colleagues generated the recordings and established the original scientific results. This project reuses that biological material. Its extensions relative to the linked lesson are the controlled trial-level, axially encoded ridge/network comparison, population and PCA sweeps, and held-out temporal block. These are project-specific comparisons. The project makes no claim that these methods are new to neuroscience. [Teaching source](https://compneuro.neuromatch.io/tutorials/W1D5_DeepLearning/student/W1D5_Tutorial1.html) · [Study](https://doi.org/10.1016/j.cell.2021.03.042) · [Dataset](https://doi.org/10.25378/janelia.8279387.v3) · [Authors' code](https://github.com/MouseLand/stringer-et-al-2019)

### Student entries

The student reported verifying the dataset documentation against the original research and Neuromatch, and supplied the three-experiment scope and the tutorial population caps. Codex added the 360° task, antipodal bin split, shared period-aware model code, tests, results report and figures. Codex executed both tutorial runs, checked all held-out scores and ran the expanded nine-test suite. Independent student reproduction and understanding checks remain open. [Tutorial experiment record](neuromatch.md)

Append entries after doing the work. Include date, question, your decision and rationale, exact command or calculation, output path, discrepancy from the reference, and what you can explain unaided. Record help used. Preserve the original results and put independent runs in a separate folder.
