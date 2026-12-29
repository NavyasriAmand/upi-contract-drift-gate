"""Run all 3 deterministic UPI contract drift experiments."""

from __future__ import annotations

from experiments.exp1_smoke_vs_contract_gate import run_experiment as run_exp1
from experiments.exp2_expand_contract_blast_radius import run_experiment as run_exp2
from experiments.exp3_release_train_escape_rate import run_experiment as run_exp3


def main() -> None:
    run_exp1()
    run_exp2()
    run_exp3()
    print("Completed all 3 UPI contract drift experiments.")


if __name__ == "__main__":
    main()
