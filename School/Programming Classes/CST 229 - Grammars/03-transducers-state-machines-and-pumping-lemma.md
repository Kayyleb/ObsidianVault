# 03 — Transducers, State Machines, and the Pumping Lemma

> **Course Context:** CST 229 (Week 4) — Moore Machines, Mealy Machines, Generic State Machines, Regular vs. Non-Regular Languages, and the Pumping Lemma (Theorem 13).

---

## 1. Finite State Transducers: Moore & Mealy Machines

Unlike DFAs and NFAs (which are **acceptors** answering Yes/No), **Moore** and **Mealy** machines are deterministic finite state **transducers** (translators): they have **no final/accepting states** and instead translate an input string over $\Sigma$ into an output string over an output alphabet $\Gamma$.

### 1.1 Moore Machine (E. F. Moore, 1956)
A Moore machine outputs a symbol **upon entering a state**.
- **Formal 6-Tuple:** $M = (Q, \Sigma, \Gamma, \delta, \omega, q_0)$
  - $Q, \Sigma, \delta, q_0$: Same as a DFA.
  - $\Gamma$: Finite **output alphabet** (may differ from or overlap with $\Sigma$).
  - $\omega: Q \to \Gamma$: **Output function** mapping each *state* to an output symbol.
- **Diagram Notation:** Inside each state circle, write `stateName / outputSymbol` (e.g., `q0 / 1`).
- **Execution Rule:**
  - Because $q_0$ is entered immediately before reading any input, a Moore machine **outputs $\omega(q_0)$ immediately**!
  - For an input string of length $n$, a Moore machine produces an output string of length **$n + 1$**.
  - A self-transition exits and re-enters the state, so it **prints the state's output symbol again**.
  - Missing transitions cause the machine to crash/reject with no further output.

### 1.2 Mealy Machine (G. H. Mealy, 1955)
A Mealy machine outputs a symbol **on each transition**.
- **Formal 6-Tuple:** $M = (Q, \Sigma, \Gamma, \delta, \omega, q_0)$
  - $\omega: Q \times \Sigma \to \Gamma$: **Output function** mapping each *(state, input symbol)* pair to an output symbol.
- **Diagram Notation:** Transitions are labeled `inputSymbol / outputSymbol` (e.g., `a / 0`). State circles contain only state names.
- **Execution Rule:**
  - Entering $q_0$ produces **no** output.
  - For an input string of length $n$, a Mealy machine produces an output string of length **$n$**.

### 1.3 Moore vs. Mealy Comparison & Equivalence
| Feature | Moore Machine | Mealy Machine |
|---|---|---|
| **Output depends on** | Current state only: $\omega(q)$ | Current state + current input: $\omega(q, a)$ |
| **Output location** | Inside state circles / separate table column | On transition arrows / inside transition cells |
| **Output length for input length $n$** | $n + 1$ (initial state outputs $\omega(q_0)$) | $n$ |
| **Equivalence** | **Equivalent in power** (ignoring the extra initial symbol on $\lambda$). Any Moore machine can be converted to a Mealy machine and vice versa. |

- **Conversion intuition:**
  - *Moore $\to$ Mealy:* Move each state's output $\omega(q')$ onto all incoming transitions $q \xrightarrow{a} q'$ as $a / \omega(q')$.
  - *Mealy $\to$ Moore:* Split any state $q$ whose incoming transitions have different outputs into multiple states $(q, \text{out}_1), (q, \text{out}_2), \dots$ (so a Moore machine may require up to $|Q| \times |\Gamma|$ states).

---

## 2. Generic State Machines in Software Engineering

Beyond compilers and formal languages, state machines are a core design pattern for modeling **stateful objects** (e.g., UI checkboxes, network protocols, game AI, order lifecycles).

A **generic (hierarchical / UML-style) state machine** combines:
- **Entry actions:** Executed whenever entering a state.
- **Exit actions:** Executed whenever leaving a state.
- **Transition actions:** Executed when an event triggers a transition.
- **Substates (nested state machines):** A composite state (e.g., State `4`) can contain an internal state machine (`4.1 -> 4.2 -> 4.3`). Exiting the outer state triggers its exit action; re-entering it starts back at the sub-machine's initial state (`4.1`).

*Example (GUI Checkbox):* States = `Checked`, `Unchecked`; Event = `Click`; Actions = `drawCheckmark()`, `clearCheckmark()`, `fireOnChange()`.

---

## 3. Regular vs. Non-Regular Languages

- **Regular Languages:** All languages definable by a regular expression (or recognized by a DFA/NFA).
- **Non-Regular Languages:** All languages that *cannot* be defined by any regular expression or recognized by any FA. *(Note: called **non-regular**, not "irregular".)*

### 3.1 Motivating Example: $L = \{a^n b^n \mid n \ge 0\}$
$L = \{\lambda, ab, aabb, aaabbb, \dots\}$
- **Why can't we list it with `|`?** It is **infinite**, and an RE must be finite.
- **Why doesn't `a* b*` work?** It accepts $a^n b^n$, **but** it also accepts invalid strings like `aaabb` ($3 \ne 2$).
- **Why doesn't `a+ b+` work?** Same problem, plus it loses $\lambda$.
- **Intuition:** A Finite Automaton has a **finite number of states** ($|Q|$). It cannot count an unbounded number of $a$'s and remember that exact count to match against the $b$'s. By the **Pigeonhole Principle**, if $n > |Q|$, the machine *must* revisit at least one state while reading the $a$'s, creating a loop that cannot distinguish different counts of $a$'s.

---

## 4. The Pumping Lemma for Regular Languages

### 4.1 Course Formulation (Cohen, Theorem 13)
Let $L$ be any **infinite** regular language. Then there exist three strings $x, y, z$ with $y \ne \lambda$ such that for all $n \ge 1$ (and $n = 0$ in the standard version):
$$x y^n z \in L$$

### 4.2 Standard Formal Statement (Sipser / Hopcroft-Ullman)
If $L$ is a regular language, there exists a **pumping length** $p \ge 1$ such that for every string $w \in L$ with $|w| \ge p$, $w$ can be partitioned into $w = xyz$ satisfying:
1. $|y| \ge 1$ (i.e., $y \ne \lambda$ — the "pumped" loop is non-empty)
2. $|xy| \le p$ (the first loop occurs within the first $p$ characters)
3. $\forall i \ge 0,\; xy^i z \in L$ (pumping $y$ zero or more times stays in $L$)

### 4.3 How to Use the Pumping Lemma (Proof by Contradiction)
The Pumping Lemma is a **necessary** condition for regularity, used to prove a language is **non-regular**:
1. **Assume** for contradiction that $L$ is regular, so it has some pumping length $p \ge 1$.
2. **Choose** a specific string $w \in L$ with $|w| \ge p$ (choose $w$ in terms of $p$, e.g., $w = a^p b^p$).
3. **Consider all valid splits** $w = xyz$ with $|y| \ge 1$ and $|xy| \le p$.
   - For $w = a^p b^p$, since $|xy| \le p$, both $x$ and $y$ consist **entirely of $a$'s** ($y = a^k$ for some $k \ge 1$).
4. **Pump $y$** (e.g., set $i = 2$ or $i = 0$) to get $xy^2z = a^{p+k} b^p$.
5. **Contradiction:** Since $k \ge 1$, $p + k \ne p$, so $xy^2z \notin L$. Therefore $L$ is **not regular**.

### 4.4 Quick Heuristic for Recognizing Non-Regularity
- **Finite language?** Always **regular** (you can enumerate all strings with `|`).
- **Infinite language?** Check whether there is **any correlation/limit** between unbounded parts:
  - Unconstrained repetition (e.g., $a^* b^*$, even/odd counts via modulo) $\to$ **Regular**.
  - Correlated unbounded repetition (e.g., $a^n b^n$, palindromes, $a^n b^m$ with $n \ge m$) $\to$ **Non-regular**.

> **Important Caveat:** The Pumping Lemma is **not sufficient** to prove regularity. Some non-regular languages satisfy the Pumping Lemma. To prove a language *is* regular, construct a **regular expression** or **DFA/NFA** for it.
