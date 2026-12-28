"""Small training-only regressors and a portable integer evaluator.

The model predicts a residual around action-wise learned means. No test
calibration, quantization constants, model selection or gradient inputs.
"""
from dataclasses import dataclass
from struct import pack
import numpy as np
from features import PLAN, SCALE, ACTIONS, COUNT

QX = 64
RES = PLAN["residualUnit"]
K = 2*COUNT


def average(y, mask):
    return (y*mask).sum(axis=0) / np.maximum(1, mask.sum(axis=0))


def grouped_means(train_controls, y, mask, eval_controls):
    # Strong rival. Novel pairs back off to action and gesture alone.
    sums, counts = {}, {}
    for (actor, action, gesture, _), row, valid in zip(train_controls, y, mask):
        for key in ((actor, action, gesture), (action, gesture)):
            if key not in sums:
                sums[key] = np.zeros(K)
                counts[key] = np.zeros(K)
            sums[key] += row*valid
            counts[key] += valid
    table = {k: v/np.maximum(1, counts[k]) for k, v in sums.items()}
    return np.stack([table.get((a, b, g), table[b, g]) for a, b, g, _ in eval_controls])


def initialize(rng, width, hidden):
    return [rng.normal(0, np.sqrt(2.0/width), (width, hidden)),
            np.full(hidden, 0.07),
            rng.normal(0, 0.08, (hidden, K)),
            np.zeros(K)]


def fit(inputs, actions, targets, valid, hidden):
    rng = np.random.default_rng(PLAN["seed"])
    x = inputs.astype(np.float64) / QX
    centers = np.array([average(targets[actions == j], valid[actions == j])
                        for j in range(len(ACTIONS))])
    base = np.rint(centers*SCALE).astype("<i2")
    target = (targets - base[actions]/SCALE) / RES
    params = initialize(rng, x.shape[1], hidden)
    w, b, v, c = params
    moms = [np.zeros_like(p) for p in params]
    sq = [np.zeros_like(p) for p in params]
    step = 0
    trace = []
    for epoch in range(PLAN["epochs"]):
        ids = rng.permutation(len(inputs))
        loss, batch = 0.0, PLAN["batch"]
        for j in range(0, len(ids), batch):
            use = ids[j:j+batch]
            xx = x[use]
            z = xx@w + b
            h = np.maximum(0, z)
            error = (h@v+c-target[use]) * valid[use]
            loss += float((error**2).sum())
            delta = error / len(use)
            dz = (delta@v.T)*(z > 0)
            gradients = [xx.T@dz, dz.sum(axis=0), h.T@delta, delta.sum(axis=0)]
            step += 1
            lr = PLAN["learningRate"] * (1 - .90*epoch/PLAN["epochs"])
            alpha = lr*np.sqrt(1-.999**step) / (1-.9**step)
            for p, m, s, g in zip(params, moms, sq, gradients):
                m *= .9
                m += .1*g
                s *= .999
                s += .001*g*g
                p -= alpha*m/(np.sqrt(s)+1e-8)
        if epoch in [0, 9, 24, 49, PLAN["epochs"]-1]:
            trace.append([epoch+1, round(float(RES*np.sqrt(loss/valid.sum())), 6)])
    return (base, w, b, v, c), trace


def float_model(params, x, actions):
    base, w, b, v, c = params
    return base[actions]/SCALE + RES*(np.maximum(0, (x.astype(np.float64)/QX)@w+b)@v+c)


def logscale(weights, low=0, high=14):
    amplitude = np.abs(weights).max(axis=0)
    return np.floor(np.log2(126/np.maximum(1e-12, amplitude))).clip(low, high).astype("i4")


def quantize(values, dtype):
    q = np.rint(values)
    lim = np.iinfo(dtype)
    assert q.min() >= lim.min and q.max() <= lim.max, (q.min(), q.max(), dtype)
    return q.astype(dtype)


def round_shift(x, shift):
    # Arithmetic right shift with ties toward positive infinity in Python and JS.
    limit = 1 << (shift.astype("i4")-1)
    assert (np.abs(x.astype("i8")) + limit).max() < 2**31
    return (x + limit) >> shift


@dataclass
class Tiny:
    offsets: np.ndarray
    w1: np.ndarray
    b1: np.ndarray
    shift1: np.ndarray
    w2: np.ndarray
    b2: np.ndarray
    shift2: np.ndarray

    def infer(self, xq, actions):
        assert xq.dtype == np.int8
        z = xq.astype("i4")@self.w1.astype("i4") + self.b1
        h = round_shift(z, self.shift1).clip(0, 127)
        y = h@self.w2.astype("i4") + self.b2
        return self.offsets[actions].astype("i4") + round_shift(y, self.shift2)

    def encode(self):
        d, h = self.w1.shape
        header = pack("<4s8B", b"P8V1", d, h, K, len(ACTIONS), SCALE, QX,
                      PLAN["strips"] if d > 11 else 0, 0)
        return header + b"".join(t.tobytes() for t in (
            self.offsets, self.w1, self.b1, self.shift1, self.w2, self.b2, self.shift2))


def calibrate(params, train_x):
    base, w, b, v, c = params
    inputs = train_x.astype(np.float64)/QX
    # Calibrate each hidden channel using training examples alone.
    ew = logscale(w)
    eh = np.minimum(ew+5, logscale(np.maximum(0, inputs@w+b), low=0, high=10))
    s1 = 6 + ew - eh
    w1 = quantize(w * np.exp2(ew), "i1")
    b1 = quantize(b * np.exp2(6+ew), "<i4")
    effective = v * (SCALE*RES) / np.exp2(eh)[:, None]
    s2 = logscale(effective, low=1, high=15)
    w2 = quantize(effective * np.exp2(s2), "i1")
    b2 = quantize(c * np.exp2(s2) * (SCALE*RES), "<i4")
    for shift in (s1, s2):
        assert shift.min() >= 1 and shift.max() <= 24
    return Tiny(base, w1, b1, s1.astype("u1"), w2, b2, s2.astype("u1"))
