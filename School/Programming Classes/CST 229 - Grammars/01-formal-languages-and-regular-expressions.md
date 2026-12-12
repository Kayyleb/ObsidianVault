# 01 — Formal Languages and Regular Expressions

> **Course Context:** CST 229 (Week 2) — Foundations of Formal Languages, Alphabets, Strings, Closures, Testers vs. Generators, Regular Expressions, and Compiler Lexing.

---

## 1. Course Overview & Historical Context

Formal language theory sits at the intersection of **mathematical logic**, **computation theory**, and **linguistics**:

- **Alan Turing** (1936) formalized the notion of an algorithm via the *Turing Machine*, which required a precise language to specify computational procedures.
- **Noam Chomsky** (1950s) developed mathematical models of human language structure called **formal grammars**, which later gave rise to the **Chomsky Hierarchy** (Regular → Context-Free → Context-Sensitive → Recursively Enumerable).
- Combining formal grammars with Turing's models of computation produced the theoretical foundation for all modern **programming languages and compilers**.

The progression of the course moves from the **simplest** languages and machines to the **most powerful**:

| Language Class | Generator / Definition | Recognizer (Machine) |
|---|---|---|
| **Regular Languages** | Regular Expressions (RE) | Finite Automata (DFA / NFA) |
| **Context-Free Languages (CFL)** | Context-Free Grammars (CFG) | Pushdown Automata (PDA) |
| **Recursively Enumerable (re) / Turing-Recognizable** | Unrestricted Grammars | Turing Machines (TM) |

> **Acronym Note:** Capital **RE** stands for *Regular Expression*, whereas lowercase **r.e.** (or *re*) stands for *Recursively Enumerable* (a Turing-recognizable language).

---

## 2. Alphabets, Strings, and Basic Operations

### 2.1 Alphabet ($\Sigma$)
An **alphabet**, denoted $\Sigma$, is a **finite, non-empty set of symbols** (sometimes called *letters*).
- **Examples:**
  - English lowercase alphabet: $\Sigma = \{a, b, c, \dots, z\}$
  - Binary alphabet: $\Sigma = \{0, 1\}$
  - Course problem alphabet: $\Sigma = \{a, b\}$

### 2.2 Strings and the Empty String ($\lambda$)
A **string** (or *word* / *sentence*) over $\Sigma$ is a finite sequence of symbols chosen from $\Sigma$ written side by side.
- **Empty string ($\lambda$):** The unique string containing zero symbols.
  - *Notation:* CST 229 uses lowercase $\lambda$ (the textbook by Cohen uses capital $\Lambda$; many other texts such as Sipser or Hopcroft & Ullman use $\varepsilon$).
  - **Important distinction:** $\lambda$ is **not** `null` and **not** the empty set $\emptyset$. It is a valid string that exists and has length $0$.

### 2.3 String Operations
1. **Concatenation:** Joining two strings $w_1$ and $w_2$ end-to-end to form $w_1 w_2$.
   - Example: If $w_1 = aa$ and $w_2 = bb$, then $w_1 w_2 = aabb$.
   - **Identity element:** Concatenating any string $w$ with $\lambda$ leaves $w$ unchanged: $w\lambda = \lambda w = w$. (Concatenating $\lambda$ does *not* insert a space; a space requires an explicit space symbol in $\Sigma$.)
   - **Closure warning:** If $w_1 \in L$ and $w_2 \in L$, it is **not** automatically true that $w_1 w_2 \in L$ (e.g., two valid English words jammed together do not necessarily form a valid English word).
2. **Length ($|w|$):** The number of symbols in string $w$.
   - $|aaa| = 3$
   - $|\lambda| = 0$
3. **Exponentiation ($w^n$):** Shorthand for repeated concatenation ($n$ copies of $w$, **not** arithmetic multiplication).
   - $a^3 = aaa$, $a^0 = \lambda$.
   - In language generators such as $L = \{a^{2n} \mid n \ge 1\} = \{aa, aaaa, aaaaaa, \dots\}$, $a^{2n}$ means $2n$ concatenated $a$'s.

---

## 3. Sets, Closures, and Factoring

### 3.1 Kleene Closure ($S^*$) and Positive Closure ($S^+$)
Named after mathematician Stephen Cole Kleene:

- **Kleene Closure ($S^*$):** The set of all possible strings formed by concatenating **zero or more** strings from $S$ (always includes $\lambda$).
  $$S^* = \bigcup_{i=0}^{\infty} S^i = \{\lambda\} \cup S \cup S^2 \cup S^3 \cup \dots$$
  - Example: If $S = \{a\}$, then $S^* = \{\lambda, a, aa, aaa, aaaa, \dots\}$ (infinite).
  - **Edge case:** $\{\lambda\}^* = \{\lambda\}$ — the Kleene closure of the empty string alone is **finite** (size 1), because $\lambda$ concatenated with itself is still $\lambda$.
  - **Empty set edge case:** $\emptyset^* = \{\lambda\}$ (zero concatenations yields $\lambda$).

- **Positive Closure ($S^+$):** The set of all possible strings formed by concatenating **one or more** strings from $S$ (excludes $\lambda$ unless $\lambda \in S$).
  $$S^+ = \bigcup_{i=1}^{\infty} S^i = S \cup S^2 \cup S^3 \cup \dots$$
  - Relationship: $S^* = S^+ \cup \{\lambda\}$, and if $\lambda \notin S$, then $S^+ = S^* - \{\lambda\}$.

### 3.2 Factoring
**Factoring** is the process of breaking a string into substrings (factors) to test whether it belongs to a language defined by concatenation or closure.
- Example: Let $S = \{a, ab\}$ and $L = S^*$.
  - Is $abaab \in L$?
  - Attempt 1: $(ab)(a)(ab)$ — all three factors are in $S$, so **yes**, $abaab \in L$.
  - Attempt 2: $(a)(ba)(ab)$ — fails because $ba \notin S$.
- **Key Warning:** Factorings are **not necessarily unique**. A string may have invalid factorings even when a valid factoring exists, so you may need to check multiple factorings.

---

## 4. Language Definitions: Finite vs. Infinite, Testers vs. Generators

A **formal language** $L$ over an alphabet $\Sigma$ is any subset of $\Sigma^*$ ($L \subseteq \Sigma^*$).

- **Finite Languages:** Can be defined exhaustively by listing every valid sentence.
  - Example: Let $L_{letters} = \{A\text{–}Z, a\text{–}z\}$ ($52$ symbols) and $D = \{0\text{–}9\}$ ($10$ symbols).
    - $L_{letters} \cup D$ has $52 + 10 = 62$ strings (finite).
    - $L_{letters} D$ (concatenation) has $52 \times 10 = 520$ strings of length 2 (finite).
- **Infinite Languages:** Cannot be listed exhaustively; must be defined finitely using rules/operators (such as $S^*$ or $S^+$).
  - Example: $L_{letters}(L_{letters} \cup D)^*$ generates all strings starting with a letter followed by zero or more letters or digits (infinite).
  - Example: $D^+$ generates all non-empty digit strings (infinite, excludes $\lambda$).

### Testers (Acceptors) vs. Generators
| Concept | Role | Examples |
|---|---|---|
| **Generator** | Produces valid strings in the language | Regular Expressions, Formal Grammars |
| **Tester / Acceptor** | Takes a string as input and answers **Yes (Accept)** or **No (Reject)** | Finite Automata (DFA/NFA), PDAs, Turing Machines |

A central theme of the course is **equivalence between languages and machines**: converting a *generator* (e.g., an RE or CFG) into an *acceptor* (e.g., a DFA or PDA) so a computer can test membership.

---

## 5. Regular Expressions (RE) and Regular Languages

### 5.1 Formal Inductive Definition
Given an alphabet $\Sigma$:
1. **Primitives:** $\lambda$ and every symbol $a \in \Sigma$ are regular expressions (and $\emptyset$ in formal texts).
2. **Inductive Rules:** If $R_1$ and $R_2$ are regular expressions, then so are:
   - **Alternation (Union):** $R_1 \mid R_2$ (also written $R_1 + R_2$ in some textbooks)
   - **Concatenation:** $R_1 R_2$
   - **Kleene Closure:** $R_1^*$ (zero or more)
   - **Positive Closure:** $R_1^+$ (one or more — syntactic sugar for $R_1 R_1^*$)
   - **Grouping:** $(R_1)$

> **Minimalist Course Rule:** Real-world regex libraries (Python, JS, C++ `<regex>`) add conveniences like `?`, `[a-z]`, `\d`, `{n,m}`, anchors, and backreferences. In CST 229 theory/assignments, **only** `*`, `+`, `|`, concatenation, and `()` are permitted. (Note: modern regex backreferences can even match non-regular languages, whereas mathematical REs define *strictly* regular languages.)

### 5.2 Operator Precedence (Highest to Lowest)
1. **Parentheses / Grouping:** `(...)`
2. **Closures:** `*` and `+` (bind to the item immediately to their left)
3. **Concatenation:** `R1 R2`
4. **Alternation (Or):** `|`

*Example:* `a | b*` means `a | (b*)` (either a single `a`, or zero or more `b`'s, which includes $\lambda$), **not** `(a | b)*`.

### 5.3 Regular Language Definition
- A language $L$ is **regular** if and only if there exists a regular expression that describes it (equivalently, a Finite Automaton that recognizes it).
- Regular languages are the **simplest** class in the Chomsky Hierarchy.

### 5.4 Worked Examples ($\Sigma = \{a, b\}$)
| Regular Expression | Language Description | Sample Strings |
|---|---|---|
| `(a\|b)(a\|b)` | All strings of length exactly 2 | `aa`, `ab`, `ba`, `bb` (finite, 4 strings) |
| `(a\|b)*` | All strings over $\{a, b\}$ in any order | $\lambda$, `a`, `b`, `aba`, `bbab`, ... |
| `a \| b*` | Single `a` or zero or more `b`'s | $\lambda$, `a`, `b`, `bb`, `bbb`, ... |
| `a \| a*b` | Single `a`, or zero or more `a`'s followed by one `b` | `a`, `b`, `ab`, `aab`, `aaab`, ... |
| `a+b` | One or more `a`'s followed by one `b` | `ab`, `aab`, `aaab`, ... (no `b`, no $\lambda$) |
| `(aaa \| b)*` | All strings where `a`'s appear in clumps of multiples of 3 | $\lambda$, `b`, `aaa`, `baaa`, `aaabaaa`, ... |

> **Minimality Tip (from Assignment 1):** Multiple distinct regular expressions can define the exact same language (e.g., `(aaa | b)*` vs. `(lambda | aaa)(aaa | b*)*`). Strive for minimal, clean expressions without redundant nested closures.

---

## 6. Practical Application: Compiler Lexical Analysis (Lexing)

In a compiler's **first stage (lexical analysis / scanning)**, raw source code characters are grouped into **lexemes** and classified into **tokens**:
- **Lexeme:** The actual character sequence (e.g., `42`, `foo`, `;`, `int`).
- **Token:** The category/type of that lexeme (e.g., `NUMBER`, `IDENTIFIER`, `SEMICOLON`, `KEYWORD`).

The set of all valid tokens/words in a programming language is a **regular language**, definable with regular expressions:
- **Keywords:** `int | float | double | ...`
- **Punctuation / Operators:** `;` or `= | + | * | /`
- **Identifiers (C++ style):** Let $L = \{A\text{–}Z, a\text{–}z\}$ and $D = \{0\text{–}9\}$:
  $$(L \mid \_)(L \mid D \mid \_)^*$$
  Starts with a letter or underscore, followed by zero or more letters, digits, or underscores.

---

## 7. Quick Self-Check Questions
1. Why is $\lambda^*$ finite while $\{a\}^*$ is infinite?
2. What is the difference between `(a|b)*` and `a*|b*`? Give a string in one that is not in the other.
3. Write a regular expression over $\{a, b\}$ for all strings containing **at least one** `a` and **at least one** `b` (in either order).
   - *Hint:* `(a|b)* a (a|b)* b (a|b)* | (a|b)* b (a|b)* a (a|b)*`.
