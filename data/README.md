# Recording

Run `python -m src.data download` from the project root. The selected recording is `gratings_drifting_GT3_2019_04_05_1.npy`, file ID 15479240, 489,232,812 bytes. We selected the smallest standard drifting-grating recording before inspecting performance. The deposit names Marius Pachitariu, Michalis Michaelos and Carsen Stringer, and requests citation of both the dataset and paper. Credit both, identify transformations and link the noncommercial attribution licence. [Dataset v3](https://doi.org/10.25378/janelia.8279387.v3) · [Licence](https://creativecommons.org/licenses/by-nc/4.0/) · [Stringer et al., Cell (2021)](https://doi.org/10.1016/j.cell.2021.03.042)

### Original trial recording

Mouse GT3, recording 1, 5 April 2019. The source presents a rotating reference movie at different angles, with a grating drifting at 2 Hz. Each presentation has one rotation label in radians. The drifting pattern has direction over 360°. Our target is the relative axis orientation in degrees, obtained by folding opposite rotations together. This defines orientation relative to the reference movie. [Archive description and file metadata](https://api.figshare.com/v2/articles/8279387)

| Verified field | Shape | Meaning |
|---|---|---|
| sresp | 11,311 × 4,442, float64 | Cell by presentation, deconvolved stimulus-window response in arbitrary units |
| istim | 4,442, float64 | 4,442 unique rotations, range 0.000609 to 6.282405 radians |
| stimtimes | 4,442 integers | Increasing stimulus onsets in recording frames |
| frametimes, camtimes | 30,041 and 422,995 integers | Acquisition timing metadata |
| stat | 11,311 objects | Cell-region segmentation statistics |
| mean_spont, std_spont | 11,311 each | Per-cell spontaneous statistics |
| u_spont, v_spont | 11,311 × 128 and 128 × 1,092 | Factors of spontaneous population activity |

We transposed sresp and converted responses to float32. The stored range is 0 to 2,054.13. Calcium indicator fluorescence changes with intracellular calcium, which rises after spiking and decays over time. Two-photon microscopy images the indicator in many cell regions. Deconvolution estimates activity from the fluorescence time course. The response matrix summarises activity within each presentation and retains trial-to-trial fluctuations. Electrophysiology measures electrical signals with electrodes and can resolve much finer spike timing. The acquisition and preprocessing have already discarded information needed to reconstruct exact spike times. [Study](https://doi.org/10.1016/j.cell.2021.03.042)

The authors' analysis helper optionally subtracts and scales by spontaneous activity, removes spontaneous PCs and standardises across the supplied stimulus responses. Those operations are downstream of the deposited sresp. Here we read sresp directly and fit our scaler and PCA only on training rows. Cell detection and deconvolution were already performed by the depositors. This is a held-out decoder evaluation conditional on their measurement pipeline. Source MD5 matched `750fedc3e56c3816948f5a55e5a4d7c9`. The loader pins the SHA-256 of those checked bytes before opening the pickled dictionary. [Authors' processing code](https://github.com/MouseLand/stringer-et-al-2019/blob/master/utils.py)

### Neuromatch comparison file

We downloaded and inspected `W3D4_stringer_oribinned1.npz`. Its only fields are `resp` (360 × 23,589 float64) and `stimuli` (360 float32 values, integers from 0 to 359 degrees). SHA-256 matched OSF metadata, `62ea7fd7964d596d098bd66eb5d005db75099bdd5837787bddaa9242923ad320`. The tutorial describes spontaneous normalisation, z-scoring across stimuli and averaging presentations into one-degree bins. Its rows therefore support interpolation among bin means. It lacks the trial identities, trial counts and trial-level noise needed for this project's endpoint. The degree range alone cannot establish motion direction. The tutorial calls these rotations orientations. The recording and stimulus family used for our experiment are identified independently by the Figshare filename. [Tutorial](https://compneuro.neuromatch.io/tutorials/W1D5_DeepLearning/student/W1D5_Tutorial1.html) · [OSF file metadata](https://api.osf.io/v2/files/683xc/)

The OSF project describes itself as a mirror. Its public project metadata returned no separate licence declaration during inspection. We have not established a separate redistribution grant for the teaching file. The GPL-3.0 licence covers the authors' linked code repository. The experimental data terms above come directly from Figshare. [OSF project](https://api.osf.io/v2/nodes/hygbm/) · [Original code](https://github.com/MouseLand/stringer-et-al-2019)
