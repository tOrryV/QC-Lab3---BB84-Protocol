import numpy as np
from matplotlib.figure import Figure
from qiskit import QuantumCircuit
from qiskit.circuit.library import HGate
from qiskit.quantum_info import Statevector, partial_trace

from bb84_core import STATES, sessions


def summary(res):
    keys = ('qber', 'qber_z', 'qber_x', 'eve_known', 'eve_correct')
    return {k: float(np.mean([r[k] for r in res])) for k in keys}


def print_summary(m):
    print(f'QBER: total {m["qber"]:.3f}, basis + {m["qber_z"]:.3f}, basis x {m["qber_x"]:.3f}')
    print(f'Eve: knows {m["eve_known"]:.3f} of key bits exactly, guesses {m["eve_correct"]:.3f} correctly')


def attack(rng, kind, n_sessions=100, N=1000):
    m = summary(sessions(n_sessions, N, rng, attack=kind, p_eve=1.0))
    print_summary(m)
    return m


def ket(sv):
    terms = []
    for idx, amp in enumerate(sv.data):
        if abs(amp) > 1e-9:
            terms.append(f'{amp.real:+.3f}|{idx & 1}{idx >> 1}>')
    return ' '.join(terms)


def cnot_states():
    print('input -> state after CNOT |Alice Eve>')
    for (bit, a), name in STATES.items():
        qc = QuantumCircuit(2)
        if bit:
            qc.x(0)
        if a:
            qc.h(0)
        qc.cx(0, 1)
        sv = Statevector(qc)
        rho_bob = partial_trace(sv, [1])
        if a:
            rho_bob = rho_bob.evolve(HGate())
        p_bob = rho_bob.probabilities()[bit]
        p_eve = sv.probabilities([1])[bit]
        print(f'{name}|0> -> {ket(sv):26s} Bob correct {p_bob:.2f}, Eve correct {p_eve:.2f}')


def plot_attacks(ir, cn):
    fig = Figure(figsize=(7, 4))
    ax = fig.add_subplot(1, 1, 1)
    labels = ['QBER basis +', 'QBER basis x', 'QBER total', 'Eve guesses']
    keys = ['qber_z', 'qber_x', 'qber', 'eve_correct']
    x = np.arange(len(keys))
    ax.bar(x - 0.2, [ir[k] for k in keys], 0.4, label='intercept-resend')
    ax.bar(x + 0.2, [cn[k] for k in keys], 0.4, label='CNOT attack')
    for v in (0.25, 0.5, 0.75):
        ax.axhline(v, color='gray', lw=0.5, ls=':')
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1)
    ax.set_title('Attacks with p_eve = 1')
    ax.legend()
    fig.tight_layout()
    fig.savefig('t2_attacks.png', dpi=150)
