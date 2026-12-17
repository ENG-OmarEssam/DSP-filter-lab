import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, lfilter, freqz, firwin
from scipy.io import wavfile
import io

# ================= Utilities =================
def create_audio(signal, fs):
    m = np.max(np.abs(signal))
    signal = signal / m if m > 0 else signal
    data = np.int16(signal * 32767)
    buf = io.BytesIO()
    wavfile.write(buf, fs, data)
    return buf

# ================= App Config =================
st.set_page_config(page_title="DSP Experiment Lab", layout="wide")
st.title("DSP Lab: Signal Analysis & Filter Comparison")

# ================= Session State =================
if "saved_filters" not in st.session_state:
    st.session_state.saved_filters = {}

# ================= Input Signal =================
st.sidebar.header("Input Signal")
source = st.sidebar.radio("Source", ["Generate Tone", "Upload WAV"], horizontal=True)

if source == "Generate Tone":
    fs = st.sidebar.number_input("Sampling Frequency (Hz)", 8000, 96000, 44100)
    duration = st.sidebar.slider("Duration (s)", 1.0, 5.0, 2.0)
    freq = st.sidebar.slider("Signal Frequency (Hz)", 100, 5000, 1000)

    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    clean = np.sin(2 * np.pi * freq * t)

else:
    file = st.sidebar.file_uploader("Upload WAV", type=["wav"])
    if file is None:
        st.stop()

    fs, data = wavfile.read(file)
    if data.dtype == np.int16:
        data = data / 32768.0

    clean = data[:, 0] if data.ndim > 1 else data
    t = np.arange(len(clean)) / fs

# ================= Noise =================
st.sidebar.markdown("---")
st.sidebar.header("Noise Settings")

enable_noise = st.sidebar.checkbox("Enable Noise", value=False)

if enable_noise:
    noise_type = st.sidebar.radio(
        "Noise Type",
        ["Gaussian (White Noise)", "Low Freq Hum (50 Hz)"]
    )

    noise_level = st.sidebar.slider(
        "Noise Level",
        0.0, 5.0, 0.5
    )

    if noise_type == "Gaussian (White Noise)":
        noise = np.random.normal(0, noise_level, clean.shape)
    else:
        noise = noise_level * np.sin(2 * np.pi * 50 * t)

    signal = clean + noise
else:
    signal = clean

# ================= Audio =================
st.subheader("Audio")
st.audio(create_audio(signal, fs), format="audio/wav")

# ================= Filter Design =================
st.sidebar.markdown("---")
st.sidebar.header("Filter Design")

family = st.sidebar.radio("Filter Family", ["IIR (Butterworth)", "FIR (Window)"])
mode = st.sidebar.radio("Type", ["Low Pass", "High Pass"], horizontal=True)
cutoff = st.sidebar.slider("Cutoff Frequency (Hz)", 100, 10000, 1500)

nyq = fs / 2
norm_cut = min(cutoff / nyq, 0.99)

if family == "IIR (Butterworth)":
    order = st.sidebar.slider("Order", 1, 20, 4)
    b, a = butter(order, norm_cut, btype=mode.lower().replace(" ", ""))
else:
    taps = st.sidebar.slider("Number of Taps", 11, 201, 51, step=2)
    pass_zero = mode == "Low Pass"
    cut_fir = min(cutoff, 0.99 * nyq)
    b = firwin(taps, cut_fir, fs=fs, pass_zero=pass_zero, window="hamming")
    a = 1.0

# ================= Processing =================
filtered = lfilter(b, a, signal)
st.audio(create_audio(filtered, fs), format="audio/wav")

# ================= Frequency Analysis =================
N = min(len(signal), 100000)
freqs = np.fft.fftfreq(N, 1/fs)[:N//2]

fft_in = np.abs(np.fft.fft(signal[:N]))[:N//2]
fft_out = np.abs(np.fft.fft(filtered[:N]))[:N//2]

# ================= Visualization =================
st.subheader("Visualization")

# 1️⃣ Time Domain (INPUT)
fig, ax = plt.subplots(figsize=(8, 3))
zoom_time = 0.02  # 20 ms
z = int(zoom_time * fs)
ax.plot(t[:z], signal[:z])
ax.set_title("Time Domain (Input Signal)")
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Amplitude")
ax.grid(True)
st.pyplot(fig)

# 2️⃣ Frequency Domain (INPUT)
fig, ax = plt.subplots(figsize=(8, 3))
ax.plot(freqs, 20*np.log10(fft_in + 1e-9))
ax.set_xlim(0, fs/2)
ax.set_title("Frequency Domain (Input Signal)")
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.grid(True)
st.pyplot(fig)

# 3️⃣ Frequency Response (CURRENT FILTER)
w, h = freqz(b, a, worN=4096, fs=fs)

fig, ax = plt.subplots(figsize=(8, 3))
ax.plot(w, 20*np.log10(np.abs(h)))
ax.axvline(cutoff, color="red", linestyle="--")
ax.set_ylim(-100, 10)
ax.set_title("Filter Frequency Response")
ax.grid(True)
st.pyplot(fig)

# 4️⃣ Frequency Domain (OUTPUT)
fig, ax = plt.subplots(figsize=(8, 3))
ax.plot(freqs, 20*np.log10(fft_out + 1e-9))
ax.set_xlim(0, fs/2)
ax.set_title("Frequency Domain (Filtered Output)")
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.grid(True)
st.pyplot(fig)

# ================= Save Filter =================
st.markdown("---")
st.subheader("Save Filter")

name = st.text_input("Filter Name")

if st.button("Save Filter"):
    if name.strip():
        st.session_state.saved_filters[name] = {
            "family": family,
            "w": w,
            "h": h,
            "freqs": freqs,
            "fft_out": fft_out
        }
        st.success("Filter saved successfully")

# ================= Comparison =================
st.markdown("---")
st.subheader("Comparison")

keys = list(st.session_state.saved_filters.keys())

if len(keys) >= 2:
    A = st.selectbox("Filter A", keys)
    B = st.selectbox("Filter B", keys, index=1)

    if A != B:
        FA = st.session_state.saved_filters[A]
        FB = st.session_state.saved_filters[B]

        # Frequency Response Comparison
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(FA["w"], 20*np.log10(np.abs(FA["h"])), label=A)
        ax.plot(FB["w"], 20*np.log10(np.abs(FB["h"])), label=B)
        ax.set_ylim(-100, 10)
        ax.set_title("Frequency Response Comparison")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)

        # Frequency Domain Comparison (OUTPUT)
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(FA["freqs"], 20*np.log10(FA["fft_out"] + 1e-9), label=A)
        ax.plot(FB["freqs"], 20*np.log10(FB["fft_out"] + 1e-9), label=B)
        ax.set_xlim(0, fs/2)
        ax.set_title("Frequency Domain Comparison (Filtered Output)")
        ax.legend()
        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Magnitude (dB)")
        ax.grid(True)
        st.pyplot(fig)
else:
    st.info("Save at least two filters to compare.")
