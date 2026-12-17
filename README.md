# DSP Filter Lab: FIR vs IIR Audio Filtering

An interactive Streamlit app for hearing and measuring what a digital filter does to a signal: generate a tone or load a WAV file, add noise, design a Butterworth or windowed-FIR filter, and compare two saved filters on the same axes.

![The lab running with a noisy 1 kHz tone and a Butterworth low-pass filter](figures/screenshot.png)

*Screenshot: a 1 kHz tone with Gaussian noise at level 0.5, filtered by a 4th-order Butterworth low-pass at 1.5 kHz.*

## What it does and why

A filter is usually taught as a magnitude response curve, and that curve never tells you what the filter does to a signal you can actually hear. This app closes that loop. You pick a signal, add a known amount of noise, design a filter, and then hear the input and the output while looking at the time waveform, the input spectrum, the filter response and the output spectrum side by side. Saving two filters lets you put an IIR and an FIR design under the same conditions and see the trade-off directly: a Butterworth reaches a given attenuation with a low order, while a Hamming-windowed FIR trades a wider transition band for a flat passband and linear phase.

I built it for the Digital Signal Processing course, and it has been the fastest way for me to build intuition about cutoff frequency, filter order and transition width.

## Features

- **Two signal sources:** a sine tone you configure (sampling rate 8 to 96 kHz, duration 1 to 5 s, frequency 100 to 5000 Hz), or your own `.wav` file (the first channel is used, so stereo input is handled).
- **Two noise models:** Gaussian white noise with adjustable standard deviation, or 50 Hz power-line hum at adjustable amplitude.
- **Two filter families:** IIR Butterworth (order 1 to 20) and FIR with a Hamming window (11 to 201 taps).
- **Low-pass and high-pass** for both families, with a cutoff slider from 100 Hz to 10 kHz.
- **Four linked plots:** time domain of the input, input magnitude spectrum, the filter's own frequency response, and the filtered output spectrum.
- **Audio playback** of the noisy input and the filtered output, normalized to full scale so both are audible.
- **Save and compare:** store any filter's response and output spectrum under a name, then overlay two saved filters in a response plot and an output-spectrum plot.

## How to run

```bash
git clone https://github.com/<your-username>/dsp-filter-lab.git
cd dsp-filter-lab
pip install -r requirements.txt
streamlit run app.py
```

Streamlit prints a local URL, usually <http://localhost:8501>. Open it in a browser.

Requires Python 3.9 or newer. Developed and tested on Python 3.10 with Streamlit 1.65.

## How it works

**Signals.** A generated tone is `sin(2*pi*f*t)` over a time vector `np.linspace(0, duration, int(fs*duration), endpoint=False)`. An uploaded WAV is read with `scipy.io.wavfile`, converted from int16 to floats in `[-1, 1)`, and reduced to mono by taking the first channel.

**Noise.** Gaussian white noise is `np.random.normal(0, level, shape)`, so `level` is the standard deviation of the added noise and a larger value means a worse signal-to-noise ratio. The 50 Hz model is `level * sin(2*pi*50*t)`, a narrowband interferer rather than broadband noise, so it tests something different. It sits far below the tone: a low-pass filter passes the hum along with the tone and does nothing about it, while a high-pass filter set between 50 Hz and 1 kHz removes the hum and keeps the tone. Gaussian noise is the case a low-pass filter is actually meant to solve.

**Filter design.**

- IIR: `scipy.signal.butter(order, Wn, btype=...)` with `Wn = min(cutoff/nyquist, 0.99)`, giving a normalized cutoff below the Nyquist limit. The coefficients are applied with `lfilter(b, a, signal)`, which is the direct-form recursion you derive by hand in the course.
- FIR: `scipy.signal.firwin(taps, cutoff, fs=fs, pass_zero=..., window="hamming")` with `a = 1.0`. The tap slider moves in steps of 2 from 11, so the length stays odd and the filter keeps its type-I linear phase.

**Spectrum.** Both spectra are a single FFT of the first 100,000 samples, plotted as `20*log10(|X|)` against `np.fft.fftfreq`. No window is applied and there is no averaging, so the noise floor in the plot is a single realization and looks ragged; that is expected, not a bug.

**Comparison.** Saving a filter stores its frequency axis `w`, its response `h`, the signal's `freqs` and its filtered spectrum `fft_out` in `st.session_state`. Selecting two entries overlays them without recomputing anything.

## Results

The figures below come from the report's experiment: a 1 kHz tone at 44.1 kHz sampling, Gaussian noise at level 0.5, and a low-pass filter at 1.5 kHz.

**The noisy input.** The 1 kHz periodicity is still visible in the envelope, but the waveform itself is jagged. At this noise level you would struggle to read the tone by eye, which is the point of filtering it.

![Time domain of the noisy input signal](figures/time-domain-input.png)

**Input spectrum.** The 1 kHz component is a single sharp peak, and the Gaussian noise raises the floor across the whole band up to 22.05 kHz.

![Magnitude spectrum of the noisy input](figures/spectrum-input.png)

**Filter response, IIR against FIR.** Both designs pass the tone and attenuate above the cutoff. The 4th-order Butterworth rolls off smoothly and keeps falling; the 51-tap Hamming FIR reaches about -60 dB and then shows the stopband ripple that windowing leaves behind.

![Frequency response of the Butterworth and FIR filters](figures/response-comparison.png)

**Filtered output.** After the low-pass filter, the noise bandwidth drops from roughly 22 kHz to about 1.5 kHz, which the report measures as a large reduction in noise energy, and the time-domain waveform comes back close to a clean sinusoid. The two filtered spectra are in `figures/spectrum-comparison.png`, and the single-filter outputs are in `figures/spectrum-output-iir.png` and `figures/spectrum-output-fir.png`.

![Filtered output spectra for both filters](figures/spectrum-comparison.png)

## What I'd do next

- Let the user choose the FIR window (Kaiser, Blackman, rectangular) and compare windowing effects directly, since the sidelobe level is the interesting part.
- Plot phase response and group delay, so the linear-phase claim about FIR filters becomes something you can see rather than something you take on faith.
- Replace the raw FFT with a Welch estimate, or average over several segments, so the noise floor is stable instead of a single noisy realization.
- Compute SNR before and after filtering numerically and show the number, instead of judging the improvement by eye.
- Save filter designs to disk (or encode them in the URL) so a configuration can be shared, instead of living only in session state.

## Credit

Course project for **Digital Signal Processing**, taught by **Dr. Doaa Gamal**, 2025.
