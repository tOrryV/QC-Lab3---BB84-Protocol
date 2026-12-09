import math
import matplotlib
import numpy as np

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

matplotlib.use('Agg')

B_A = '101100101101'
BASES_A = '+xx+x++x+x+x'
BASES_B = '++x++x++xx++'
DELTA = 0.2
Q_NOISE = 0.02
P_EVE = 0.4
L = 256
QBER_MAX = 0.11

STATES = {(0, 0): '|0>', (1, 0): '|1>', (0, 1): '|+>', (1, 1): '|->'}
BASIS_NAME = {0: '+', 1: 'x'}

_sim = AerSimulator()


def round_circuit(bit, a, b, attack=None, e=0, noise=0):
    if attack == 'cnot':
        qc = QuantumCircuit(2, 2)
    else:
        qc = QuantumCircuit(1, 2 if attack == 'ir' else 1)
    if bit:
        qc.x(0)
    if a:
        qc.h(0)
    if attack == 'ir':
        if e:
            qc.h(0)
        qc.measure(0, 1)
        if e:
            qc.h(0)
    elif attack == 'cnot':
        qc.cx(0, 1)
    if noise:
        qc.x(0)
    if b:
        qc.h(0)
    qc.measure(0, 0)
    if attack == 'cnot':
        qc.measure(1, 1)
    return qc


def run_rounds(bits, a, b, rng, attack=None, intercept=None, e=None, noise=None):
    n = len(bits)
    intercept = np.zeros(n, int) if intercept is None else intercept
    e = np.zeros(n, int) if e is None else e
    noise = np.zeros(n, int) if noise is None else noise
    bob = np.zeros(n, int)
    eve = np.full(n, -1)
    groups = {}
    for i in range(n):
        att = attack if intercept[i] else None
        key = (bits[i], a[i], b[i], att, e[i] if att == 'ir' else 0, noise[i])
        groups.setdefault(key, []).append(i)
    for (bit, ai, bi, att, ei, ni), idx in groups.items():
        qc = transpile(round_circuit(bit, ai, bi, att, ei, ni), _sim)
        seed = int(rng.integers(2 ** 31))
        mem = _sim.run(qc, shots=len(idx), memory=True, seed_simulator=seed).result().get_memory()
        idx = np.array(idx)
        bob[idx] = [int(m[-1]) for m in mem]
        if att is not None:
            eve[idx] = [int(m[-2]) for m in mem]
    return bob, eve


def test_size(n_sifted):
    return math.ceil(DELTA * n_sifted)


def sessions(n_sessions, N, rng, attack=None, p_eve=0.0, q_noise=0.0):
    total = n_sessions * N
    bits = rng.integers(0, 2, total)
    a = rng.integers(0, 2, total)
    b = rng.integers(0, 2, total)
    e = rng.integers(0, 2, total)
    intercept = (rng.random(total) < p_eve).astype(int) if attack else np.zeros(total, int)
    noise = (rng.random(total) < q_noise).astype(int)
    bob, eve = run_rounds(bits, a, b, rng, attack, intercept, e, noise)
    out = []
    for s in range(n_sessions):
        sl = slice(s * N, (s + 1) * N)
        keep = a[sl] == b[sl]
        ka, kb = bits[sl][keep], bob[sl][keep]
        n_s = int(keep.sum())
        t = test_size(n_s)
        test = rng.choice(n_s, t, replace=False)
        err = ka != kb
        row = dict(sifted=n_s, test=t, final=n_s - t, qber_test=float(err[test].mean()), qber=float(err.mean()))
        if attack:
            ev, ab = eve[sl][keep], a[sl][keep]
            hit = intercept[sl][keep] == 1
            guess = np.where(hit, ev, rng.integers(0, 2, n_s))
            known = e[sl][keep] == ab if attack == 'ir' else ab == 0
            row['eve_known'] = float((hit & known).mean())
            row['eve_correct'] = float((guess == ka).mean())
            row['qber_z'] = float(err[ab == 0].mean())
            row['qber_x'] = float(err[ab == 1].mean())
        out.append(row)
    return out


def p_enough(N, n_needed):
    return sum(math.comb(N, k) for k in range(n_needed, N + 1)) / 2 ** N


def n_min():
    s = L
    while s - test_size(s) < L:
        s += 1
    N = 2 * s
    while p_enough(N, s) < 0.99:
        N += 1
    return s, N


def qber_theory(p_eve, q_noise):
    return p_eve / 4 + q_noise / 2 - p_eve * q_noise / 4


def eve_theory(p_eve):
    return 0.5 + p_eve / 4

