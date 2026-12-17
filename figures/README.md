# figures/

Images used by the README. Keep them PNG, keep them under about 500 KB each, and keep the filenames the README already points at so the links stay valid.

## What is here

| File | What it shows | Where it came from |
| --- | --- | --- |
| `screenshot.png` | The app itself, with the sidebar and the plots | **Placeholder. You must replace this.** |
| `time-domain-input.png` | Time domain of the noisy 1 kHz tone, first 20 ms | Exported from the project report |
| `spectrum-input.png` | Magnitude spectrum of the noisy input, 0 to 22.05 kHz | Exported from the project report |
| `response-comparison.png` | Butterworth (4th order) vs FIR (51 taps) frequency response | Exported from the project report |
| `spectrum-comparison.png` | Filtered output spectra for both filters | Exported from the project report |
| `spectrum-output-iir.png` | Filtered output spectrum, Butterworth only | Exported from the project report |
| `spectrum-output-fir.png` | Filtered output spectrum, FIR only | Exported from the project report |

The six result plots were exported from the figures embedded in the report PDF, so they show exactly the results you discussed in the report. They are about 1300 to 1550 pixels wide, which is fine for a README.

## The one thing you have to do

`screenshot.png` is a grey placeholder. Replace it with a real capture of the app, because a screenshot of the running interface is the first thing anyone looks at in a repo.

1. Run `streamlit run app.py`.
2. Set up a case worth looking at: Generate Tone at 1000 Hz, Enable Noise with Gaussian at 0.5, IIR Butterworth low-pass at 1500 Hz.
3. Make the browser window wide enough that the sidebar and the plots are both visible, and capture the window (macOS: `Cmd+Shift+4` then space; Windows: `Win+Shift+S`).
4. Save it over `figures/screenshot.png`. Crop out the browser chrome if you want it to look cleaner.

## If you want sharper figures

Re-run the app, right-click a plot, and save the image, or add a higher DPI to the matplotlib figures. The report's figures are also available as PNG pages if you re-export them from the PDF, but taking them from the live app keeps the README consistent with the code.
