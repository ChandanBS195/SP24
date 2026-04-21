# 🎧 Signal Generator & Analyzer Web App

A web-based Digital Signal Processing (DSP) tool that allows users to generate, analyze, visualize, and download different types of audio signals.

---

## 👨‍💻 Author

**Chandan Shaw**
B.Tech Student | DSP & Web Development Enthusiast

---

## 🚀 Features

### 🎵 Signal Generator

* Generate different waveforms:

  * Sinusoidal
  * Square
  * Triangle
  * Chirp (Linear, Logarithmic, Quadratic)
  * Sinc
* Adjustable parameters:

  * Frequency (20 Hz – 20 kHz)
  * Amplitude (0-1)
  * Duty Cycle (for PWM-based signals)
  * Duration  (5-30 sec)

---

### 📊 Signal Analyzer

* Time-domain waveform visualization
* Frequency-domain analysis using FFT
* Time-frequency analysis using STFT (Spectrogram)

---

### 🔊 Audio Playback & Download

* Play generated signal directly in browser
* Download generated audio as `.wav` file

---

### 📥 Export Options

* Download individual plots:

  * Time plot
  * FFT plot
  * STFT plot
* Download all plots as a ZIP file

---

## 🧠 Core Concepts Used

* Digital Signal Processing (DSP)
* Fourier Transform (FFT)
* Short-Time Fourier Transform (STFT)
* Signal Modulation (PWM-based shaping)
* Chirp signal generation
* Sampling & audio signal normalization

---

## 🛠️ Tech Stack

### Backend

* Python
* Flask
* NumPy
* SciPy
* Matplotlib

### Frontend

* HTML
* CSS
* JavaScript (Fetch API)

---

## 📁 Project Structure

```
project/
│
├── LTS.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── Procfile            # For Render deployment
└── README.md           # Project documentation
```

---

## ☁️ Deployment (Render)

1. Push project to GitHub
2. Go to Render Dashboard
3. Create new **Web Service**
4. Connect your repository

Set the following:

**Build Command**

```
pip install -r requirements.txt
```

**Start Command**

```
gunicorn LTS:app
```

---

## ⚠️ Notes

* Uses `matplotlib` in non-GUI mode (`Agg`) for server-side plotting
* Heavy libraries like SciPy may increase build time
* Designed for educational and DSP experimentation purposes

---

## 🔮 Future Improvements

* Add real-time signal generation (Web Audio API)
* Improve UI/UX design
* Add filter design (FIR/IIR)
* Add waveform export as CSV
* Add live microphone input analysis
* Optimize performance for large signals