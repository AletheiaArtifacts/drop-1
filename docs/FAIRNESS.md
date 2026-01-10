# Fairness & Anti-Cherrypick Rules (Internal)

1) Use a public benchmark source (QASMBench) and record the exact commit/tag.
2) Default subset: small + medium.
3) Report results as:
   - per-circuit table
   - median and mean deltas across the suite
4) Use two baselines:
   - "Typical" (opt=1) and "Best preset" (opt=3)
5) If any circuit is excluded, document:
   - exact reason
   - objective threshold (e.g., >N gates)
   - list of excluded items
6) No narrative inflation:
   - only claim what the table supports.
