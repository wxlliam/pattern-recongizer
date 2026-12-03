# Records the searches/reads done outside hunter.prior_art (web search tool, PDFs read by hand).
import sys, json
sys.path.insert(0, '.')
from hunter.prior_art.arxiv import log_external
C = 'S4-0002'
items = [
 ('paper-read', 'B. Cloitre, On the Mallows-Conway sequence, https://oeis.org/A005229/a005229.pdf (2026), read in full (text extraction, 19 pp.)',
  'Treats M(n)=M(M(n-2))+M(n-M(n-2)) (slope 1/psi, supergolden) and the family R_m(n)=R_m(R_m(n-2))+R_m(n-1-R_m(n-2)) with m initial 1s '
  '(Thm 14: run lengths given by a substitution; Thm 19: slope 1/lambda_m^m, lambda_m^m=lambda_m^(m-1)+1; m=2 is golden). '
  'This is the neighbouring recurrence (s,t,u)=(2,1,2); NO sqrt(2), no lag-3 variant a(a(n-3))+a(n-1-a(n-2)), no seed (2,2,2). '
  'Sec. 8 notes "The pair (i,j) is not determined by the recurrence alone ... fixed by the number of initial terms". Not the claim.'),
 ('paper-read', 'B. Cloitre, Beatty solutions of almost Golomb functional equations, arXiv:2604.10822v4 (abstract, intro, refs; grep of full text)',
  'Equation a(S(n))=n, S sliding-window sum; Beatty solutions floor(n/sqrt(r)+d). States "The occurrence of a Beatty sequence as a solution of a nested recurrence is '
  'therefore not what is at issue here" and cites Isgur-Kim-Milcak-Tanny for Golomb-type nested recurrences with Beatty solutions. '
  'Method: exact computation in Z[sqrt r]. Different equation; the claim\'s recurrence does not occur.'),
 ('paper-read', 'Cloitre arXiv:2610.29631 (Perturbing the Conway sequence); Cloitre-Ma-Zhang arXiv:2611.15815 (Meta-Nested Recurrences); Cloitre arXiv:2506.18103; Cloitre arXiv:2506.00093 (abstract+intro, grep for sqrt2/Pell/silver)',
  'Conway recurrence + (-1)^n (slope psi^-3); variable-depth Conway recurrence (golden); hiccup sequences S(x,y,z) with Beatty closed forms; a(n+1)=n-a^(m)(n)+a^(m+1)(n). None contains the claim\'s recurrence or a sqrt(2) solution of a Conway-type recurrence.'),
 ('paper-read', 'M. Celaya, F. Ruskey, Morphic words and nested recurrence relations, arXiv:1307.0153 (abstract, Sec. 2-3 read)',
  'Corollary 5: for alpha=[0;k,k,k,...], a(n)=n-k+1-(sum_{i<k} a(n-i))-a(a(n-k)) has solution floor(alpha(n+1)); k=2 gives slope sqrt2-1 (A097508), '
  'a(n)=n-1-a(n-1)-a(a(n-2)). So sqrt(2)-Beatty solutions of nested recurrences are known for Hofstadter-G-type recurrences; the Conway-type recurrence of the claim is not in this family.'),
 ('paper-read', 'A. Isgur, M. Rahman, On variants of Conway and Conolly\'s meta-Fibonacci recursions, arXiv:1407.0425 (abstract+intro); N. Fox arXiv:2203.09340 (abstract, grep); Sobolewski-Ulas arXiv:2204.04011 (abstract)',
  'Isgur-Rahman: A(n)=A(n-a-A^k(n-b))+A(A^k(n-b)) (same lag b in both inner terms; slow solutions, Fibonacci-type anchors) - the claim has lags 3 and 2, not in the family. '
  'Fox: tree/Zeckendorf-type slow solutions tied to linear recurrences; no Beatty/quadratic-irrational statement found by grep. None states the claim.'),
 ('websearch', 'nested recurrence "a(a(n-3))" "a(n-1-a(n-2))" sqrt(2) Beatty sequence solution',
  'No hit for the recurrence. Nearest: Cloitre arXiv:2604.10822, Celaya-Ruskey arXiv:1307.0153, Cloitre arXiv:2506.00093.'),
 ('websearch', 'Cloitre Levallois-Perret "A Relative of the Mallows-Conway Sequence" R(n) = R(R(n-2)) + R(n-1-R(n-2))',
  'ResearchGate item 416047008 (linked from OEIS A005229, A005206, A005374) could not be opened (HTTP 403). From the OEIS placement (Hofstadter G and H entries) and Cloitre\'s OEIS-hosted preprint it concerns R=R_3 (cubic slope 1/psi^3, Conjecture R(n)-(n-H(n)) in {0,1}). NOT READ - listed as an unread item.'),
 ('websearch', 'Isgur Kim Milcak Tanny "Golomb-like" nested recursions with Beatty function solutions sqrt(2) slope',
  'J. Difference Equ. Appl. 19 (2013) 372-383: Beatty functions floor(r n) for r a root of an integer polynomial of degree d>1 solve d-nested analogues of Golomb\'s recursion (aggregator abstract only; paper not read). Golomb-type b(n)=b(n-b(b(..)))+1 recursions, not the Conway type of the claim.'),
 ('websearch', 'Conway-type meta-Fibonacci recurrence "a(a(n-" solution floor(n/sqrt(2)) Beatty nested recurrence constant initial conditions 2,2,2 (extended mode)',
  'No source for the claim. Returned Isgur-Rahman 1407.0425, Cloitre-Ma-Zhang 2611.15815, Fox 2203.09340, Alkan-Aybar (Springer 2020), OEIS A093878.'),
 ('websearch', 'Kimberling Stolarsky "Slow Beatty sequences, devious convergence, and partitional divergence" nested recurrence; Alkan Aybar "On Families of Solutions for Meta-Fibonacci Recursions Related to Hofstadter-Conway $10000 Sequence"',
  'Only bibliographic data retrieved (AMM 123 (2016) 267-273; Springer 2020 chapter on a_i(n)=a_i(a_i(n-i))+a_i(n-a_i(n-1))). Full texts NOT read.'),
 ('websearch', 'Ruskey "Fibonacci meets Hofstadter"; Golomb "Discrete chaos"; Allouche-Shallit "A variant of Hofstadter\'s sequence and finite automata"',
  'Bibliographic confirmation only. All concern Hofstadter-Q/V-type recurrences a(n-a(n-i))+a(n-a(n-j)) (no a(a(.)) term); full texts NOT read in this session.'),
 ('oeis-web-fetch', 'https://oeis.org/search?q="a(a(n-3))" "a(n-1-a(n-2))"',
  '1 result (A200562, unrelated). No OEIS entry is defined by a(n)=a(a(n-3))+a(n-1-a(n-2)).'),
]
out = []
for svc, q, s in items:
    qid = log_external(svc, q, s, candidate=C)
    out.append(qid); print(qid, svc, q[:90])
json.dump(out, open('debunk/sqrt2nest/external_qids.json', 'w'))
