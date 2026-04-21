import matplotlib
matplotlib.use('Agg')
from flask import Flask, render_template_string, request, jsonify, send_file
import numpy as np
from scipy import signal
import io, wave, base64, zipfile
import matplotlib.pyplot as plt
from datetime import datetime

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
    <head>
    <title>SP24(LTS) of 24F3100195</title>
    <style>
        .horizontal-container {
            display: flex;
            gap: 40px;
            align-items: flex-start;
        }
        .horizontal-container > * {
            margin-right: 20px;
        }
    </style>
    </head>
<body>

<h2>Chandan's Signal Generator & Analyzer</h2>

Frequency:
<input type="range" id="freq" min="20" max="20000" value="440">
<input type="number" id="freqBox" min="20" max="20000" value="440">
Step:
<select id="freqStep">
    <option>0.1</option>
    <option>0.2</option>
    <option>0.5</option>
    <option>0.75</option>
    <option selected>1</option>
    <option>10</option>
    <option>20</option>
    <option>50</option>
    <option>100</option>
    <option>1000</option>
</select><br><br>

Amplitude:
<input type="range" id="amp" min="0" max="1" step="0.1" value="0.5">
<input type="number" id="ampBox" min="0" max="1" step="0.1" value="0.5"><br><br>

Duty:
<input type="range" id="duty" min="0" max="1" step="0.1" value="0.5">
<input type="number" id="dutyBox" min="0" max="1" step="0.1" value="0.5"><br><br>

Duration:
<select id="duration">
    <option selected>5</option>
    <option>10</option>
    <option>15</option>
    <option>30</option>
</select><br><br>

Wave:
<select id="wave">
    <option value="sine">Sinusoid</option>
    <option selected value="square">Square</option>
    <option value="triangle">Triangle</option>
    <option value="chirp">Chirp</option>
    <option value="sinc">Sinc</option>
</select><br><br>

<!-- CHIRP CONTROLS -->
<div id="chirpControls" style="display:none;">
<h4>Chirp Settings</h4>

Start Frequency (f0):
<input type="number" id="f0" value="100"><br><br>

Chirp Type:
<select id="chirpType">
    <option value="linear">Linear</option>
    <option value="logarithmic">Logarithmic</option>
    <option value="quadratic">Quadratic</option>
</select><br><br>
</div>

<button onclick="generate()">Generate</button>

<h3>Audio</h3>
<audio id="player" controls autoplay></audio><br>
<button onclick="downloadAudio()">Download Audio</button>

<div class="horizontal-container">
    <div class="vertical-container">
        <h3>Time Plot</h3>
        <img id="timePlot" width="400">
        <button onclick="downloadPlot('time')">Download</button>
    </div>
    <div class="vertical-container">
        <h3>FFT Plot</h3>
        <img id="fftPlot" width="400">
        <button onclick="downloadPlot('fft')">Download</button>
    </div>
    <div class="vertical-container">
        <h3>STFT Plot</h3>
        <img id="stftPlot" width="400">
        <button onclick="downloadPlot('stft')">Download</button>
    </div>
</div>

<br><br>
<button onclick="downloadAll()">Download All Plots</button>

<script>
function sync(a,b){ a.oninput=()=>b.value=a.value; b.oninput=()=>a.value=b.value;}
sync(freq,freqBox); sync(amp,ampBox); sync(duty,dutyBox);
freqStep.onchange = () => {
    freq.step = freqStep.value;
}

wave.onchange = () => {
    chirpControls.style.display = (wave.value === 'chirp') ? 'block' : 'none';
};

function params(){
    return `?freq=${freq.value}&amp=${amp.value}&duty=${duty.value}&duration=${duration.value}&wave=${wave.value}&f0=${f0.value}&chirpType=${chirpType.value}`;
}

function generate(){
    fetch('/generate',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({
            freq:freq.value,
            amp:amp.value,
            duty:duty.value,
            duration:duration.value,
            wave:wave.value,
            f0:f0.value,
            chirpType:chirpType.value
        })
    })
    .then(r=>r.json())
    .then(r=>{
        player.src = r.audio;
        timePlot.src = r.time;
        fftPlot.src = r.fft;
        stftPlot.src = r.stft;
    });
}

function downloadAudio(){ window.location='/download_audio'+params(); }
function downloadPlot(t){ window.location='/download_plot/'+t+params(); }
function downloadAll(){ window.location='/download_plots'+params(); }
</script>

</body>
</html>
"""

def generate_signal(freq, amp, duty, duration, wave, f0, chirp_type):
    fs = 44100
    t = np.linspace(0, duration, int(fs*duration), endpoint=False)

    if wave == 'sine':
        base = np.sin(2*np.pi*freq*t)
    elif wave == 'square':
        base = signal.square(2*np.pi*freq*t)
    elif wave == 'triangle':
        base = signal.sawtooth(2*np.pi*freq*t, 0.5)
    elif wave == 'chirp':
        base = signal.chirp(t, f0=f0, f1=freq, t1=duration, method=chirp_type)
    elif wave == 'sinc':
        t2 = np.linspace(-1,1,len(t))
        base = np.sinc(freq*t2)
    else:
        base = np.zeros_like(t)

    if wave == 'chirp':
        y = amp * base
    else:                  # PWM only for non-chirp
        pwm = (signal.square(2*np.pi*freq*t, duty=duty)+1)/2
        y = amp * base * pwm

    y_audio = y/np.max(np.abs(y)) if np.max(np.abs(y))!=0 else y
    return t, y, y_audio

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/generate', methods=['POST'])
def generate():
    d = request.get_json()
    t,y,y_audio = generate_signal(
        float(d['freq']),
        float(d['amp']),
        float(d['duty']),
        float(d['duration']),
        d['wave'],
        float(d.get('f0',100)),
        d.get('chirpType','linear')
    )

    buf = io.BytesIO()
    with wave.open(buf,'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes((y_audio*32767).astype(np.int16).tobytes())
    buf.seek(0)
    audio = base64.b64encode(buf.read()).decode()

    def plot(func):
        b=io.BytesIO()
        plt.figure()
        func()
        plt.tight_layout()
        plt.savefig(b, format='png')
        plt.close()
        b.seek(0)
        return "data:image/png;base64,"+base64.b64encode(b.read()).decode()

    time_img = plot(lambda: plt.plot(t[:1000],y[:1000]))

    fft = np.fft.fft(y)
    freqs = np.fft.fftfreq(len(y), d=t[1]-t[0])
    fft_img = plot(lambda: plt.plot(freqs[:len(y)//2], np.abs(fft[:len(y)//2])))

    f,t_s,Sxx = signal.spectrogram(y,44100)
    stft_img = plot(lambda: plt.pcolormesh(t_s,f,10*np.log10(Sxx+1e-10)))

    return jsonify({"audio":"data:audio/wav;base64,"+audio,"time":time_img,"fft":fft_img,"stft":stft_img})

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
@app.route('/download_audio')
def download_audio():
    t,y,y_audio = generate_signal(
        float(request.args['freq']),
        float(request.args['amp']),
        float(request.args['duty']),
        float(request.args['duration']),
        request.args['wave'],
        float(request.args.get('f0',100)),
        request.args.get('chirpType','linear')
    )

    buf=io.BytesIO()
    with wave.open(buf,'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes((y_audio*32767).astype(np.int16).tobytes())
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name=f"signal_{timestamp}.wav")

@app.route('/download_plot/<ptype>')
def download_plot(ptype):
    t,y,_ = generate_signal(
        float(request.args['freq']),
        float(request.args['amp']),
        float(request.args['duty']),
        float(request.args['duration']),
        request.args['wave'],
        float(request.args.get('f0',100)),
        request.args.get('chirpType','linear')
    )

    buf=io.BytesIO()
    plt.figure()

    if ptype=='time':
        plt.plot(t[:1000],y[:1000])
    elif ptype=='fft':
        fft=np.fft.fft(y)
        freqs=np.fft.fftfreq(len(y),d=t[1]-t[0])
        plt.plot(freqs[:len(y)//2],np.abs(fft[:len(y)//2]))
    elif ptype=='stft':
        f,t_s,Sxx=signal.spectrogram(y,44100)
        plt.pcolormesh(t_s,f,10*np.log10(Sxx+1e-10))

    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)

    return send_file(buf, as_attachment=True, download_name=f"{ptype}_{timestamp}.png")

@app.route('/download_plots')
def download_plots():
    t,y,_ = generate_signal(
        float(request.args['freq']),
        float(request.args['amp']),
        float(request.args['duty']),
        float(request.args['duration']),
        request.args['wave'],
        float(request.args.get('f0',100)),
        request.args.get('chirpType','linear')
    )

    zip_buf=io.BytesIO()
    with zipfile.ZipFile(zip_buf,'w') as z:

        def add(name,func):
            b=io.BytesIO()
            plt.figure()
            func()
            plt.savefig(b, format='png')
            plt.close()
            z.writestr(name,b.getvalue())

        add('time.png', lambda: plt.plot(t[:1000],y[:1000]))

        fft=np.fft.fft(y)
        freqs=np.fft.fftfreq(len(y),d=t[1]-t[0])
        add('fft.png', lambda: plt.plot(freqs[:len(y)//2],np.abs(fft[:len(y)//2])))
        
        f,t_s,Sxx=signal.spectrogram(y,44100)
        add('stft.png', lambda: plt.pcolormesh(t_s,f,10*np.log10(Sxx+1e-10)))

    zip_buf.seek(0)
    return send_file(zip_buf, as_attachment=True, download_name="plots.zip")

if __name__ == '__main__':
    app.run(debug=True)