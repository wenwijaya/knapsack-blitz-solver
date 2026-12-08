# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wenwijaya/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wenwijaya/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only), built for the make.fun bounty "0/1 Knapsack Blitz: Fastest Solver Wins". It reads a batch of cases from `/input/<id>.in` and writes one maximum-value line per case to `/output/<id>.out`. Per case it drops items that can never help, answers the total value at once when everything fits, and otherwise picks the cheapest exact method by estimated cost: a SWAR-packed capacity DP (a whole DP row in one Python int, lane-wise max via the guard-bit trick), a SWAR-packed value DP (min weight per value, 64-bit lanes), or meet-in-the-middle for small n with huge capacity and total value.

## Run it

```sh
python3 main.py
```

It reads the batch from `MAKEFUN_INPUT_DIR` (default `/input`) and writes answers to `MAKEFUN_OUTPUT_DIR` (default `/output`); set both to local directories to test it outside the grader.

---

<sub>Entered on [make.fun](https://make.fun/?ref=de3tegw5&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
