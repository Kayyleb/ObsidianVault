# 07 — Turing Machines and Computability

> **Course Context:** CST 229 (Week 8) — Turing Machines (TMs), Church–Turing Thesis, Triplets, Tracing TMs, TMs Accepting Regular and Non-CFL Languages, and Assignment 4 Part 1.

---

## 1. Turing Machines & the Church–Turing Thesis

Introduced by **Alan Turing** (1936), the **Turing Machine (TM)** is the theoretical foundation for all modern digital computers.

- **Church–Turing Thesis:** Any function/problem that can be computed by an effective algorithm ("mechanical procedure") can be computed by a Turing Machine. (Equivalently, Alan Turing's TM and Alonzo Church's $\lambda$-calculus have identical computational power.)
- **Turing Completeness:** A programming language or system is *Turing complete* if it can simulate any Turing Machine (and thus compute any computable function, given unbounded memory/time).

---

## 2. Formal Definition of a Standard Turing Machine

### 2.1 Components
1. **Input Alphabet ($\Sigma$):** Finite set of input symbols (e.g., $\{a, b\}$ or $\{0, 1\}$).
2. **Tape Alphabet ($\tau$ or $\Gamma$):** Finite set of symbols printable on the tape, with $\Sigma \subsetneq \tau$ and $\Delta \in \tau$ (blank symbol).
3. **Tape:** One-dimensional, **infinite to the right**, divided into cells. Initially holds the input string starting at cell 0, followed by infinite $\Delta$'s.
4. **Read/Write Head:** Positioned at cell 0 initially; can **read**, **write**, and move **Left (`L`)** or **Right (`R`)** one cell per step.
5. **Finite Set of States ($Q$):** Includes a unique **start state** and one or more **HALT** states (not "final/accept" states — reaching `HALT` means accept).
6. **Program (Transition Rules):** Deterministic transitions labeled with **triplets**:
   $$(\text{readSymbol},\; \text{writeSymbol},\; \text{direction})$$
   Example: `(a, A, R)` means "if the tape head reads `a`, overwrite it with `A`, move the head one cell **Right**, and transition to the next state."

### 2.2 Halting vs. Crashing
- **Accept (Halt):** The machine enters a `HALT` state.
- **Reject (Crash):**
  1. The tape head attempts to move **Left (`L`)** past cell 0 (falling off the left end of the one-way infinite tape).
  2. No transition matches `(currentState, readSymbol)`.
- *(Note: A TM can also **loop forever** without halting or crashing — a preview of the Halting Problem.)*

---

## 3. Tracing Turing Machines

### 3.1 Example 1: $L = \{a^n b^n \mid n \ge 1\}$
- **Strategy:** Repeatedly mark one lowercase `a` as `A`, scan right to find the first lowercase `b` and mark it `B`, scan left back to `A`, and repeat until no `a`'s or `b`'s remain and $\Delta$ is reached.
- **Why $\Sigma \ne \tau$ matters:** $\Sigma = \{a, b\}$ while $\tau = \{a, b, A, B, \Delta\}$. Capital `A` and `B` are internal tape markers, not valid input symbols.

### 3.2 Example 2: Palindromes over $\{a, b\}$
- **Strategy:**
  1. Read the first character (`a` or `b`), erase it with $\Delta$, and branch into an "`a`-matching" or "`b`-matching" path.
  2. Scan right to the end ($\Delta$), step left one cell, verify the last character matches (`a` or `b`), and erase it with $\Delta$.
  3. Scan left back to the leading $\Delta$, step right, and repeat until empty ($\Delta \to \text{HALT}$).
- **Trace on `aabaa`:** `aabaa` $\to$ `Δabaa` $\to$ `ΔabaΔ` $\to$ `ΔΔbaΔ` $\to$ `ΔΔbΔΔ` $\to$ `ΔΔΔΔΔ` $\to$ **HALT**.

---

## 4. Language Power of Turing Machines

### 4.1 TMs Accept All Regular Languages
**Theorem:** Every regular language has a Turing Machine that accepts it.
- **Construction:** Convert $\text{RE} \to \text{NFA} \to \text{DFA}$, then convert the DFA to a TM:
  - Replace every DFA transition $q_1 \xrightarrow{a} q_2$ with $(a, a, R)$ (write back what you read, always move Right).
  - From every accepting state $q \in F$, add $(\Delta, \Delta, R) \to \text{HALT}$.

### 4.2 TMs Accept Non-Context-Free Languages: $L = \{a^n b^n a^n \mid n \ge 0\}$
Unlike a PDA (which destroys its single-stack count after comparing two blocks), a TM can **read, write, and move both left and right** anywhere on the tape:
1. If the tape starts with $\Delta$, `HALT` ($n = 0$).
2. Mark the first `a` with `*` (or $\Delta$).
3. Scan right to find and delete/mark one `b`, then continue right to find and delete/mark one trailing `a`.
4. Scan left back to `*`, step right, and repeat until all three blocks are exhausted simultaneously.

---

## 5. Worked Assignment 4 (Part 1, Problem 5): Binary Bit-Flipper

**Problem:** Flip all `0`s to `1`s and `1`s to `0`s on a one-way infinite tape, and **halt on the leftmost cell** (cell 0) without falling off the left end!

### 5.1 Design Challenge & Solution
If we simply flip `0 <-> 1` moving right, bounce off $\Delta$, and scan left, **how do we know when we've reached cell 0 without falling off the left edge?**
- **Solution (Store 1 bit in the states):**
  - In **State 1**, overwrite the **first character** with a temporary $\Delta$ marker, and branch into two parallel tracks:
    - **If first char was `0` $\to$ State 2:** Flip remaining bits (`0 -> 1`, `1 -> 0`) moving `R`. On $\Delta$, move `L` to **State 3**. Scan `L` leaving bits unchanged until hitting the leading $\Delta$; overwrite $\Delta$ with **`1`** (flipped `0`), move `R` to **State 6**, then move `L` 1 step to **HALT** at cell 0!
    - **If first char was `1` $\to$ State 4:** Same, but **State 5** overwrites the leading $\Delta$ with **`0`** (flipped `1`), moves `R` to **State 6**, then `L` to **HALT**.
  - **Empty string edge case:** From State 1 on $\Delta$: $(\Delta, \Delta, R) \to \text{State 6}$, where $(\Delta, \Delta, L) \to \text{HALT}$ (avoids crashing left from cell 0!).

*(Alternative optimization: Use extra tape symbols `x`/`y` in $\tau$ to mark cell 0 instead of doubling states.)*
