# 08 — Turing Machine Variations and Equivalence

> **Course Context:** CST 229 (Week 9) — 2-Stack PDAs, Move-in-State TMs, Stay-Option TMs, Multi-Tape / Multi-Track / 2D TMs, Non-Deterministic TMs (and CFL Equivalence), Read-Only TMs, and C++ Two-Way TM Simulator (Assignment 4, Part 2).

---

## 1. Two-Stack Pushdown Automata (2PDA)

A **2PDA** is a deterministic PDA equipped with **two independent stacks** (each push/pop specifies Stack 1 or Stack 2).

### 1.1 Example: Accepting $L = \{a^n b^n a^n \mid n \ge 0\}$
1. Read initial `a`'s $\to$ **Push `a` onto Stack 1**.
2. Read `b`'s $\to$ **Pop `a` from Stack 1** and **Push `b` onto Stack 2**.
3. Verify Stack 1 is empty ($\Delta$), then read trailing `a`'s $\to$ **Pop `b` from Stack 2**.
4. Verify Stack 2 is empty ($\Delta$) $\to$ **ACCEPT**.

### 1.2 Equivalence Theorem: $\text{2PDA} \equiv \text{TM}$
**Every 2-Stack PDA is equivalent in computational power to a Turing Machine!**
- **Intuition:** Think of Stack 1 as the portion of the TM tape **to the left** of the head, and Stack 2 as the portion **to the right** of the head. Moving the TM head left/right corresponds to popping from one stack and pushing onto the other.
- **What about 3, 4, or $k$ stacks?** Adding more stacks makes programs **faster** and **easier to write**, **but adds zero extra computational power** — 2 stacks already achieve full Turing completeness!

---

## 2. Structural Variations of Turing Machines

All of the following variations are **provably equivalent** in computational power to the standard deterministic 1-tape TM (they may be faster or more convenient, but accept the exact same class of languages):

| Variation | Description | Proof Idea / Equivalence |
|---|---|---|
| **Move-in-State TM** | Tape head direction (`L`/`R`) is placed **inside the state** (like a Moore machine), while transitions only specify `(read, write)`. | Equivalent to standard TM (analogous to Moore $\equiv$ Mealy). |
| **Stay-Option TM** | Transitions allow a third direction **`S` (Stay)** so the head doesn't have to move. | Replace any stay transition `(x, y, S)` with two transitions using a dummy state: `(x, y, R)` followed by `(anything, same, L)`. |
| **Two-Way Infinite Tape TM** | Tape extends infinitely to **both** the left and the right (no left-edge crash). | Fold the two-way tape in half onto a 2-track one-way infinite tape. |
| **$k$-Track / $k$-Tape / Multi-Head / 2D Tape TMs** | Multiple tracks, multiple independent tapes/heads, or a 2D grid tape. | Encode all tracks/tapes/head positions onto a single 1D tape with delimiter markers; simulate one multi-tape step in $O(n)$ single-tape passes. |

---

## 3. Non-Deterministic Turing Machines (NTM)

An **NTM** allows **multiple transitions** from the same `(state, readSymbol)` pair and accepts if **at least one** execution path reaches `HALT`.

### 3.1 Equivalence: $\text{NTM} \equiv \text{DTM}$
Unlike PDAs (where $\text{NPDA} > \text{DPDA}$), **Non-Deterministic Turing Machines are NO more powerful than Deterministic Turing Machines** (they only offer potential speedups, not new languages).
- **Simulation (3-Track / Breadth-First Search):**
  - **Track 1:** Working tape for the current simulation path.
  - **Track 2:** Current sequence of non-deterministic choices (enumerated in breadth-first order: length 1, length 2, length 3, ... so an infinite failing branch never starves a finite accepting branch!).
  - **Track 3:** Original input string (used to reset Track 1 between experiments).

### 3.2 Proof: TMs Accept Every Context-Free Language
1. Every CFL is accepted by some **NPDA**.
2. Any NPDA is easily simulated by an **NTM**.
3. Since $\text{NTM} \equiv \text{DTM}$, **every CFL is accepted by a deterministic Turing Machine**.
*(Combined with Week 8, we now know $\text{Regular} \subsetneq \text{CFL} \subsetneq \text{TM-Recognizable}$.)*

---

## 4. Read-Only Turing Machines (The Power of Writing)

What happens if we take away the TM's ability to **write** to the tape, leaving a **Read-Only TM** (can still move `L` and `R` infinitely)?
- **Result:** A Read-Only (two-way) Finite Automaton / TM is **equivalent to a standard DFA** — it can **only accept Regular Languages**!
- **Takeaway:** Moving left and right alone gives no extra power over a finite automaton (because $Q$ and $\Sigma$ are finite). **The true computational power of a Turing Machine comes from its ability to WRITE to the tape.**

---

## 5. C++ Implementation: Two-Way TM Simulator (Assignment 4, Part 2)

### 5.1 Input File Format
```text
a's == b's          // Comment
14                  // Number of transitions
1 a # R 2           // <fromState> <read> <write> <L|R> <toState> ('_' = Delta, 'H' = Halt)
...
abab                // Test strings
```
- **Output format:**
  ```text
  accept	abab
  ->	####
  ```
  Print `accept` or `reject`, a tab, the original string, then on the next line `->\t` followed by the final tape contents with **leading and trailing blanks (`_`) stripped**.

### 5.2 Modeling a Two-Way Infinite Tape in C++
Shifting a single string when moving left past index `0` is $O(n)$ and slow. Instead, represent the tape with **two strings**:
- `rightTape`: stores cells at index $0, 1, 2, \dots$ (initialized to the input string).
- `leftTape`: stores cells at index $-1, -2, -3, \dots$ in reverse order (index $0$ of `leftTape` is cell $-1$, index $1$ is cell $-2$, etc.; initialized empty).
- Track `int headPos = 0`:
  - If `headPos >= 0`: index into `rightTape[headPos]` (append `'_'` if out of bounds).
  - If `headPos < 0`: index into `leftTape[-headPos - 1]` (append `'_'` if out of bounds).

### 5.3 Transition Table Data Structure
```cpp
struct TMTransition {
    char writeSymbol;
    char direction; // 'L' or 'R'
    char nextState; // 'H' for Halt
};

// Map (currentState, readSymbol) -> TMTransition
std::map<std::pair<char, char>, TMTransition> transitions;
```
- **Final Tape Reconstruction:** Reverse `leftTape`, concatenate with `rightTape`, and trim leading/trailing `'_'` characters.
