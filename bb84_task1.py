import numpy as np
from matplotlib.figure import Figure

from bb84_core import (B_A, BASES_A, BASES_B, DELTA, L, STATES, BASIS_NAME, run_rounds,
                       sessions, test_size, n_min, p_enough)


def protocol_demo(rng):
    s = sessions(1, 1000, rng)[0]
    print(f'N = 1000 qubits: sifted {s["sifted"]} bits, test {s["test"]} bits, '
          f'QBER = {s["qber_test"]:.3f}, final key {s["final"]} bits')


def variant_table(rng):
    bits = np.array([int(c) for c in B_A])
    a = np.array([int(c == 'x') for c in BASES_A])
    b = np.array([int(c == 'x') for c in BASES_B])
    bob, _ = run_rounds(bits, a, b, rng)
    match = a == b
    print(f'{"i":>2s} {"bit A":>5s} {"basis A":>7s} {"state":>5s} {"basis B":>7s} {"bit B":>5s} {"match":>5s}')
    for i in range(len(bits)):
        print(f'{i + 1:2d} {bits[i]:5d} {BASIS_NAME[a[i]]:>7s} {STATES[(bits[i], a[i])]:>5s} '
              f'{BASIS_NAME[b[i]]:>7s} {bob[i]:5d} {"yes" if match[i] else "no":>5s}')
    key_a = ''.join(map(str, bits[match]))
    key_b = ''.join(map(str, bob[match]))
    t = test_size(len(key_a))
    test = sorted(int(j) for j in rng.choice(len(key_a), t, replace=False))
    errors = sum(key_a[j] != key_b[j] for j in test)
    final = ''.join(key_a[j] for j in range(len(key_a)) if j not in test)
    print(f'sifted key: Alice {key_a}, Bob {key_b}')
    print(f'test bits {", ".join(str(j + 1) for j in test)}: QBER = {errors}/{t}')
    print(f'final key: {final}')


def key_length_study(rng, n_sessions=1000):
    s_needed, N = n_min()
    print(f'sifted bits needed: {s_needed} ({test_size(s_needed)} for the test, {L} for the key)')
    print(f'N_min = {N}, theory P(key >= {L}) = {p_enough(N, s_needed):.3f}')
    finals = [r['final'] for r in sessions(n_sessions, N, rng)]
    ok = sum(f >= L for f in finals)
    p = ok / n_sessions
    print(f'experiment: {ok} of {n_sessions} sessions with key >= {L} bits '
          f'(P = {p:.3f} +- {(p * (1 - p) / n_sessions) ** 0.5:.3f})')

    fig = Figure(figsize=(7, 4))
    ax = fig.add_subplot(1, 1, 1)
    bins = np.arange(min(finals) - 0.5, max(finals) + 2.5, 2)
    ax.hist(finals, bins=bins, label=f'N = {N}')
    ax.axvline(L, color='red', ls='--', label=f'L = {L}')
    ax.set_xlabel('final key length, bits')
    ax.set_ylabel('sessions')
    ax.set_title(f'Final key length over {n_sessions} sessions, N = {N}, delta = {DELTA}')
    ax.legend()
    fig.tight_layout()
    fig.savefig('t1_key_length.png', dpi=150)
