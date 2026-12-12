# 02 — Finite Automata and Regular Expression Conversion

> **Course Context:** CST 229 (Weeks 3–5) — DFAs, NFAs, $\lambda$-Transitions, $\lambda$-Closure, Subset Construction, RE-to-NFA Conversion, and C++ DFA Simulator (Assignment 2).

---

## 1. Finite Automata (FA) Overview

For every regular language:
1. There is a **regular expression** (generator) that defines it.
2. There is a **Finite Automaton (FA)** / Finite State Machine (acceptor) that recognizes it.

An FA acts like a black box: it reads an input string **one symbol at a time** from left to right. After consuming the final symbol, it outputs **Yes (Accept)** if it is in an accepting state, or **No (Reject)** otherwise (or if it crashes due to a missing transition).

---

## 2. Deterministic Finite Automata (DFA)

### 2.1 Formal 5-Tuple Definition
A DFA is a 5-tuple $M = (Q, \Sigma, \delta, q_0, F)$ where:
- $Q$: Finite set of **states**
- $\Sigma$: Finite **input alphabet**
- $\delta: Q \times \Sigma \to Q$: **Transition function** (given current state and input symbol, produces *at most one* next state; in a *total* DFA, exactly one)
- $q_0 \in Q$: **Initial (start) state**
- $F \subseteq Q$: Set of **final (accepting) states**

> **Deterministic Property:** No $\lambda$-transitions are allowed, and for every $(q, a) \in Q \times \Sigma$, there is **at most one** outgoing transition labeled $a$. If a transition is missing when reading $a$, the machine **crashes** and rejects the string.

### 2.2 Three Representations of a DFA
For $L = \{a^n \mid n \ge 1\}$ (one or more $a$'s):

1. **Graphical (State Diagram):**
   - Incoming arrow → points to start state $q_0$.
   - Double circle `(( ))` marks accepting states in $F$.
   - Directed edges labeled with input symbols; loops to the same state are **self-transitions**.
   ```
   --> (q0) --a--> ((q1)) <--a-- (self-loop on q1)
   ```
2. **State Transition Table:**
   | State | Accepting? | Input `a` |
   |---|---|---|
   | `-> q0` | No | `q1` |
   | `q1` | **Yes** | `q1` |
3. **Mathematical Representation:**
   - $Q = \{q_0, q_1\}$, $\Sigma = \{a\}$, $q_0$ start, $F = \{q_1\}$
   - $\delta(q_0, a) = q_1$, $\delta(q_1, a) = q_1$.

---

## 3. Non-Deterministic Finite Automata (NFA)

An **NFA** relaxes the determinism rules of a DFA:
1. **$\lambda$-Transitions:** The machine can spontaneously transition from one state to another **without consuming an input symbol**.
2. **Multiple Transitions:** From a single state on the same input symbol (or $\lambda$), there may be **zero, one, or multiple** destination states: $\delta: Q \times (\Sigma \cup \{\lambda\}) \to \mathcal{P}(Q)$ (the power set of $Q$).

### Acceptance Rule for NFAs
An NFA accepts a string $w$ **if and only if there exists at least one valid path** from $q_0$ to a state in $F$ that consumes all of $w$.
- Failing paths or crashing branches are ignored as long as **one** accepting path exists.
- If **no** path reaches an accepting state after consuming $w$, the NFA rejects $w$.

### Why Use NFAs?
- NFAs are **unpredictable** to execute directly in simple code without backtracking/simulation, **but** they are **far easier to construct** from regular expressions (especially for `|`, `*`, and `+`).
- **Kleene's Theorem / Equivalence:** Every NFA has an **equivalent DFA** that accepts the exact same language. (If an NFA has $n$ states, its equivalent DFA can have up to $2^n$ states in the worst case.)

---

## 4. Converting NFA to DFA: Subset Construction

### 4.1 Without $\lambda$-Transitions
1. Start with DFA state $A = \{q_0\}$ (the NFA's start state).
2. For each unprocessed DFA state $S$ and each input symbol $a \in \Sigma$:
   - Find the union of all NFA states reachable from any $q \in S$ on input $a$:
     $$S' = \bigcup_{q \in S} \delta(q, a)$$
   - If $S'$ is non-empty and not yet in the DFA state list, add it as a new DFA state.
3. **Lazy creation:** Only create DFA states that are actually reachable (do not enumerate all $2^{|Q|}$ subsets).
4. **Accepting states:** Any DFA state $S$ containing at least one NFA accepting state ($S \cap F_{\text{NFA}} \ne \emptyset$) is an accepting state in the DFA.

### 4.2 $\lambda$-Closure ($\lambda\text{-closure}(S)$)
When the NFA has $\lambda$-transitions, we define:
$$\lambda\text{-closure}(S) = \text{all states reachable from } S \text{ using } \mathbf{0\text{ or more }} \lambda\text{-transitions only.}$$
*(Note: A state is always in its own $\lambda$-closure!)*

### 4.3 Subset Construction with $\lambda$-Transitions
1. **Initial DFA State:** $A = \lambda\text{-closure}(\{q_0\})$.
2. **For each DFA state $S$ and each $a \in \Sigma$:**
   - Compute $\text{move}(S, a) = \bigcup_{q \in S} \delta(q, a)$.
   - Take the $\lambda$-closure of the result:
     $$\delta_{\text{DFA}}(S, a) = \lambda\text{-closure}(\text{move}(S, a))$$
   - If this resulting set is non-empty and new, add it as a new DFA state.
3. **Accepting States:** Any DFA state $S$ such that $S \cap F_{\text{NFA}} \ne \emptyset$.

---

## 5. Converting Regular Expressions to NFAs (and DFAs)

To compile a Regular Expression into an executable DFA, we use a two-stage pipeline:
$$\text{Regular Expression} \xrightarrow{\text{Decomposition (Thompson's)}} \text{NFA} \xrightarrow{\text{Subset Construction}} \text{DFA}$$

### 5.1 Graphical Decomposition Rules (Thompson-style Construction)
Begin with a start state, an accepting state, and a **placeholder** for the entire RE between them:
`--> (start) --[ RE ]--> ((accept))`

Repeatedly replace placeholders from **outermost operator inward** (respecting precedence: `()` > `*`/`+` > concat > `|`) until only primitive symbols remain:

1. **Primitive ($a \in \Sigma$ or $\lambda$):**
   `--> (q1) --a--> (q2)`
2. **Concatenation ($R_1 R_2$):**
   `--> (q1) --[ R1 ]--> (q_mid) --[ R2 ]--> (q2)`
3. **Alternation ($R_1 \mid R_2$):**
   Split with $\lambda$-transitions to two parallel branches, then rejoin with $\lambda$-transitions:
   ```
           /--λ--> ( ) --[ R1 ]--> ( ) --λ--\
   --> (q1)                                  (q2)
           \--λ--> ( ) --[ R2 ]--> ( ) --λ--/
   ```
4. **Positive Closure ($R_1^+$):**
   Must pass through $R_1$ at least once, with a $\lambda$-loop back to repeat:
   ```
   --> (q1) --λ--> ( ) --[ R1 ]--> ( ) --λ--> (q2)
                    ^               |
                    \-------λ-------/
   ```
5. **Kleene Closure ($R_1^*$):**
   Same as $R_1^+$, plus a **bypass $\lambda$-transition** from $q_1$ directly to $q_2$ (for $0$ occurrences):
   ```
           /----------------λ----------------\
           |                                 v
   --> (q1) --λ--> ( ) --[ R1 ]--> ( ) --λ--> (q2)
                    ^               |
                    \-------λ-------/
   ```

> **Course Example (`(a|b)*`):**
> Decomposing `(a|b)*` creates an 8-state NFA (with $\lambda$-bypass, $\lambda$-loop, and parallel `a` and `b` branches). Running Subset Construction yields:
> - $A = \lambda\text{-closure}(\{1\}) = \{1, 2, 3, 6, 7\}$ (Accepting, since $6 \in A$)
> - On `a`: $B = \{2, 3, 4, 5, 6, 7\}$ (Accepting)
> - On `b`: $C = \{2, 3, 5, 6, 7, 8\}$ (Accepting)
> Every state is accepting and every input is defined — matching all strings in $\{a, b\}^*$.

---

## 6. C++ Implementation: DFA Simulator (Assignment 2, Part 2)

### 6.1 Input File Format (via `stdin` redirection: `./app < test1.txt`)
```text
Ends in a           // Line 1: Comment (discarded)
2                   // Line 2: Number of states
S a, A              // Transitions: <fromState> <symbol>, <toState>
S b, S
A a, A
A b, S
F: A                // Final states (F is never a state name)
aba                 // Test strings (one per line until EOF)
aab
```

### 6.2 Data Structure Design (`DFA.h`)
A **transition table** using STL `std::map` and `std::set` provides $O(\log n)$ lookup without wasting space on sparse 2D arrays:

```cpp
#include <map>
#include <set>
#include <string>
#include <utility>

class DFA {
private:
    char initialState;
    std::set<char> finalStates;
    std::map<std::pair<char, char>, char> transitions; // (fromState, symbol) -> toState

public:
    DFA() : initialState('\0') {}

    void addTransition(char fromState, char inputSymbol, char toState) {
        if (initialState == '\0') {
            initialState = fromState; // First transition defines start state
        }
        transitions[std::make_pair(fromState, inputSymbol)] = toState;
    }

    void addFinalState(char stateName) {
        finalStates.insert(stateName);
    }

    bool checkString(const std::string& s) const {
        char currentState = initialState;
        for (char inputSymbol : s) {
            auto key = std::make_pair(currentState, inputSymbol);
            if (transitions.count(key) == 0) {
                return false; // Undefined transition -> crash / reject
            }
            currentState = transitions.at(key); // Use .at() to preserve const-correctness
        }
        return finalStates.count(currentState) > 0;
    }
};
```

### 6.3 Key C++ Engineering Takeaways from Lecture
- **Const-correctness:** `checkString(const std::string& s) const` passes `s` by `const` reference (avoids copying) and marks the method `const`.
- **Why `.at()` instead of `operator[]`:** `std::map::operator[]` inserts a default element if the key is missing (mutating the map), which fails to compile inside a `const` method. Always check `.count(key)` or `.find(key)` first, then use `.at(key)`.
- **Parsing shortcut:** Since input files are guaranteed well-formed with single-character state names, fixed-index extraction works cleanly (`line[0]` = fromState, `line[2]` = symbol, `line[5]` = toState; final states start at `line[3]` stepping by `3`).
