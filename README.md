# BB84 Quantum Key Distribution

Laboratory work #3 for the course *Quantum Computing and Quantum Cryptography*, implemented in Qiskit.

Variant **1**:

| Parameter | Value |
|---|---|
| Alice's bits b_A | `101100101101` |
| Alice's bases β_A | `+ x x + x + + x + x + x` |
| Bob's bases β_B | `+ + x + + x + + x x + +` |
| test fraction δ | 0.2 |
| channel noise q_noise | 0.02 |
| interception probability p_eve | 0.4 |

## Model

Each transmission is a separate quantum circuit:
- one qubit without an eavesdropper;
- one qubit with a mid-circuit measurement for the intercept-resend attack;
- two qubits for the CNOT attack.

Rounds with the same parameters (bit, bases, attack, noise) are executed together as shots of one circuit with `memory=True`, so every round still gets its own measurement result while thousands of sessions run in seconds.

Channel noise applies an X gate with probability q_noise.

## Requirements

- Python 3.10+
- qiskit ≥ 1.3, qiskit-aer, numpy, matplotlib

```bash
pip install -r requirements.txt
```

## Usage

```bash
python3 main.py            # interactive menu
python3 main.py 1          # Task 1: protocol, 12-qubit example, number of qubits for L = 256
python3 main.py 2          # Task 2: intercept-resend and CNOT attacks
python3 main.py 3          # Task 3: noisy channel, QBER(p_eve)
python3 main.py all
python3 main.py 1 | tee results/task1_log.txt   # keep the console log for the report
```

## Output files (`results/`)

| File | Content |
|---|---|
| `t1_key_length.png` | final key length over 1000 sessions |
| `t2_attacks.png` | QBER per basis and Eve's information for both attacks |
| `t3_qber_peve.png` | QBER and Eve's information versus p_eve with theory and the 11 % threshold |

## Project structure

| File | Content |
|---|---|
| `main.py` | menu and command-line interface |
| `bb84_core.py` | variant parameters, round circuits, channel simulation, sifting and QBER estimation, theory formulas |
| `bb84_task1.py` | protocol without Eve, 12-qubit table, minimal N for a 256-bit key |
| `bb84_task2.py` | intercept-resend and CNOT attacks, state decomposition after CNOT |
| `bb84_task3.py` | noisy channel and the QBER(p_eve) sweep |

## Library vs. own code

The circuit primitives and the simulator come from Qiskit and Qiskit Aer:
- `QuantumCircuit`, gates;
- `Statevector`, `partial_trace`;
- `transpile`, `AerSimulator`.

Own code:
- the protocol logic (state preparation, sifting, test sample, QBER);
- the attack and noise models;
- the computation of the minimal N;
- the experiments and plots.
