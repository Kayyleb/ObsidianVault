# 05 — Pushdown Automata and CFG Equivalence

> **Course Context:** CST 229 (Week 6) — Pushdown Automata (PDAs), Stack & Input Tape Mechanics, Deterministic vs. Non-Deterministic PDAs, CFG-to-PDA Conversion, and C++ DPDA Simulator (Assignment 3).

---

## 1. Pushdown Automata (PDA) Architecture

A **Pushdown Automaton (PDA)** is a finite state machine augmented with a **LIFO stack** (limited memory) and an **infinite read-only input tape**.

### 1.1 Components
1. **Input Alphabet ($\Sigma$):** Finite set of input symbols.
2. **Input Tape:** Infinite to the right; holds the input string followed by infinite **blanks** ($\Delta$).
3. **Stack Alphabet ($\Gamma$ / $\tau$):** Finite set of symbols that can be pushed onto the **pushdown stack** (initially empty; popping an empty stack returns $\Delta$).
4. **Finite Set of States ($Q$):** Includes a unique start state, plus five specialized state types (in the CST 229 / Cohen graphical model):
   - **START:** Entry point.
   - **ACCEPT:** Immediately halts and **accepts** (even if unread input or stack items remain).
   - **REJECT:** Immediately halts and **rejects**.
   - **PUSH ($X$):** Pushes symbol $X \in \tau$ onto the top of the stack, then follows the outgoing edge.
   - **POP:** Pops the top symbol from the stack (or $\Delta$ if empty) and branches along the matching transition.
   - **READ:** Consumes the next symbol from the input tape (or $\Delta$ if past the end) and branches along the matching transition.

> **Crash Rule:** Just like a Finite Automaton, if a **READ** or **POP** state encounters a symbol with **no matching outgoing transition**, the PDA **crashes and rejects** the string.

*(Standard 6-tuple/7-tuple textbook definition: $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ where $\delta: Q \times (\Sigma \cup \{\lambda\}) \times \Gamma \to \mathcal{P}(Q \times \Gamma^*)$.)*

---

## 2. Tracing a PDA: $L = \{a^n b^n \mid n \ge 0\}$

**Machine Logic:**
1. `READ` input:
   - On `a`: `PUSH a` onto stack, loop back to `READ`.
   - On $\Delta$ (empty input): `POP` — if $\Delta$ (stack empty), go to `ACCEPT`.
   - On `b`: go to `POP` (expect `a` on stack).
2. In the `POP`–`READ` loop for `b`'s:
   - `POP` an `a`, then `READ` next input:
     - On `b`: loop back to `POP`.
     - On $\Delta$ (end of input): `POP` — if $\Delta$ (stack also empty), go to `ACCEPT`.

### Trace Comparison
| Input | Step-by-Step Behavior | Result |
|---|---|---|
| `aabb` | Read `a` (push `a`), read `a` (push `a`); read `b` (pop `a`), read `b` (pop `a`); read $\Delta$, pop $\Delta$ | **ACCEPT** |
| `aaab` | Pushes 3 `a`'s; reads `b` (pops 1 `a`); reads $\Delta$, pops `a` (no transition for `a` at final `POP`) | **CRASH / REJECT** (too many `a`'s) |
| `abb` | Pushes 1 `a`; reads `b` (pops `a`); reads `b`, pops $\Delta$ (no transition for $\Delta$ in `b`-loop) | **CRASH / REJECT** (too few `a`'s) |

---

## 3. Deterministic PDA (DPDA) vs. Non-Deterministic PDA (NPDA)

- **Deterministic PDA (DPDA):** At most one valid transition for every state/input/stack combination; no $\lambda$-transitions.
- **Non-Deterministic PDA (NPDA):** Allows $\lambda$-transitions and multiple outgoing transitions for the same symbol. Accepts if **at least one** path reaches `ACCEPT`.

### Critical Difference from Finite Automata!
For Finite Automata, $\text{NFA} \equiv \text{DFA}$ (every NFA can be converted to a DFA).
For Pushdown Automata:
$$\textbf{DPDA} \subsetneq \textbf{NPDA}$$
**NPDAs are strictly more powerful than DPDAs!**
- **Example (Even/Odd Palindromes $L = \{w w^R\}$):** A PDA cannot know the length of the input tape in advance to find the midpoint. An **NPDA** solves this by using a $\lambda$-transition to *non-deterministically guess* the midpoint (switching from pushing symbols to popping and matching them). No DPDA can recognize general palindromes (though deterministic palindromes with a center marker like $w c w^R$ *can* be recognized by a DPDA).

---

## 4. Equivalence of CFGs and PDAs

**Fundamental Theorem:** A language is **Context-Free** if and only if it is accepted by some **(Non-Deterministic) Pushdown Automaton**.
- Every CFG $\to$ equivalent NPDA (simulates a **top-down leftmost derivation** on the stack).
- Every NPDA $\to$ equivalent CFG.

### 4.1 Algorithm: Converting a CFG to a Top-Down PDA
1. **Stack alphabet ($\tau$):** All non-terminals $V$ and terminals $\Sigma$ of the CFG.
2. **Start:** `PUSH` the grammar's start symbol $S$ onto the stack, then enter a central `POP` state.
3. **Central `POP` state transitions:**
   - **If a non-terminal $A$ is popped:** For each production $A \to \alpha$:
     - If $\alpha$ is a single terminal $t$: transition to `READ(t)` $\to$ loop back to `POP`.
     - If $\alpha$ is a string of symbols $X_1 X_2 \dots X_k$: `PUSH` the symbols onto the stack in **reverse order** ($X_k$, then $\dots$, then $X_1$ so $X_1$ is on top!), then loop back to `POP`.
     - *(If multiple productions exist for $A$, this creates non-deterministic branches!)*
   - **If a terminal $t$ is popped:** Transition to `READ(t)` (must match input) $\to$ loop back to `POP`.
   - **If $\Delta$ is popped (stack empty):** Transition to `READ($\Delta$)` — if input is also $\Delta$, go to `ACCEPT`.

*Example Trace (`S -> S + S | S * S | id` on `id + id * id`):*
Push `S` $\to$ Pop `S`, choose `S + S` (push `S`, `+`, `S`) $\to$ Pop `S`, choose `id` (read `id`) $\to$ Pop `+` (read `+`) $\to$ Pop `S`, choose `S * S` $\to$ Pop `S`, read `id` $\to$ Pop `*`, read `*` $\to$ Pop `S`, read `id` $\to$ Pop $\Delta$, read $\Delta$ $\to$ **ACCEPT**.

---

## 5. C++ Implementation: DPDA Simulator (Assignment 3, Part 2)

### 5.1 Input File Format
```text
a^n b^n             // Comment
4                   // Number of states
S read a, A         // <fromState> <action> <dataChar>, <toState>
S read z, F         // 'z' represents Delta (end of input or empty stack)
A push a, S
...
aabb                // Test strings (lowercase; 'F' is always the accept state)
```
- **Actions:** `read` (check input tape), `push` (push `dataChar` onto stack), `pop` (pop stack and check `dataChar`).
- **Rule:** Every state has **one fixed action** (`read`, `push`, or `pop`), and `F` is always the final accepting state.

### 5.2 Data Structures (`PDA.h`)
Extend the `DFA` transition-table pattern by adding a `stateActions` map, plus a `std::stack<char>` (and input index/queue) inside `checkString`:

```cpp
#include <map>
#include <stack>
#include <string>
#include <utility>

class PDA {
private:
    char initialState;
    char finalStateName; // 'F'
    char deltaChar;      // 'z'
    std::map<char, std::string> stateActions;          // state -> "read" | "push" | "pop"
    std::map<std::pair<char, char>, char> transitions; // (state, dataChar) -> nextState

public:
    PDA(char finalName = 'F', char delta = 'z')
        : initialState('\0'), finalStateName(finalName), deltaChar(delta) {}

    void addTransition(char fromState, const std::string& action, char dataChar, char toState) {
        if (initialState == '\0') initialState = fromState;
        stateActions[fromState] = action;
        transitions[std::make_pair(fromState, dataChar)] = toState;
    }

    bool checkString(const std::string& s) const {
        char currentState = initialState;
        std::stack<char> stk;
        size_t idx = 0;

        while (currentState != finalStateName) {
            if (stateActions.count(currentState) == 0) return false;
            const std::string& action = stateActions.at(currentState);

            char lookupChar = deltaChar;
            if (action == "read") {
                lookupChar = (idx < s.size()) ? s[idx++] : deltaChar;
            } else if (action == "pop") {
                if (!stk.empty()) {
                    lookupChar = stk.top();
                    stk.pop();
                } else {
                    lookupChar = deltaChar;
                }
            } else if (action == "push") {
                // Find the single outgoing transition for this push state
                bool found = false;
                for (const auto& kv : transitions) {
                    if (kv.first.first == currentState) {
                        stk.push(kv.first.second);
                        currentState = kv.second;
                        found = true;
                        break;
                    }
                }
                if (!found) return false;
                continue;
            }

            auto key = std::make_pair(currentState, lookupChar);
            if (transitions.count(key) == 0) return false;
            currentState = transitions.at(key);
        }
        return true;
    }
};
```

> **Parsing Tip from Lecture:** In `main()`, the transition loop stops when `islower(line[0])` (test strings start with lowercase `a`/`b`, while states are uppercase). Because `getline` already read the first test string to detect the transition-to-string boundary, use a **`do { ... } while (getline(cin, line));`** loop so the first test string is not skipped!
