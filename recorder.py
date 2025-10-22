import sounddevice as sd
import numpy as np
import wave
import datetime

# --- Configuration ---
WAVE_FILENAME_PREFIX = "system_recording"
RATE = 44100
CHANNELS = 1  # Mono for simplicity
# ---------------------

print("Attempting to record system audio (desktop sound). Press Ctrl+C to stop.")

# Use default output device for system audio recording
device = sd.default.device[1]  # Output device index

frames = []

try:
    with sd.InputStream(samplerate=RATE, channels=CHANNELS, device=device) as stream:
        while True:
            data, overflowed = stream.read(CHUNK := 1024)
            frames.append(data)
except KeyboardInterrupt:
    print("\nRecording stopped.")
except Exception as e:
    print(f"Error recording system audio: {e}")
    print("Falling back to microphone recording...")
    # Fallback to microphone
    import pyaudio
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=1024)
    frames = []
    try:
        while True:
            data = stream.read(1024)
            frames.append(np.frombuffer(data, dtype=np.int16))
    except KeyboardInterrupt:
        print("\nRecording stopped.")
    stream.stop_stream()
    stream.close()
    p.terminate()

# Generate unique filename with timestamp
timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
filename = f"{WAVE_FILENAME_PREFIX}_{timestamp}.wav"

# Save to file
wf = wave.open(filename, 'wb')
wf.setnchannels(CHANNELS)
wf.setsampwidth(2)  # 16-bit
wf.setframerate(RATE)
if isinstance(frames[0], np.ndarray):
    wf.writeframes(np.concatenate(frames).tobytes())
else:
    wf.writeframes(b''.join(frames))
wf.close()

print(f"Recording saved to {filename}")