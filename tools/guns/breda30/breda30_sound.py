"""breda30_sound.py UNPACKED_SOUNDS OUT.wav : the reload's sound, cut from three of the game's own reload sounds and laid on the moments of #FPVBreda30Reload.
UNPACKED_SOUNDS has mg42_r.wav, leen_r.wav, mona_r.wav and zb26_r.wav out of the game's Sounds.dta (22,050 Hz, 16 bit, mono)."""
import sys
import wave
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import breda30_clips as C
import numpy as np

RATE, FPS = 22050, 25.0
# source, from, to, the moment in it, the frame it belongs to, loudness
CUTS = [("mg42_r", .25, .50, .37, C.PRESS, .50),                          # the catch
        ("mg42_r", .50, .80, .54, C.OPEN, .55),                           # the magazine lies at its stop
        ("mona_r", 1.20, 1.50, 1.28, C.IN - 13, .55),                     # the charger's nose finds the mouth
        ("leen_r", .90, 1.27, 1.09, C.IN, .80),                           # twenty cartridges go home
        ("mona_r", 1.84, 2.08, 1.89, C.DRAWN, .42),                       # the empty charger comes out
        ("zb26_r", 1.30, 1.95, 1.58, C.SHUT, 1.0),                        # the magazine falls shut
        ("zb26_r", 2.05, 2.17, 2.10, C.BACK - 3, .8),                     # the handle goes back
        ("zb26_r", 2.12, 2.255, 2.18, C.BACK, .95), ("zb26_r", 2.255, 2.95, 2.29, C.HOME, .85)]


def read(p):
    with wave.open(str(p)) as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, RATE), p
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)


def make(src):
    out = np.zeros(int((C.END / FPS + .35) * RATE))
    for name, a, b, at, frame, loud in CUTS:
        x = read(Path(src) / (name + ".wav"))[int(a * RATE):int(b * RATE)].copy(); n = min(int(.02 * RATE), len(x) // 3); m = min(int(.10 * RATE), len(x) // 2)
        x[:n] *= np.linspace(0, 1, n) ** 2; x[-m:] *= np.linspace(1, 0, m) ** 2; k = int((frame / FPS - (at - a)) * RATE); assert k >= 0 and k + len(x) <= len(out), (name, frame); out[k:k + len(x)] += x * loud
    return out * min(1.0, 31000 / np.abs(out).max())


if __name__ == "__main__":
    x = make(sys.argv[1])
    with wave.open(sys.argv[2], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(x.astype("<i2").tobytes())
    print(Path(sys.argv[2]).name, "%.2f s" % (len(x) / RATE))
