### p.2
Hi everyone, I'm Yi-Fang. Machine learning is now part of our research landscape to solve various problems. To ask further questions, we need to ask our first physics question : why do we need machine learning to detect gravitational waves?

The first idea is that a gravitational wave is a strain field of spacetime. Linearization of Einstein's equations gives a wave with two polarizations, plus and cross, shown at the top right. The wave changes the proper distance between masses: one axis stretches while the other shrinks. So the difference between two perpendicular lengths changes by h times L.

And an interferometer turns this into interference strength. Since we assume that the source is very far away from LIGO, if we monitor its change, we can obtain the strain field, which means the field has sign. And h is tiny, about ten to the minus twenty-one. So a 4-kilometer arm changes by roughly one four-hundredth of a proton.

LIGO has two detectors, H1 and L1, about 3,000 kilometers apart, which is about 10 milliseconds for light. A real wave hits both within 10 ms, usually with opposite sign because of how the detectors are oriented. Local noise, on the other hand, is uncorrelated. Please keep that in mind.

So how do we find such a tiny signal? The standard tool is the matched filter. With Gaussian noise and a known waveform, this is optimal. For binary black holes we do know the waveform, because the quadrupole formula and numerical relativity predict it precisely. For bursts like supernovae, though, there's no reliable template. This is why we want to use ML to flag unidentified GW and help further research.

### p.3
Our data come from the NSF HDR A3D3 challenge on Codabench, built on real LIGO O3 noise. There are three classes: background, injected binary black holes, and low-frequency sine-Gaussians between 64 and 512 Hz, which are a generic bursts with no specific shape. 

---
In the time domain, you can't tell the classes apart by eye. In the spectrum, you can. BBH adds a sharp low-frequency peak, and the sine-Gaussian adds excess power at a few hundred hertz.
---

In the time domain, you can't tell the classes apart by eye. In the spectrum, you can. BBH adds a sharp low-frequency peak, and the sine-Gaussian adds excess power at a few hundred hertz.

Our baselines: random guessing, with an AUC of 0.5; the Codabench autoencoder, B0; and GWAK, which we call A.


### p.4
For anomaly detection, what we want is a machine which reports mostly true positive signals and only a few false positive signals. Each model gives every window an anomaly score and the signals with most deviated anomaly scores will be reported. Since we use mainly autoencoders, so we use  reconstruction errors as the anomaly scores. The TPR is the fraction of signals we flag, and the FPR is the fraction of noise we flag. Sweep τ and you get the ROC curve. Our model should at least beat random guessed results, which is the straight curve with slope 1.

Physically, though, what matters is the low-FPR end. A year has about 600 million 50-millisecond windows, so even a 1% FPR means millions of false alarms. That's why we compare TPR at very low FPR.

So about our results, we have two claims. First, at low FPR, autoencoders with smaller patches reach a higher TPR. Second, the correlation between H1 and L1 alone already does well, without a neural network. That follows directly from the physics: a real wave shows up in both detectors within 10 ms, with a predictable sign, and noise doesn't.

Next, my teammate will walk you through our models.