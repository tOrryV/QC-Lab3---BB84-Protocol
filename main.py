import argparse
import os
from pathlib import Path

import numpy as np

SEED = 2026


def task1():
    from bb84_task1 import protocol_demo, variant_table, key_length_study
    rng = np.random.default_rng(SEED)
    print('\n=== Task 1 ===')
    print('\n1(a) BB84 without Eve')
    protocol_demo(rng)
    print('\n1(b) 12-qubit example of variant 1')
    variant_table(rng)
    print('\n1(c) Qubits for a 256-bit key')
    key_length_study(rng)


def task2():
    from bb84_task2 import attack, cnot_states, plot_attacks
    rng = np.random.default_rng(SEED + 1)
    print('\n=== Task 2 ===')
    print('\n2(a) Intercept-resend, p_eve = 1')
    ir = attack(rng, 'ir')
    print('\n2(b) CNOT attack, p_eve = 1')
    cn = attack(rng, 'cnot')
    print('\n2(c) States after CNOT')
    cnot_states()
    plot_attacks(ir, cn)


def task3():
    from bb84_task3 import variant_noise, sweep
    rng = np.random.default_rng(SEED + 2)
    print('\n=== Task 3 ===')
    print('\n3(a) Noisy channel, variant parameters')
    variant_noise(rng)
    print('\n3(b) QBER and Eve information vs p_eve')
    sweep(rng)


def main():
    parser = argparse.ArgumentParser(description='BB84 laboratory, variant 1')
    parser.add_argument('task', nargs='?', choices=['1', '2', '3', 'all'])
    args = parser.parse_args()
    if args.task is None:
        print('BB84, variant 1\n1. Protocol without Eve\n2. Attacks\n3. Channel noise\nall. All tasks\n0. Exit')
        args.task = input('Select task: ').strip()
        if args.task == '0':
            return
        if args.task not in ('1', '2', '3', 'all'):
            parser.error('Select 1, 2, 3 or all')
    output = Path(__file__).resolve().parent / 'results'
    output.mkdir(exist_ok=True)
    os.chdir(output)
    if args.task in ('1', 'all'):
        task1()
    if args.task in ('2', 'all'):
        task2()
    if args.task in ('3', 'all'):
        task3()
    print(f'\nResults folder: {output}')


if __name__ == '__main__':
    main()
