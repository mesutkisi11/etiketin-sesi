const SR = 44100;
const N = 65536;
const F0 = 600;
const BAND = 0.06;
const FMAX = 8000;
const RMS = 0.025;

function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = (2 * Math.PI) / len;
    const wr = Math.cos(ang);
    const wi = Math.sin(ang);
    for (let i = 0; i < n; i += len) {
      let cr = 1;
      let ci = 0;
      for (let k = 0; k < len / 2; k++) {
        const a = i + k;
        const b = a + len / 2;
        const tr = re[b] * cr - im[b] * ci;
        const ti = re[b] * ci + im[b] * cr;
        re[b] = re[a] - tr;
        im[b] = im[a] - ti;
        re[a] += tr;
        im[a] += ti;
        [cr, ci] = [cr * wr - ci * wi, cr * wi + ci * wr];
      }
    }
  }
}

function realSignal(phases) {
  const re = new Float64Array(N);
  const im = new Float64Array(N);
  phases.forEach((ph, k) => {
    if (k === 0) return;
    re[k] = Math.cos(ph);
    im[k] = Math.sin(ph);
    re[N - k] = re[k];
    im[N - k] = -im[k];
  });
  fft(re, im);
  return re.subarray(0, SR);
}

function shape(x) {
  const ramp = Math.round(0.02 * SR);
  const rms = Math.sqrt(x.reduce((s, v) => s + v * v, 0) / x.length);
  return Float32Array.from(x, (v, i) => {
    const edge = Math.min(i, x.length - 1 - i);
    const w = edge < ramp ? 0.5 - 0.5 * Math.cos((Math.PI * edge) / ramp) : 1;
    return (v / rms) * RMS * w;
  });
}

function interval(huggins) {
  const kmax = Math.floor((FMAX / SR) * N);
  const phases = Array.from({ length: kmax + 1 }, () => Math.random() * 2 * Math.PI);
  const left = shape(realSignal(phases));
  if (!huggins) return [left, left];
  const flipped = phases.map((ph, k) => {
    const f = (k * SR) / N;
    return Math.abs(f - F0) <= F0 * BAND ? ph + Math.PI : ph;
  });
  return [left, shape(realSignal(flipped))];
}

function wav(left, right) {
  const n = left.length;
  const buf = new ArrayBuffer(44 + n * 4);
  const v = new DataView(buf);
  const str = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  str(0, "RIFF");
  v.setUint32(4, 36 + n * 4, true);
  str(8, "WAVEfmt ");
  v.setUint32(16, 16, true);
  v.setUint16(20, 1, true);
  v.setUint16(22, 2, true);
  v.setUint32(24, SR, true);
  v.setUint32(28, SR * 4, true);
  v.setUint16(32, 4, true);
  v.setUint16(34, 16, true);
  str(36, "data");
  v.setUint32(40, n * 4, true);
  for (let i = 0; i < n; i++) {
    v.setInt16(44 + i * 4, Math.max(-1, Math.min(1, left[i])) * 32767, true);
    v.setInt16(46 + i * 4, Math.max(-1, Math.min(1, right[i])) * 32767, true);
  }
  return new Blob([buf], { type: "audio/wav" });
}

export function hugginsDenemesi(hedef) {
  const gap = new Float32Array(Math.round(0.5 * SR));
  const parts = [0, 1, 2].map((i) => interval(i === hedef));
  const join = (ch) => {
    const out = new Float32Array(parts.length * SR + (parts.length - 1) * gap.length);
    parts.forEach((p, i) => out.set(p[ch], i * (SR + gap.length)));
    return out;
  };
  return URL.createObjectURL(wav(join(0), join(1)));
}
