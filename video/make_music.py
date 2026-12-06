"""Original light background music for the walkthrough video (standard library only).
Soft pluck arpeggio + bell melody + quiet pad, C major, chords C - Am - F - G, 84 BPM.
Run: python video/make_music.py <seconds>   ->  video/music.wav
"""
import math, os, struct, sys
from array import array

SR, BPM = 44100, 84
BEAT = 60.0 / BPM
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music.wav")

CHORDS = [  # (pad notes, arp notes) per bar
    ([130.81, 164.81, 196.00], [261.63, 329.63, 392.00, 329.63]),   # C
    ([110.00, 130.81, 164.81], [220.00, 261.63, 329.63, 261.63]),   # Am
    ([87.31, 110.00, 130.81], [220.00, 261.63, 349.23, 261.63]),    # F
    ([98.00, 123.47, 146.83], [196.00, 246.94, 293.66, 246.94]),    # G
]
N = dict(A4=440.0, C5=523.25, D5=587.33, E5=659.25, G5=783.99, G4=392.0)
PHRASE_A = [("E5", 0, 1.5), ("D5", 1.5, .5), ("C5", 2, 2), ("C5", 4, 1), ("E5", 5, 1), ("D5", 6, 2),
            ("C5", 8, 1.5), ("A4", 9.5, .5), ("A4", 10, 2), ("D5", 12, 1), ("E5", 13, 1), ("G5", 14, 2)]
PHRASE_B = [("G5", 0, 1.5), ("E5", 1.5, .5), ("C5", 2, 2), ("A4", 4, 1), ("C5", 5, 1), ("E5", 6, 2),
            ("D5", 8, 1.5), ("C5", 9.5, .5), ("A4", 10, 2), ("G4", 12, 2), ("D5", 14, 2)]

def note(buf_l, buf_r, start, f, dur, kind, vol, pan):
    i0 = int(start * SR)
    n = int(dur * SR)
    gl, gr = vol * (1 - pan) , vol * (1 + pan)
    w = 2 * math.pi * f / SR
    for k in range(n):
        i = i0 + k
        if i >= len(buf_l): break
        t = k / SR
        if kind == "pluck":
            s = math.sin(w * k) * math.exp(-t * 5.5) + 0.25 * math.sin(2 * w * k) * math.exp(-t * 9)
        elif kind == "bell":
            env = min(1.0, t / 0.01) * math.exp(-t * 1.6) * min(1.0, (dur - t) / 0.25 if dur > 0.25 else 1)
            s = (math.sin(w * k) + 0.35 * math.sin(2 * w * k) * math.exp(-t * 2) + 0.12 * math.sin(3 * w * k)) * env
        else:  # pad: slow attack and release
            env = min(1.0, t / 0.6) * min(1.0, (dur - t) / 0.8 if dur > 0.8 else 1)
            s = math.sin(w * k) * env
        buf_l[i] += s * gl
        buf_r[i] += s * gr

def make(seconds):
    total = int(seconds * SR)
    L, R = array("f", [0.0]) * total, array("f", [0.0]) * total
    bars = int(seconds / (4 * BEAT)) + 1
    for b in range(bars):
        t0 = b * 4 * BEAT
        pad, arp = CHORDS[b % 4]
        for f in pad:
            note(L, R, t0, f, 4 * BEAT + 0.4, "pad", 0.07, 0)
        for j in range(8):
            note(L, R, t0 + j * BEAT / 2, arp[j % 4], 1.2, "pluck", 0.16, -0.25 if j % 2 else 0.25)
        if (b // 4) % 2 == 0 or True:
            phrase = PHRASE_A if (b // 4) % 2 == 0 else PHRASE_B
            if b % 4 == 0:
                for nm, st, du in phrase:
                    note(L, R, t0 + st * BEAT, N[nm], du * BEAT * 1.05, "bell", 0.2, 0.1)
    # fades and peak normalisation to a low, safe level
    peak = max(max(L), -min(L), max(R), -min(R)) or 1.0
    g = 0.35 / peak
    fi, fo = int(3 * SR), int(4 * SR)
    for i in range(total):
        f = min(1.0, i / fi, (total - i) / fo)
        L[i] *= g * f; R[i] *= g * f
    import wave
    with wave.open(OUT, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        data = array("h")
        for l, r in zip(L, R):
            data.append(int(max(-1, min(1, l)) * 32767)); data.append(int(max(-1, min(1, r)) * 32767))
        wf.writeframes(data.tobytes())
    return OUT

if __name__ == "__main__":
    print(make(float(sys.argv[1]) if len(sys.argv) > 1 else 30))
