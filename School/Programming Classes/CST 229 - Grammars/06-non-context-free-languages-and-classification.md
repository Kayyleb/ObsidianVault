# 06 — Non-Context-Free Languages and Language Classification

> **Course Context:** CST 229 (Week 7) — Pumping Lemma for Context-Free Languages (Bar-Hillel Lemma), Stack Limitations, Closure Properties of CFLs, and Language Classification Exercises.

---

## 1. Beyond Context-Free Languages

Not all languages are context-free. Just as Finite Automata cannot correlate *two* unbounded counts ($a^n b^n$), a **Pushdown Automaton** (with a single stack) can correlate **at most two** unbounded parts at a time:
- You push symbols onto the stack to count/record the **first** part.
- You pop symbols off the stack to match the **second** part.
- Once popped, that count is **destroyed** — there is no memory left to correlate a **third** unbounded part!

### Classic Non-Context-Free Example: $L = \{a^n b^n a^n \mid n \ge 0\}$ (or $\{a^n b^n c^n\}$)
- **Thought experiment (Why a PDA fails):** Suppose for each `a` in the first block, we push `aa` (two `a`'s) onto the stack, then pop one `a` per `b`, and pop one `a` per trailing `a`.
  - It *does* accept $a^n b^n a^n$, **but** it accepts **too many strings** — e.g., `aabbb a` ($2$ `a`'s $\to$ $4$ pushed $\to$ $3$ `b`'s pop $3$ $\to$ $1$ `a` pops $1$ $\to$ accepts, even though $2 \ne 3 \ne 1$!).
  - A single stack cannot enforce that all three counts match simultaneously.

---

## 2. The Pumping Lemma for Context-Free Languages

Also known as **Bar-Hillel's Lemma**, this theorem gives a necessary property of all infinite CFLs.

### 2.1 Course & Formal Statement
- **Course Formulation (using CNF):** If $G$ is a CFG in Chomsky Normal Form with $p$ live productions, and $w \in L(G)$ has $|w| > 2^p$, then $w$ can be split into five substrings:
  $$w = uvxyz$$
  such that $x \ne \lambda$, $v$ and $y$ are not both $\lambda$, and for all $n \ge 1$ (and $n = 0$ in standard form):
  $$u v^n x y^n z \in L(G)$$
- **Standard Sipser Formulation (Bar-Hillel):** If $L$ is a CFL, there exists a pumping length $p \ge 1$ such that every string $s \in L$ with $|s| \ge p$ can be written as $s = uvxyz$ satisfying:
  1. $|vy| \ge 1$ (at least one of $v$ or $y$ is non-empty)
  2. $|vxy| \le p$ (the middle pumped span has bounded length)
  3. $\forall i \ge 0,\; u v^i x y^i z \in L$

### 2.2 Proof Intuition
In a CNF parse tree, every node has at most 2 children. If $|s| \ge 2^p$ (where $p = |V|$), the tree must have height $> p$, so by the **Pigeonhole Principle**, some path from root to leaf must repeat a non-terminal $R$. The upper $R$ derives $u R z$, and the lower $R$ derives $v R y$ (which eventually derives $x$). Repeating the $R \Rightarrow^* vRy$ subtree $i$ times pumps $v$ and $y$ in tandem: $u v^i x y^i z$.

### 2.3 Proving $L = \{a^n b^n c^n \mid n \ge 0\}$ is Not Context-Free
1. Assume $L$ is context-free with pumping length $p$. Choose $s = a^p b^p c^p \in L$ ($|s| = 3p \ge p$).
2. For any split $s = uvxyz$ with $|vxy| \le p$:
   - Because $|vxy| \le p$, the substring $vxy$ **cannot contain all three** symbols `a`, `b`, and `c` simultaneously (the `b` block has length $p$, so $vxy$ can span at most two adjacent symbol types).
3. Pump with $i = 2$: $u v^2 x y^2 z$ increases the count of at most two symbol types, leaving the third unchanged.
4. Thus the counts of `a`, `b`, and `c` are no longer equal, so $u v^2 x y^2 z \notin L$. **Contradiction!** $L$ is not context-free.

---

## 3. Closure Properties of Context-Free Languages

If $L_1$ and $L_2$ are CFLs (with start symbols $S_1$ and $S_2$):

| Operation | Closed? | Grammar Construction |
|---|---|---|
| **Union** ($L_1 \cup L_2$) | **Yes** | $S \to S_1 \mid S_2$ |
| **Concatenation / Product** ($L_1 L_2$) | **Yes** | $S \to S_1 S_2$ |
| **Kleene Closure** ($L_1^*$) | **Yes** | $S \to S_1 S \mid \lambda$ |
| **Intersection** ($L_1 \cap L_2$) | **No** | Counterexample: $\{a^n b^n c^m\} \cap \{a^m b^n c^n\} = \{a^n b^n c^n\}$ (not CFL!) |
| **Complement** ($\overline{L_1}$) | **No** | Follows from De Morgan's Law and non-closure under $\cap$. |

*(Note: CFLs **are** closed under intersection with a **Regular** language: $\text{CFL} \cap \text{Regular} = \text{CFL}$.)*

### Compiler Design Relevance
Closure under **union**, **concatenation**, and **Kleene closure** guarantees that we can modularly combine CFG rules — e.g., `Statement -> Declaration | Assignment` (union) and `StmtSeq -> Statement StmtSeq | lambda` (Kleene closure) — and the resulting programming language syntax remains **context-free** (parseable by a PDA).

---

## 4. Language Classification Reference & Worked Exercises

### 4.1 Quick Decision Rules
1. **Finite language?** $\to$ Always **Regular** (can be listed with `|`).
2. **Infinite language:**
   - **No unbounded correlation** (or only finite-state modulo/bounded counting) $\to$ **Regular**.
   - **Correlates at most 2 unbounded parts** (or nested/reversed matching, or union of 2-part CFLs) $\to$ **Context-Free**.
   - **Correlates 3+ unbounded parts** or **in-order pattern matching** ($ww$) $\to$ **Non-Context-Free (Other)**.

### 4.2 Worked Classification Examples (from Week 7 Lecture)
| Language | Classification | Explanation |
|---|---|---|
| $\{a^i b^j c^k \mid i+j \ge 5 \text{ and } k-j \ge 3\}$ | **Non-Regular (CFL)** | $i+j \ge 5$ alone is regular (finite cases), but $k - j \ge 3$ correlates unbounded $k$ and $j$. |
| $\{a^n b a^n \mid n \ge 0\}$ | **Context-Free** | Correlates two unbounded parts ($a^n$ before and after `b`). |
| $\{a^n b^m \mid n \ge m\}$ | **Context-Free** | Unbounded correlation ($n \ge m$); cannot be done by FA, easy for PDA. |
| $\{w \in \{a,b\}^* \mid (\#_a(w) \bmod 2) > (\#_b(w) \bmod 2)\}$ | **Regular** | Equivalent to "odd number of $a$'s and even number of $b$'s". Only 4 parity states needed: `(even a, even b)`, `(odd a, even b)` [accept], `(even a, odd b)`, `(odd a, odd b)`. |
| $\{a^n b^m \mid n \ne m \text{ and } m < 100\}$ | **Regular** | $m$ is bounded ($< 100$)! For each finite $m \in \{0,\dots,99\}$, $n \ne m$ is regular, and a finite union of regular languages is regular. |
| $\{w c w \mid w \in \{a,b\}^*\}$ (or $\{ww\}$) | **Non-Context-Free** | Matching $w$ in the *same* left-to-right order fails on a single stack because pushing $w$ reverses it (unlike $\{w c w^R\}$, which *is* context-free). |
| $\{a^n b^m c^k \mid n = m \text{ or } m = k\}$ | **Context-Free** | Looks like 3 variables, **but** it is the **union** of two CFLs: $\{a^n b^n c^*\} \cup \{a^* b^m c^m\}$. Since CFLs are closed under union, it is context-free! |