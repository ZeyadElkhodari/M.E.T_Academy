<div align="center">

# Voice Equalizer & Audio Noise Cancellation System

### A MATLAB-based Digital Signal Processing project

**Sampling · ADC Quantization · FFT · Butterworth Filtering · Noise Reduction · SNR**

![MATLAB](https://img.shields.io/badge/MATLAB-R2020b%2B-0076A8?logo=mathworks&logoColor=white)
![DSP](https://img.shields.io/badge/Domain-Digital%20Signal%20Processing-176B5B)
![Project](https://img.shields.io/badge/Type-Academic%20Project-6C5CE7)
![Status](https://img.shields.io/badge/Status-Ready%20for%20Testing-orange)

</div>

---

## Overview

**Voice DSP Studio** is an educational MATLAB application for exploring practical Digital Signal Processing concepts through recorded or imported speech audio.

The project brings together the main stages of a simple voice-processing workflow: sampling and discrete-time representation, ADC quantization, frequency-domain analysis using the FFT, Butterworth low-pass filtering, basic noise-reduction methods, and signal-to-noise ratio (SNR) evaluation when a clean reference signal is available.

It is designed around the topics covered in the accompanying **Digital Signal Processing** course lectures. The application is intended for learning, demonstrations, and experimentation—not as a commercial or studio-grade audio restoration product.

## Project workflow

![Voice DSP processing pipeline](docs/images/dsp-workflow.png)

## Features

| Module | What it demonstrates |
|---|---|
| Audio input | Import a `.wav` recording or record a short microphone sample |
| Sampling | Sampling frequency, Nyquist frequency, and an aliasing demonstration |
| ADC quantization | Select bit depth and amplitude range; inspect quantization levels, step size, and RMS error |
| FFT analyzer | View the input and processed signals in the frequency domain |
| Butterworth LPF | Apply a configurable low-pass Butterworth filter |
| Noise reduction | Compare spectral subtraction with a moving-average filter |
| SNR evaluation | Measure SNR before and after processing when the original clean signal is retained |
| LTI & convolution | Explore an impulse response and the discrete convolution sum |
| Audio output | Listen to the input/output and export the processed signal as WAV |

## Visual concept preview

The following figure uses a **synthetic example signal** to illustrate the kind of time- and frequency-domain comparison used in DSP. It is not a screenshot or measured result from the MATLAB application.

![Synthetic DSP signal analysis illustration](docs/images/signal-analysis-illustration.png)

## Getting started

### Requirements

- MATLAB.
- **Signal Processing Toolbox** for the `butter` and `filtfilt` functions used by the Butterworth filter.
- A microphone is optional and only needed for the recording feature.
- A WAV file can be used instead of microphone input.

> The application implements FFT analysis, quantization, convolution, and the educational spectral-subtraction routine directly in MATLAB. The Butterworth filter requires the Signal Processing Toolbox.

### Run the application

1. Download or clone this repository.
2. Open MATLAB.
3. Set MATLAB's **Current Folder** to this project directory.
4. Run the following command in the Command Window:

```matlab
VoiceDSP_MATLAB
```

5. Load a WAV file or record a short audio sample.
6. Apply the DSP operations and compare the input and processed signal.
7. Save the output as a WAV file when finished.

## Suggested demonstration

For a clear classroom demonstration, follow this sequence:

1. **Load audio** — import a speech recording in WAV format.
2. **Inspect the signal** — observe its time-domain waveform and FFT spectrum.
3. **Sampling and aliasing** — open the sampling demo and explain the Nyquist condition.
4. **Quantization** — try several bit depths (for example, 3, 8, and 16 bits) and compare the quantization step and RMS error.
5. **Butterworth filtering** — apply a low-pass filter with a cutoff frequency below the Nyquist frequency.
6. **Controlled noise test** — use *Add Test Noise* to add white noise while retaining the original signal as a clean reference.
7. **Noise reduction** — apply spectral subtraction, then compare it with moving-average smoothing.
8. **SNR evaluation** — calculate SNR before and after processing.
9. **LTI and convolution** — open the demonstration and explain the input sequence, impulse response, and output.
10. **Export** — save the processed audio as a WAV file.

A step-by-step experiment sheet is included as [`EXPERIMENT_SHEET.txt`](EXPERIMENT_SHEET.txt).

## DSP concepts and equations

### Sampling and Nyquist frequency

For a sampling frequency \(f_s\), the Nyquist frequency is:

\[
f_N = \frac{f_s}{2}
\]

The sampling theorem requires the sampling frequency to be at least twice the highest frequency component of a band-limited signal. The sampling demo illustrates how sampling below this condition can cause aliasing.

### Uniform ADC quantization

For an \(m\)-bit quantizer, the number of quantization levels is:

\[
L = 2^m
\]

For the configured input range \([x_{\min}, x_{\max}]\), the quantization step is:

\[
\Delta = \frac{x_{\max}-x_{\min}}{L}
\]

The application also calculates the RMS quantization error for the selected settings.

### FFT analysis

The application uses the Fast Fourier Transform (FFT) to inspect the signal's frequency content and compare the input spectrum with the processed spectrum.

### Butterworth low-pass filter

The configurable Butterworth low-pass filter is used to attenuate frequency components above the selected cutoff frequency. The course material discusses Butterworth low-pass filtering in the context of anti-aliasing.

### Noise reduction and SNR

Two educational noise-reduction approaches are included:

- **Spectral subtraction:** estimates a noise spectrum from low-energy frames and subtracts it from the noisy magnitude spectrum.
- **Moving average:** uses a short averaging window to smooth rapid variations in the signal.

SNR is evaluated using a known clean reference:

\[
\mathrm{SNR}_{dB} =
10\log_{10}\left(
\frac{\text{mean}(x_{\text{clean}}^2)}
{\text{mean}((x_{\text{noisy}}-x_{\text{clean}})^2)}
\right)
\]

For a valid before/after comparison, use **Add Test Noise**. An arbitrary noisy recording without a clean reference does not provide enough information to calculate its true SNR.

### LTI systems and convolution

The LTI demonstration uses an input sequence \(x[n]\), an impulse response \(h[n]\), and their linear convolution:

\[
y[n] = x[n] * h[n]
\]

This illustrates the relationship between an LTI system's impulse response and its output.

## Alignment with course lectures

The table below maps the implemented demonstrations to the topics identified in the supplied course materials.

| Course lecture | Related course topics | Project connection |
|---|---|---|
| Lecture 1 | DSP introduction, sampling/quantization, DFT and FFT, filtering | Audio workflow and FFT analysis |
| Lecture 2 | Continuous and discrete signals, sampling and sampling theorem | Discrete audio input and sampling demo |
| Lecture 3 | Anti-aliasing filtering, Butterworth filter, quantization | Nyquist demo, Butterworth LPF, ADC quantization |
| Lecture 4 | Digital signals and systems, unit-step and unit-impulse sequences, sinusoidal sequences | Discrete-sequence and LTI/convolution concepts |
| Lecture 5 | LTI systems and impulse response | Impulse-response demonstration |
| Lecture 7 | Digital convolution | Convolution demonstration |
| Lecture 8 | Time and frequency domains, Fourier transform | Time-domain and FFT spectrum views |
| Lecture 10 | SNR, noise types, moving average, median filter, spectral subtraction | SNR evaluation and noise-reduction methods |

## Repository structure

```text
Digital Signal Processing/
├── README.md
└── Voice Equalizer & Audio Noise Cancellation System/
    ├── README.md
    ├── VoiceDSP_MATLAB.m
    ├── EXPERIMENT_SHEET.txt
    └── docs/
        └── images/
            ├── dsp-workflow.png
            └── signal-analysis-illustration.png
```

## Important notes and limitations

- The current implementation processes audio after it is loaded or recorded; it is not a continuous real-time microphone noise-cancellation system.
- Stereo WAV files are converted to mono for this implementation.
- Spectral subtraction is an educational implementation and may introduce artifacts; it should not be interpreted as professional speech enhancement.
- The SNR comparison is meaningful only when the clean reference is known. The built-in controlled-noise feature provides such a reference.
- The figures in this README are explanatory illustrations, not screenshots or experimental results from a MATLAB run.
- MATLAB execution and toolbox availability should be verified on the target computer before the final presentation.

## Academic scope

This repository is an educational course project created to demonstrate selected Digital Signal Processing principles in MATLAB. It is not intended for clinical, safety-critical, or commercial audio applications.

---

<div align="center">

**Digital Signal Processing — MATLAB Project**

*Voice Equalizer & Audio Noise Cancellation System*

</div>
