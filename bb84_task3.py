import numpy as np
from matplotlib.figure import Figure

from bb84_core import Q_NOISE, P_EVE, QBER_MAX, sessions, n_min, qber_theory, eve_theory

P_GRID = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)


def stats(res):
    qt = np.array([r['qber_test'] for r in res])
    return dict(qber=float(np.mean([r['qber'] for r in res])), qber_test=float(qt.mean()),
                qber_std=float(qt.std()), abort=float(np.mean(qt > QBER_MAX)),
                eve=float(np.mean([r['eve_correct'] for r in res])))


def variant_noise(rng, n_sessions=1000):
    _, N = n_min()
    m = stats(sessions(n_sessions, N, rng, attack='ir', p_eve=P_EVE, q_noise=Q_NOISE))
    print(f'q_noise = {Q_NOISE}, p_eve = {P_EVE}, N = {N}')
    print(f'QBER = {m["qber"]:.4f}, theory {qber_theory(P_EVE, Q_NOISE):.4f}')
    print(f'Eve guesses {m["eve"]:.3f} of key bits, theory {eve_theory(P_EVE):.3f}')
    print(f'sessions aborted (QBER > {QBER_MAX:.0%}): {round(m["abort"] * n_sessions)} of {n_sessions}')


def sweep(rng, n_sessions=500):
    _, N = n_min()
    rows = []
    print(f'{"p_eve":>5s} {"QBER":>7s} {"QBER th":>7s} {"aborted":>8s} {"Eve":>6s} {"Eve th":>6s}')
    for p in P_GRID:
        m = stats(sessions(n_sessions, N, rng, attack='ir', p_eve=p, q_noise=Q_NOISE))
        rows.append((p, m))
        print(f'{p:5.1f} {m["qber"]:7.4f} {qber_theory(p, Q_NOISE):7.4f} {m["abort"]:8.3f} '
              f'{m["eve"]:6.3f} {eve_theory(p):6.3f}')
    p_star = (QBER_MAX - Q_NOISE / 2) / (0.25 - Q_NOISE / 4)
    print(f'theory: QBER = {QBER_MAX:.0%} at p_eve = {p_star:.3f}')

    fig = Figure(figsize=(11, 4))
    ax1, ax2 = fig.add_subplot(1, 2, 1), fig.add_subplot(1, 2, 2)
    pp = np.linspace(0, 1, 101)
    ps = [p for p, _ in rows]
    ax1.plot(pp, qber_theory(pp, Q_NOISE), 'k-', lw=1, label='theory')
    ax1.errorbar(ps, [m['qber_test'] for _, m in rows], yerr=[m['qber_std'] for _, m in rows],
                 fmt='o', capsize=3, label='test sample (mean ± std)')
    ax1.axhline(QBER_MAX, color='red', ls='--', label=f'QBER_max = {QBER_MAX:.0%}')
    ax1.axvline(p_star, color='red', ls=':', lw=1)
    ax1.set_xlabel('p_eve')
    ax1.set_ylabel('QBER')
    ax1.set_title(f'QBER(p_eve), q_noise = {Q_NOISE}, N = {N}')
    ax2.plot(pp, eve_theory(pp), 'k-', lw=1, label='theory 1/2 + p/4')
    ax2.plot(ps, [m['eve'] for _, m in rows], 's', label='experiment')
    ax2.set_xlabel('p_eve')
    ax2.set_ylabel('fraction of key bits guessed by Eve')
    ax2.set_title('Eve information')
    for ax in (ax1, ax2):
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig('t3_qber_peve.png', dpi=150)
