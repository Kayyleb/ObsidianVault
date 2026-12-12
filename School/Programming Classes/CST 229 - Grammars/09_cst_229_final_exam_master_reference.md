# 09 — CST 229 Final Exam Master Reference

> **Course:** CST 229 — Introduction to Grammars (Peter Myers / Cohen 2nd Ed.)
> **Quick Notation Key:** $\lambda$ = empty string | $\Delta$ = blank tape/stack symbol | $\Sigma$ = input alphabet | $\tau$ (or $\Gamma$) = tape/stack alphabet

---

## 1. The Chomsky Hierarchy & Machine Equivalence Summary

| Language Class | Generator | Equivalent Recognizer(s) | Deterministic = Non-Deterministic? | Closed Under |
|---|---|---|---|---|
| **Regular** | Regular Expression (RE), Right-Linear CFG | DFA, NFA, NFA-$\lambda$, Read-Only TM | **Yes** ($\text{DFA} \equiv \text{NFA}$) | $\cup,\; \cap,\; \overline{L},\; \text{concat},\; *$ |
| **Context-Free (CFL)** | Context-Free Grammar (CFG), CNF | **NPDA** | **No** ($\text{DPDA} \subsetneq \text{NPDA}$) | $\cup,\; \text{concat},\; *,\; (\cap\text{ Reg})$ — **NOT** $\cap$ or $\overline{L}$ |
| **Turing-Recognizable (r.e.)** | Unrestricted Grammar | 1-Tape TM, Multi-Tape TM, 2-Way TM, NTM, **2-Stack PDA** | **Yes** ($\text{DTM} \equiv \text{NTM}$) | $\cup,\; \cap,\; \text{concat},\; *$ — **NOT** $\overline{L}$ |

---

## 2. Step-by-Step Conversion Algorithms (Exam Checklist)

### A. Regular Expression $\to$ NFA-$\lambda$ (Thompson Decomposition)
1. Start with `--> (start) --[ RE ]--> ((accept))`.
2. Expand outermost operators first (Precedence: `()` $\to$ `*` / `+` $\to$ concat $\to$ `|`):
   - **$R_1 R_2$:** `(q1) --[R1]--> (q_mid) --[R2]--> (q2)`
   - **$R_1 \mid R_2$:** Branch from `q1` via two $\lambda$-edges to `[R1]` and `[R2]`, rejoin to `q2` via two $\lambda$-edges.
   - **$R_1^+$:** `(q1) --λ--> (a) --[R1]--> (b) --λ--> (q2)` plus back-edge `(b) --λ--> (a)`.
   - **$R_1^*$:** Same as $R_1^+$, plus bypass edge `(q1) --λ--> (q2)`.

### B. NFA-$\lambda$ $\to$ DFA (Subset Construction)
1. **Start state:** $A = \lambda\text{-closure}(\{q_0\})$ (all states reachable via $0$ or more $\lambda$-transitions).
2. **Transitions:** For each DFA state $S$ and each symbol $a \in \Sigma$:
   $$\delta_{\text{DFA}}(S, a) = \lambda\text{-closure}\!\left(\bigcup_{q \in S} \delta_{\text{NFA}}(q, a)\right)$$
3. Repeat until no new subsets are created (skip $\emptyset$ if partial DFAs are allowed, or send to a dead/trap state).
4. **Accepting states:** Every subset $S$ containing at least one NFA final state ($S \cap F_{\text{NFA}} \ne \emptyset$).

### C. Moore $\leftrightarrow$ Mealy Conversion
- **Moore $\to$ Mealy:** Move each state's output $\omega(q')$ onto every incoming edge $q \xrightarrow{a} q'$ as $a / \omega(q')$. (Output length changes from $n+1$ to $n$.)
- **Mealy $\to$ Moore:** If state $q$ has incoming edges with $k$ different output symbols, split $q$ into $k$ states $(q, \text{out}_1), \dots, (q, \text{out}_k)$.

### D. CFG $\to$ Top-Down NPDA
1. `PUSH` start symbol $S$, then move to a central `POP` loop.
2. From `POP`:
   - Pop non-terminal $A$: for each $A \to X_1 X_2 \dots X_k$, `PUSH` symbols in **reverse order** ($X_k \dots X_1$) and return to `POP`. (If $A \to \lambda$, just return to `POP`.)
   - Pop terminal $t$: `READ(t)` from input and return to `POP`.
   - Pop $\Delta$ (empty stack): `READ($\Delta$)` — if input is also $\Delta$, go to `ACCEPT`.

---

## 3. Pumping Lemma Proof Templates

### Template 1: Proving $L$ is NOT Regular
1. **Assume** for contradiction that $L$ is regular, with pumping length $p \ge 1$.
2. **Pick** a string $w \in L$ with $|w| \ge p$ (choose $w$ in terms of $p$, e.g., $w = a^p b^p$).
3. By the Pumping Lemma, $w = xyz$ where $|y| \ge 1$, $|xy| \le p$, and $xy^i z \in L$ for all $i \ge 0$.
4. **Constrain $y$:** Since $|xy| \le p$, $x$ and $y$ lie completely within the first $p$ characters of $w$ (describe what $y$ must look like, e.g., $y = a^k$ with $k \ge 1$).
5. **Pump ($i = 2$ or $i = 0$):** Show $xy^2 z \notin L$ (violates the defining condition of $L$).
6. **Conclusion:** Contradiction; $L$ is not regular.

### Template 2: Proving $L$ is NOT Context-Free
1. **Assume** for contradiction that $L$ is a CFL, with pumping length $p \ge 1$.
2. **Pick** a string $w \in L$ with $|w| \ge p$ (e.g., $w = a^p b^p c^p$ or $w = a^p b^p a^p$).
3. By the CFL Pumping Lemma, $w = uvxyz$ where $|vy| \ge 1$, $|vxy| \le p$, and $uv^i xy^i z \in L$ for all $i \ge 0$.
4. **Constrain $vxy$:** Because $|vxy| \le p$, the span $vxy$ is too short to touch all three sections of $w$ simultaneously (e.g., it can contain at most two of $\{a, b, c\}$).
5. **Pump ($i = 2$):** In $uv^2 xy^2 z$, at least one symbol type increases while at least one other symbol type stays at $p$, breaking equality.
6. **Conclusion:** Contradiction; $L$ is not context-free.

---

## 4. Fast Language Classification Cheat Sheet

| Language Pattern | Class | Why |
|---|---|---|
| Any finite language | **Regular** | Can list all strings with `|` |
| $\{a^n b^m \mid n, m \ge 0\}$ | **Regular** | `a*b*` — no correlation between $n$ and $m$ |
| $\{w \mid \#_a(w) \text{ is even and } \#_b(w) \text{ is odd}\}$ | **Regular** | Finite modulo tracking (4 states) |
| $\{a^n b^m \mid n \ne m \text{ and } m < 50\}$ | **Regular** | $m$ has a fixed finite upper bound |
| $\{a^n b^n \mid n \ge 0\}$ | **CFL** (not Reg) | 1 stack matches 2 unbounded counts |
| $\{a^n b^m \mid n \ge m\}$ or $\{a^n b^m \mid n \ne m\}$ | **CFL** (not Reg) | 1 stack compares 2 unbounded counts |
| $\{w w^R \mid w \in \{a,b\}^*\}$ (palindromes) | **CFL** (NPDA only) | Stack naturally reverses first half |
| $\{a^n b^m c^k \mid n = m \text{ or } m = k\}$ | **CFL** (not Reg) | Union of two CFLs ($\{a^n b^n c^*\} \cup \{a^* b^m c^m\}$) |
| $\{a^n b^n c^n \mid n \ge 0\}$ or $\{a^n b^n a^n \mid n \ge 0\}$ | **TM / Non-CFL** | 3 correlated unbounded counts (needs TM or 2-PDA) |
| $\{w w \mid w \in \{a,b\}^*\}$ or $\{w c w\}$ | **TM / Non-CFL** | Same-order copy requires tape/2nd stack |
| $\{a^{n^2} \mid n \ge 1\}$ or $\{a^{2^n} \mid n \ge 0\}$ | **TM / Non-CFL** | Non-linear growth fails both Pumping Lemmas |