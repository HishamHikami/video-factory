"""Procedural sound effects (numpy only) + voice-dominant mixer. ABSOLUTELY NO MUSIC:
no tonal beds, no melodies, no loops — only short foley-style events synced to the picture.

Usage inside an episode's scenes.py:

    def sfx(track, beats):
        track.whoosh(beats[1].start - 0.2)
        track.zip(beats[0].start + 0.15, beats[0].start + 1.1)
        track.click(beats[2].at("ينقفل"))
"""
import subprocess
import wave
import numpy as np

SR = 44100


def _lp(x, k):
    return np.convolve(x, np.ones(k) / k, "same") if k > 1 else x


def _hp(x, k):
    return x - _lp(x, k)


class Track:
    def __init__(self, duration, seed=5):
        self.T = duration
        self.n = int(SR * duration)
        self.t = np.arange(self.n) / SR
        self.out = np.zeros(self.n)
        self.rng = np.random.default_rng(seed)

    # ------------------------------------------------------------- low level
    def add(self, sig, at, gain=1.0):
        i0 = int(round(at * SR))
        if i0 >= self.n:
            return
        if i0 < 0:
            sig = sig[-i0:]; i0 = 0
        L = min(len(sig), self.n - i0)
        self.out[i0:i0 + L] += gain * sig[:L]

    def noise(self, L):
        return self.rng.normal(0, 1, L)

    # ------------------------------------------------------------- reference sounds
    def zip(self, a, b, amp=0.35, f0=60, f1=140):
        """Zipper rasp (reference). Rate sweeps f0 -> f1 teeth per second."""
        i0, i1 = int(a * SR), int(b * SR); L = i1 - i0
        if L <= 0:
            return
        rate = np.linspace(f0, f1, L)
        ph = np.cumsum(rate) / SR
        env = np.sin(np.pi * np.arange(L) / L)
        sig = amp * env * (np.sign(np.sin(2 * np.pi * ph)) * 0.5 + 0.5) * _lp(self.noise(L), 2)
        self.add(sig, a)

    def whoosh(self, at, dur=0.5, amp=0.12, smooth=8):
        """Soft air whoosh (reference scene-change sound)."""
        L = int(dur * SR); x = np.arange(L) / SR
        self.add(amp * np.sin(np.pi * x / dur) * _lp(self.noise(L), smooth), at)

    def lock(self, at, amp=1.0):
        """Click + low thunk when two parts lock (reference tooth-lock tick)."""
        L = int(0.15 * SR); x = np.arange(L) / SR
        sig = 0.4 * np.exp(-x / 0.02) * np.sin(2 * np.pi * 1200 * x) + 0.3 * np.exp(-x / 0.05) * np.sin(2 * np.pi * 160 * x)
        self.add(amp * sig, at)

    # ------------------------------------------------------------- new sounds
    def click(self, at, amp=0.35, freq=2400, decay=0.008):
        """Tiny sharp plastic/metal click (buttons, latches, pen clicks)."""
        L = int(0.06 * SR); x = np.arange(L) / SR
        sig = np.exp(-x / decay) * (np.sin(2 * np.pi * freq * x) * 0.6 + _hp(self.noise(L), 6) * 0.5)
        self.add(amp * sig, at)

    def clack(self, at, amp=0.4):
        """Heavier mechanical clack (stapler, door bolt)."""
        L = int(0.12 * SR); x = np.arange(L) / SR
        sig = (np.exp(-x / 0.012) * _hp(self.noise(L), 4) * 0.6
               + np.exp(-x / 0.04) * np.sin(2 * np.pi * 220 * x) * 0.5
               + np.exp(-x / 0.015) * np.sin(2 * np.pi * 900 * x) * 0.3)
        self.add(amp * sig, at)

    def thud(self, at, amp=0.45, freq=90):
        L = int(0.25 * SR); x = np.arange(L) / SR
        f = freq * (1 + 0.6 * np.exp(-x / 0.03))
        sig = np.exp(-x / 0.07) * np.sin(2 * np.pi * np.cumsum(f) / SR)
        self.add(amp * sig, at)

    def tick(self, at, amp=0.25):
        """Watch tick."""
        self.click(at, amp, freq=3200, decay=0.004)

    def ticks(self, a, b, rate=6, amp=0.2):
        """Escapement-style ticking from a to b (rate per second)."""
        t = a
        k = 0
        while t < b:
            self.click(t, amp * (1.0 if k % 2 == 0 else 0.75), freq=3200 if k % 2 == 0 else 2700, decay=0.004)
            t += 1 / rate; k += 1

    def ratchet(self, a, b, rate=18, amp=0.22):
        """Rapid pawl clicks (ratchet, winding, nail-clipper lever)."""
        self.ticks(a, b, rate, amp)

    def spring(self, at, amp=0.25, freq=330, dur=0.45):
        """'Boing' of a released spring (decaying wobbly tone, short — not music)."""
        L = int(dur * SR); x = np.arange(L) / SR
        f = freq * (1 + 0.08 * np.sin(2 * np.pi * 9 * x))
        sig = np.exp(-x / (dur / 4)) * np.sin(2 * np.pi * np.cumsum(f) / SR)
        self.add(amp * sig, at)

    def pop(self, at, amp=0.3):
        L = int(0.08 * SR); x = np.arange(L) / SR
        f = 600 * np.exp(-x / 0.02) + 180
        self.add(amp * np.exp(-x / 0.02) * np.sin(2 * np.pi * np.cumsum(f) / SR), at)

    def swish(self, at, dur=0.35, amp=0.15, up=True):
        """Fast swept whoosh (an arm swinging past). Brighter than whoosh()."""
        L = int(dur * SR); x = np.arange(L) / SR
        n = self.noise(L)
        k = np.linspace(14, 3, L) if up else np.linspace(3, 14, L)
        sig = np.zeros(L)
        for i, kk in enumerate((14, 8, 4, 2)):
            part = _lp(n, kk)
            w = np.clip(1 - np.abs(k - kk) / 6, 0, 1)
            sig += part * w
        self.add(amp * np.sin(np.pi * x / dur) ** 2 * sig, at)

    def squeak(self, at, dur=0.3, amp=0.12, f0=900, f1=1300):
        """Rubber-on-glass squeak (wiper blade). Short, rough, never melodic."""
        L = int(dur * SR); x = np.arange(L) / SR
        f = np.linspace(f0, f1, L) * (1 + 0.04 * self.noise(L).cumsum() / np.sqrt(L))
        rough = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 70 * x))
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * rough * np.sin(np.pi * x / dur) ** 0.5
        self.add(amp * sig, at)

    def hum(self, a, b, amp=0.08, freq=110, rough=0.3):
        """Motor/compressor hum (noisy, low). Keep amp low."""
        L = int((b - a) * SR); x = np.arange(L) / SR
        env = np.clip(x / 0.25, 0, 1) * np.clip(((b - a) - x) / 0.25, 0, 1)
        sig = (np.sin(2 * np.pi * freq * x) * 0.5 + np.sign(np.sin(2 * np.pi * freq * 2 * x)) * 0.15
               + _lp(self.noise(L), 20) * rough)
        self.add(amp * env * sig, a)

    def water(self, a, b, amp=0.2):
        """Rushing water (flush, tap)."""
        L = int((b - a) * SR); x = np.arange(L) / SR
        env = np.clip(x / 0.15, 0, 1) * np.clip(((b - a) - x) / 0.6, 0, 1)
        n = self.noise(L)
        bub = np.zeros(L)
        for _ in range(int((b - a) * 25)):
            i = self.rng.integers(0, max(1, L - 2000)); fl = self.rng.uniform(400, 1200); m = 1500
            xx = np.arange(m) / SR
            bub[i:i + m] += np.exp(-xx / 0.01) * np.sin(2 * np.pi * fl * (1 + 2 * xx) * xx)
        self.add(amp * env * (_lp(n, 3) * 0.6 + _lp(n, 12) * 0.5 + bub * 0.3), a)

    def beep(self, at, amp=0.12, freq=1800, dur=0.09):
        """Electronic chirp (key fob, AC remote). Single short blip — not a melody."""
        L = int(dur * SR); x = np.arange(L) / SR
        env = np.clip(x / 0.005, 0, 1) * np.clip((dur - x) / 0.01, 0, 1)
        self.add(amp * env * np.sign(np.sin(2 * np.pi * freq * x)) * 0.5, at)

    def slide(self, a, b, amp=0.08):
        """Friction slide (metal on metal, drawer, bolt)."""
        L = int((b - a) * SR); x = np.arange(L) / SR
        env = np.sin(np.pi * x / (b - a)) ** 0.6
        self.add(amp * env * _hp(_lp(self.noise(L), 3), 30), a)

    def rise(self, a, b, amp=0.08):
        """Soft filtered noise riser leading into a reveal (no pitch)."""
        L = int((b - a) * SR); x = np.arange(L) / SR
        n = self.noise(L)
        sig = _lp(n, 12) * (x / (b - a)) ** 2 + _lp(n, 4) * (x / (b - a)) ** 3 * 0.5
        self.add(amp * sig, a)


    def sea(self, a, b, amp=0.06):
        """Gentle sea ambience: slow swells of low-passed noise (no tone)."""
        L = int((b - a) * SR); x = np.arange(L) / SR
        n = _lp(self.noise(L), 30)
        swell = 0.55 + 0.45 * np.sin(2 * np.pi * x / 5.5) * np.sin(2 * np.pi * x / 13.0 + 1.0)
        env = np.clip(x / 1.5, 0, 1) * np.clip(((b - a) - x) / 1.5, 0, 1)
        self.add(amp * env * swell * n / (np.abs(n).max() or 1), a)

    def underwater(self, a, b, amp=0.05):
        """Muffled underwater room tone."""
        L = int((b - a) * SR); x = np.arange(L) / SR
        n = _lp(_lp(self.noise(L), 60), 60)
        env = np.clip(x / 1.0, 0, 1) * np.clip(((b - a) - x) / 1.0, 0, 1)
        self.add(amp * env * n / (np.abs(n).max() or 1), a)

    def rumble(self, a, b, amp=0.25):
        """Earthquake / heavy machinery rumble."""
        L = int((b - a) * SR); x = np.arange(L) / SR
        n = _lp(self.noise(L), 120)
        env = np.sin(np.pi * x / (b - a)) ** 0.7
        self.add(amp * env * n / (np.abs(n).max() or 1), a)

    def car_pass(self, at, dur=1.6, amp=0.05):
        L = int(dur * SR); x = np.arange(L) / SR
        n = _lp(self.noise(L), 18)
        self.add(amp * np.exp(-((x - dur / 2) / (dur / 5)) ** 2) * n / (np.abs(n).max() or 1), at)

    # ------------------------------------------------------------- output
    def finish(self, fade=1.0, peak=0.85):
        out = self.out * np.clip((self.T - self.t) / fade, 0, 1)
        m = np.abs(out).max()
        if m > 0:
            out = out / max(1, m / peak)
        return out


# ---------------------------------------------------------------- io + mixing
def write_wav(path, x, sr=SR):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def decode_audio(path, sr=SR):
    """Decode any audio file (mp3 from ElevenLabs) to mono float32 via ffmpeg."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def _movavg_trailing(x, k):
    """y[i] = mean(x[i-k+1 .. i]) with zeros before the start (== convolve(x, ones(k)/k, 'full')[:n])."""
    c = np.cumsum(np.concatenate([np.zeros(k), x]))
    return (c[k:] - c[:-k]) / k


def _movavg_same(x, k):
    """== np.convolve(x, ones(k)/k, 'same') in O(n)."""
    full = _movavg_trailing(np.concatenate([x, np.zeros(k)]), k)       # len n + k
    off = (k - 1) // 2
    return full[off:off + len(x)]


def mix(voice, sfx, duration, sfx_gain=0.5, duck=0.45):
    """Voice stays dominant: SFX are scaled to sfx_gain and further ducked by `duck` while the voice
    is speaking (envelope follower, ~60 ms attack / 250 ms release)."""
    n = int(SR * duration)
    v = np.zeros(n); v[:min(n, len(voice))] = voice[:n]
    s = np.zeros(n); s[:min(n, len(sfx))] = sfx[:n]
    # voice envelope
    env = _movavg_same(np.abs(v), int(0.03 * SR))
    env = env / (env.max() or 1)
    gate = np.clip(env / 0.08, 0, 1)
    gate = _movavg_trailing(gate, int(0.25 * SR))          # smooth release tail
    gate = np.clip(gate * 1.5, 0, 1)
    out = v + s * sfx_gain * (1 - duck * gate)
    m = np.abs(out).max()
    if m > 0.98:
        out *= 0.98 / m
    return out
