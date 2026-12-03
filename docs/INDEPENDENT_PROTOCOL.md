# Independent recomputation protocol

You are given a mathematical statement and a target range. Recompute the numbers from scratch in Go, using only the Go standard library (`math/big` for large integers). Your program is the second, independent implementation: it must share no code, no data files and no libraries with the rest of this repository.

Rules:
- Work only in `independent/claim_NN/`. Do not read anything under `hunter/`, `areas/`, `verify/`, `debunk/` or `evidence/`. Do not run git.
- Implement from the definitions in the statement. Where the statement allows more than one way to compute the numbers, prefer the most direct and naive one that reaches the range (brute-force enumeration over clever formulas): the point is to be different from, and simpler than, a first implementation that probably used the clever route.
- Exact arithmetic only. No floating point.
- `go run .` in your folder must print one JSON object to stdout and nothing else: `{"claim": NN, "data": { ... }}` where `data` has exactly the keys and shapes given in your brief, with every integer written as a decimal string.
- Include `go.mod` (module name `claimNN`, no dependencies) and a short `NOTES.md`: what you computed, by what method, the runtime, and any place where the statement was ambiguous and how you resolved it. If your numbers contradict the statement, do not adjust anything: report it.
- Sanity-check your generator on the smallest cases by hand reasoning, and say so in NOTES.md.
