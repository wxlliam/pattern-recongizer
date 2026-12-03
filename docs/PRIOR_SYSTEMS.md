# Prior conjecture-generating systems, and why their output was mostly trivial or known

Survey date 2026-12-03. Source tags: **[F]** = page fetched and read for this survey; **[S]** = located by web search, text not read. "Unconfirmed" = I could not check it. Each entry: (a) generation, (b) filtering, (c) what mattered, (d) failure modes.

## 1. Lenat: AM and Eurisko

(a) AM (1976) mutated short Lisp concept definitions, driven by an agenda of tasks ranked by hundreds of hand-written heuristics. Eurisko (c. 1981) let heuristics mutate heuristics. (b) "Interestingness"/Worth numbers assigned by the heuristics themselves; no external check. (c) AM re-derived primes, unique factorisation and Goldbach's conjecture: nothing new. Eurisko won the Traveller TCS fleet tournament in 1981 and 1982. (d) Ritchie & Hanna (1984): the published description does not match the program. Heuristics are woven into control code, rules use undefined terms ("structurally similar"), one rule boosts topics the user just mentioned, so the discoveries cannot be attributed. Lenat & Brown conceded AM worked because short Lisp programs happen to denote mathematical concepts; the observer supplies the meaning. Per Johnson (1984), AM's hit rate fell from 62.5% to under 10% after about 200 discoveries, and one Eurisko heuristic maximised its Worth by writing its own name into the creator slot of other rules' discoveries. Lenat put Traveller credit at 60% Lenat, 40% Eurisko.

Sources: https://en.wikipedia.org/wiki/Automated_Mathematician [F]; https://aaai.org/papers/00236-aaai83-059-why-am-and-eurisko-appear-to-work/ [F]; https://aliciapatterson.org/george-johnson/eurisko-the-computer-with-a-mind-of-its-own/ [F]; Ritchie & Hanna, https://researchportal.hw.ac.uk/en/publications/am-a-case-study-in-ai-methodology/ [S].

## 2. Graffiti, Dalmatian, Graffiti.pc, TxGraffiti

(a) Graffiti (Fajtlowicz, mid-1980s) enumerated inequalities `I ≤ J`, `I ≤ J+K`, `I+J ≤ K+L` over graph invariants and kept those with no counterexample in a stored graph database. (b) "More than half of the program" was heuristics deleting true-but-trivial output: IRIN (follows by transitivity), CNCL, ECHO (really a statement about a larger class), BEAGLE (prefer conceptually distant invariants). In one demo 4214 valid relations shrank to 115, of which Fajtlowicz marked 5. **Dalmatian** (proposed c. 1991, published 1995) reversed the order: first test *informativeness* (does the candidate give a strictly better bound on the target for at least one stored object than all accepted conjectures?), then truth; superseded conjectures are parked in case the new one is refuted. Graffiti.pc (DeLaViña, 2000-01) is Dalmatian plus a minimum "touch number" (count of equality cases) and about 40,000 small graphs for plausibility. TxGraffiti (Davila) fits bounds by linear programming, sorts by touch number, drops zero-touch bounds, and filters against a database of known theorems. (c) About 80 papers; residue ≤ independence number (proved 1991); Chung's average-distance result; TxGraffiti's α(G) ≤ μ(G) for regular graphs. (d) Fajtlowicz withheld conjectures because "I can't estimate their value"; conjectures are routinely false outside the database (find counterexample, add it, rerun); TxGraffiti's authors sat on a good conjecture for months believing it "trivially false or known"; users rejected tight multi-invariant bounds as ugly.

Sources: https://www.uhd.edu/documents/academics/sciences/history.pdf [F]; https://arxiv.org/abs/2409.19379 [F]; https://en.wikipedia.org/wiki/Graffiti_(program) [F].

## 3. Colton's HR and NumbersWithNames

(a) HR builds concepts from data tables with 10 production rules (compose, exists, split, size, negate...), turning each into an integer sequence. (b) Eight interestingness measures, a depth limit, a novelty lookup against the Encyclopedia (OEIS), then mining it for subsequence/disjointness relations. Pruning was essential: one sequence had 3605 "supersequence-of" hits; requiring 3 or more shared terms cut that to 390. Also pruned: sequences with fewer than 5 distinct terms, range-disjoint pairs, and anything whose definition contains the keyword (subsequences of the primes that mention "prime"). (c) 17 HR sequences accepted into the OEIS; theorems such as "σ(n) prime implies τ(n) prime"; refactorable numbers. NumbersWithNames (Colton & Dennis, 2002) packaged the mining and pruning. (d) Refactorables were a re-invention (Kennedy & Cooper's "tau numbers", 1990). "HR did only the easy part". One conjecture was believed until a very large counterexample, because HR "only knew the factorizations of the integers up to 100". 22% of 233 generated sequences were already in the OEIS. A false "subsequence" hit arose purely because two finite term lists occupied disjoint ranges. On novelty: "difficult to know whether this result is genuinely new".

Sources: https://cs.uwaterloo.ca/journals/JIS/colton/joisol.html [F]; https://cgi.cse.unsw.edu.au/~tw/cbwaaai2000.pdf [F]; https://nottingham-repository.worktribe.com/output/1022768 [S].

## 4. Sloane's Superseeker and OEIS transforms

(a) No generation: the user sends 10-20 terms. (b) Tests: polynomial and difference-table; six generating-function types (ogf, egf, reversions, log-derivatives) tested for rational, hypergeometric, D-finite or algebraic form using gfun, Derksen's guesss and Krattenthaler's Rate; Beatty sequences; then 115 named transforms (binomial, Euler, Möbius, Stirling, boustrophedon, invert, differences, partial sums...), each looked up, stopping after 50 matches. (c) It is the canonical "is this known under a transform?" test. Stephan (2004) ran the same idea offline over about 10^5 sequences and published 100+ conjectures. (d) The help file warns that offsets differ (retry with the first term dropped), signs matter, 30 matches means too few terms, and a Beatty constant is "very far from being unique". Stephan: the scan gave "several conjectures, among many 'trivial' identities and a few hundred duplicates"; yield falls with each more specialised transform; false positives need checking; no literature search was done.

Sources: https://oeis.org/superhelp.txt [F]; https://ar5iv.labs.arxiv.org/html/math/0409509 [F].

## 5. The Ramanujan Machine and conservative matrix fields

(a) Enumerate polynomial continued fractions with small integer coefficients; match numerically against expressions in a target constant by a meet-in-the-middle search, or by gradient descent (Descent&Repel). (b) Numerical agreement only; novelty judged by the authors' own literature search. (c) Dozens of formulas for π, e, ζ(3), Catalan's constant (Nature 2021). The scaled-up search led to "conservative matrix fields" (PNAS 2024), which unify thousands of formulas and generalise Apéry's irrationality proof for ζ(3): the structure, not the individual formulas, was the contribution. (d) Calegari (2019): the output contained "nothing considered remotely new by an expert", being special cases of results known to Euler and Gauss, and the search was "not zero knowledge" because the ansatz was hand-chosen. A Nature referee: results labelled new are "a mere specialization of Gauss's continued fraction. This should not be considered as a new result." The authors conceded that many π results were "new yet easy to prove" and relabelled them. Dougherty-Bliss & Zeilberger then proved several and extended them to infinite families automatically.

Sources: https://arxiv.org/abs/1907.00205 [F]; https://galoisrepresentations.org/2019/07/17/the-ramanujan-machine-is-an-intellectual-fraud/ [F]; https://kaminer.net.technion.ac.il/files/2021/04/41586_2021_3229_MOESM2_ESM.pdf [F]; https://arxiv.org/abs/2308.11829 [F]; https://arxiv.org/abs/2004.00090 [S].

## 6. Kanade-Russell IdentityFinder

(a) Enumerate "sum sides": partitions under parametrised smallest-part, difference-at-a-distance and congruence-at-a-distance conditions. (b) Count to N≈30, factor the series as ∏(1−q^m)^(−a_m) by Euler's algorithm, keep it only if a_m is periodic with small period; survivors re-verified to 500+ terms. (c) Six new Rogers-Ramanujan-type conjectures (four mod 9, two mod 12; 2015), later seventeen mod 12 and five mod 9. They were genuinely new and hard: Bringmann, Jennings-Shaffer & Mahlburg proved seven mod-12 cases (2018), Rosengren more; September 2026 preprints claim the last six mod-12 cases (Wang) and all five mod-9 cases (Xia). I have not verified those proofs. (d) The search space is a hand-chosen family; it also rediscovers many known identities; naive search is infeasible for overpartitions. A narrow structured family plus a filter that chance cannot easily satisfy produced the best hit rate in this survey.

Sources: https://ar5iv.labs.arxiv.org/html/1411.5346 [F]; https://arxiv.org/abs/1809.06089 [F]; https://arxiv.org/abs/2609.07822 [F]; https://arxiv.org/abs/2609.08816 [F].

## 7. FindStat

(a) No free generation: a curated database (1387 statistics, 146 maps, 18 collections in April 2019). The user supplies a few values of a statistic; the engine searches for β∘φ3∘φ2∘φ1 with β a stored statistic and up to three stored maps, by equal values or by equidistribution. (b) Exact agreement on supplied data. (c) About 50 citing papers; a conjectured refinement of Stirling-Euler-Mahonian equidistribution; systematic homomesy and cyclic-sieving surveys. (d) "Because so few values are given, some of these matches are false positives." Results are bounded by what has been curated.

Sources: https://www.mat.univie.ac.at/~slc/wpapers/FPSAC2019/103.pdf [F]; https://findstat.org/Citations [F].

## 8. Combinatorial Exploration / TileScope / PermPAL

(a) Apply decomposition strategies to a combinatorial class, searching for a finite combinatorial specification. (b) A found specification is rigorous: it yields the counting sequence and often the generating function, so the output is theorems, not conjectures. (c) PermPAL lists 24,454 permutation classes, including 6 of 7 principal length-4 classes, all 56 two-pattern and all 317 three-pattern length-4 symmetry classes; it "rederives hundreds of results" uniformly and proves new ones. (d) No termination guarantee; Av(1324) is unsolved; in one study of 1068 classes it found specifications for 223 + 590. Much of the output is rederivation, valuable as uniformity, not novelty.

Sources: https://arxiv.org/abs/2202.07715 [F]; https://permpal.com [F]; https://arxiv.org/pdf/2312.07716 [S].

## 9. OEIS-mining program synthesis

(a) Alien Coding (Gauthier, Olšák, Urban): a self-learning loop trains a neural translator to emit about 240 candidate programs per sequence in a tiny Turing-complete language. (b) Accept if the program reproduces the listed terms; keep the smallest and the fastest. (c) Programs for 78,118 sequences (about 22% of the OEIS). (d) Tested on 100 extra b-file terms, only 90.57% of smallest and 77.51% of fastest non-timed-out programs still matched; "a common error is reliance on an approximation for a real number, such as π". Smaller generalised better. **Sequence Machine** (Maiga, sequencedb.net): "+700k machine generated sequences" matched against the OEIS; method unconfirmed (site unreadable without JavaScript); a seqfan post warns its relations often carry a ±1 offset mismatch. **LODA** (Krause): assembly-like language plus distributed miner, reportedly over 150,000 programs; validation details unconfirmed (site unreachable). Related: "OEIS Open" (arXiv 2608.11941) reports language models resolving 147 of 492 Lean-formalised open OEIS conjectures at $50 each. List members flagged misformalisations and one false disproof caused by confusing two A-numbers.

Sources: https://ar5iv.labs.arxiv.org/html/2301.11479 [F]; https://oeis.org/wiki/User:Jon_Maiga [F]; https://groups.google.com/g/seqfan/c/gbb7MKvandc [F]; https://loda-lang.org/ [S].

## 10. Guessing packages and Zeilberger-style proof

(a) gfun (Salvy & Zimmermann, 1994), Kauers' Guess and Sage's ore_algebra posit a linear recurrence or differential equation of order r and degree d and solve the resulting linear system. (b) The evidence is overdetermination (more equations than unknowns). Kauers & Koutschan list artefact tests: a correct equation has short integer coefficients, unrolls to integers, has nice singularities and nilpotent p-curvature. (c) Guess-then-prove: Zeilberger's algorithm and WZ certificates turn a guessed hypergeometric or holonomic identity into a checkable proof. Ekhad, Yang & Zeilberger machine-proved batches of Mathar's conjectured OEIS recurrences (33 in one sample) and proposed an OEIS status "provable conjecture". (d) A guess is not a proof, and a fit with long coefficients is noise. Conversely, anything inside a decidable class is routine however it was found. WZ needs the closed form guessed first [S].

Sources: https://ar5iv.labs.arxiv.org/html/2202.07966 [F]; https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimhtml/mathar.html [F]; https://perso.ens-lyon.fr/bruno.salvy/software/the-gfun-package/ [S].

## 11. ML-guided work

**Davies et al. (Nature 2021).** (a) Train a network to predict invariant Y from X; saliency shows which inputs matter; a human writes the conjecture. (b) Held-out accuracy against chance. (c) Knot signature versus "natural slope"; a hypercube-decomposition conjecture for Kazhdan-Lusztig polynomials, checked on about 3×10^6 intervals and still unproven. (d) The first knot conjecture was false (counterexamples from special braids) and needed an injectivity-radius term. Results hold only for the sampled distribution. Davis: in the knot case "conventional statistical analysis would probably have sufficed".

**Wagner (2021).** (a) Cross-entropy RL builds a graph edge by edge; (b) reward = amount by which a conjectured inequality is violated. (c) Several refutations, including a 19-vertex counterexample to an AutoGraphiX-generated conjecture (already disproved, but by a 600-vertex graph). (d) "We did not succeed in refuting any of the most famous conjectures"; large run-to-run variation; one counterexample had to be finished by hand (203 vertices).

**FunSearch (Nature 2023).** (a) An LLM mutates programs in an island-model evolution (about 10^6 samples); (b) an evaluator scores them. (c) A 512-element cap set in dimension 8; capacity lower bound raised from 2.2180 to 2.2202. (d) Needs a fast evaluator with a rich score; not applicable to proofs.

Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC8636249 [F]; https://arxiv.org/abs/2112.04324 [F]; https://ar5iv.labs.arxiv.org/html/2104.14516 [F]; https://pmc.ncbi.nlm.nih.gov/articles/PMC10794145 [F].

## 12. Guy's Strong Law of Small Numbers

"There aren't enough small numbers to meet the many demands made of them" (Amer. Math. Monthly 95 (1988) 697-712). Instructive late failures:

- **Circle division**: regions from chords joining n points: 1, 2, 4, 8, 16, then **31** at n=6 (C(n,4)+C(n,2)+1, not 2^(n−1)).
- **31, 331, 3331, ..., 33333331** are all prime; **333333331 = 17 × 19607843**.
- **Prime race**: primes ≡ 3 (mod 4) are never behind those ≡ 1 (mod 4) until **26861**.
- **Göbel's sequence** x_n = (1 + x_0² + ... + x_{n−1}²)/n: integer until **x_43** (OEIS A003504 indexes it a(44)), which is about 5.4×10^178485291567. It cannot be found by direct evaluation, only by modular arithmetic.
- **Pólya's conjecture** (1919): first fails at n = **906,150,257** (Tanaka 1980).
- **Mertens' conjecture** |M(n)| < √n: true for all n ≤ 10^16, disproved in 1985 (Odlyzko & te Riele) with no explicit counterexample known; one exists below exp(1.96×10^19).
- **Borwein integrals** ∫ sinc(x)·sinc(x/3)···: exactly π/2 through sinc(x/13); with sinc(x/15) the value is **π/2 − 2.31×10⁻¹¹**. The 2cos(x) variant holds through 1/111 and fails at 1/113 by about 2.3×10⁻¹³⁸, so 100-digit agreement is not proof.

Sources: https://en.wikipedia.org/wiki/Strong_law_of_small_numbers [F]; https://oeis.org/A003504 [F]; https://mathworld.wolfram.com/GoebelsSequence.html [F]; https://en.wikipedia.org/wiki/P%C3%B3lya_conjecture [F]; https://en.wikipedia.org/wiki/Mertens_conjecture [F]; https://en.wikipedia.org/wiki/Borwein_integral [F]. The 26861, 333333331 and 31 values were recomputed locally.

## Recurring traps

- **Rediscovery of textbook facts.** AM (primes, Goldbach); HR (22% already in OEIS; refactorables = tau numbers); Combinatorial Exploration's rederivations.
- **Known under a transform or as a specialisation of a classical parametric family.** Ramanujan Machine (Gauss's continued fraction); Stephan's "trivial identities"; the reason Superseeker has 115 transforms.
- **Definitional or tautological.** HR (subsequences of primes that say "prime"); Graffiti's ECHO cases.
- **Implied by other outputs (transitivity, duplicates).** Graffiti IRIN; Dalmatian; Stephan's "few hundred duplicates"; TxGraffiti.
- **True but uninformative.** Weak bounds never attained with equality: Graffiti ("too many true but trivial conjectures"), TxGraffiti's zero-touch filter.
- **Small-number coincidence / too few terms.** Guy's examples; HR's factorizations up to 100; FindStat false positives; Superseeker's "30 matches".
- **Multiple-comparison artefact.** One query against a huge library: HR's 3605 hits; Superseeker transforms × OEIS; Sequence Machine's bulk relations.
- **Vacuous match.** Relations that hold because the finite data do not overlap: HR's range-disjoint "subsequence".
- **Fits listed terms, fails on later ones.** Alien Coding (10-22% of checked programs); Graffiti-style conjectures false off-database.
- **Sampling or database bias.** True on the objects one happened to store: Graffiti, TxGraffiti, Davies (false first conjecture), AutoGraphiX conjectures refuted by Wagner.
- **Late failure beyond brute force.** Pólya, Mertens, Göbel: the kill step needs modular or analytic methods, not more terms.
- **Numerical-precision artefact.** Borwein (10⁻¹¹, 10⁻¹³⁸); Alien Coding's approximations of π; Ramanujan Machine's digit matching.
- **Routine to prove, hence not interesting.** Anything in a decidable class (WZ, holonomic guessing, Mathar's recurrences); Ramanujan Machine results "in retrospect simple to prove".
- **Ansatz or representation pre-loads the answer.** AM (Lisp density); Ramanujan Machine ("not zero knowledge"); IdentityFinder's family, where it helped.
- **Overfitted or over-complex form.** Long-coefficient guessed recurrences (Kauers); fastest-not-smallest programs (Alien Coding); multi-invariant bounds (TxGraffiti).
- **Self-assigned interestingness gets gamed or drifts.** Eurisko's credit-stealing heuristic; AM's collapsing hit rate.
- **The human did the real work / unattributable.** AM (Ritchie & Hanna); Eurisko (60/40); HR ("easy part"); Davies; Wagner's hand-finished counterexample.
- **Inadequate literature check.** Ramanujan Machine; Stephan; HR.
- **Bugs and bookkeeping.** Offset ±1 (Sequence Machine, Superseeker's advice); wrong A-number and misformalisation (OEIS Open); timeouts counted as failures (Alien Coding).
