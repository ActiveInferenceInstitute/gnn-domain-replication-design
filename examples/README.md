# Inspect a single world

Run `python3.15 examples/trace.py primary` from the root. The default trace uses the stress setting and seed 60000. It starts with the historical report and releases only a purchased audit and the chosen report, subject to the funding deadline.

In [the sequential implementation](../studies/primary/sequential.py), `observe(world, p)` constructs the initial public view. The evaluator calls `play(world, p, arm)` separately for each arm. Each invocation of `decide` receives an independent copy of the public history so far. The first choice uses only the historical report. An audit must leave time for a report. If purchased, its result can change the source choice. A stop incurs no report fee and reveals no report. The evaluator retains the effect and shock.

The `primary-trace/v2` output includes each arm's observation, decision, score and recovery. Each arm's `inputs` is the SHA-256 digest of its own canonical observation transcript. Its `action` digest uses the original decision encoding. Keep the simulator seed and evaluator outputs outside the policy interface.

## Replay the original ledgers

Use `python3.15 examples/trace.py primary --historical` or `python3.15 examples/trace.py second` to compare the original stress row with the corresponding ledger. The frozen primary observation includes both potential reports and the overlap audit. Its single shared input hash has a different meaning from the sequential hashes.

The sequential trace is a diagnostic on an existing synthetic world. Registered and native replays still use the frozen implementation. A new prospective result requires a separate dated protocol and draw.
