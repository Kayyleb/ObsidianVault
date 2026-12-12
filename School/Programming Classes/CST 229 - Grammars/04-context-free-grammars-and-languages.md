# 04 — Context-Free Grammars and Languages

> **Course Context:** CST 229 (Week 5) — Syntax vs. Semantics, Context-Free Grammars (CFGs), Derivations, Parse Trees, Ambiguity & Operator Precedence, Chomsky Normal Form (CNF), and Context-Free Languages (CFLs).

---

## 1. Syntax vs. Semantics

In programming languages:
- **Syntax:** The structural rules that determine whether a sequence of tokens is a *valid* sentence (e.g., `type identifier ;` or `x * y + z`).
- **Semantics:** The *meaning* of a valid sentence (e.g., `x * y + z` vs. `a * b + c` have identical syntax but different semantics; likewise, operator precedence changes meaning).

A **Context-Free Grammar (CFG)** formally defines the **syntax** of a language as a **generative grammar**.

---

## 2. Context-Free Grammar (CFG) Definition

### 2.1 Formal 4-Tuple
A CFG is a 4-tuple $G = (V, \Sigma, R, S)$ where:
- $V$: Finite set of **non-terminals** (variables / syntactic placeholders, conventionally **UPPERCASE** like `S`, `E`, `T`, `F`).
- $\Sigma$: Finite set of **terminals** (actual symbols/tokens in the language, conventionally **lowercase** or special symbols like `a`, `b`, `+`, `*`, `id`; $V \cap \Sigma = \emptyset$).
- $R$: Finite set of **production rules** of the form $A \to \alpha$, where $A \in V$ (a single non-terminal) and $\alpha \in (V \cup \Sigma)^*$.
- $S \in V$: Unique **start symbol** (conventionally the left-hand side of the first production).

### 2.2 Production Shorthand & $\lambda$-Productions
- Multiple productions for the same non-terminal can be combined with `|`:
  $$E \to E + E \mid E * E \mid i$$
- **$\lambda$-Productions** ($A \to \lambda$): Allow a non-terminal to be erased (making parts of a sentence optional or terminating recursion).

---

## 3. Derivations and Parse Trees

### 3.1 Derivations
A **derivation** is a step-by-step sequence of applying production rules, starting from $S$, until only **terminals** remain.
- **Leftmost Derivation:** At every step, replace the **leftmost** non-terminal.
- **Rightmost Derivation:** At every step, replace the **rightmost** non-terminal.

*Example* using $E \to E + E \mid E * E \mid i$ to derive `i * i + i`:
- **Leftmost:**
  $$E \Rightarrow \underline{E} + E \Rightarrow \underline{E} * E + E \Rightarrow i * \underline{E} + E \Rightarrow i * i + \underline{E} \Rightarrow i * i + i$$
- **Rightmost:**
  $$E \Rightarrow E + \underline{E} \Rightarrow E + i \Rightarrow \underline{E} * E + i \Rightarrow E * \underline{E} + i \Rightarrow \underline{E} * i + i \Rightarrow i * i + i$$

### 3.2 Parse Trees
A **parse tree** is the graphical representation of a derivation:
- **Root:** Start symbol $S$.
- **Interior nodes:** Non-terminals.
- **Leaves:** Terminals (or $\lambda$).
- **Reading the sentence:** Perform a **left-to-right depth-first traversal** of the leaves.

---

## 4. Ambiguity and Removing Ambiguity

### 4.1 Definition of Ambiguity
A grammar $G$ is **ambiguous** if there exists at least one sentence $w \in L(G)$ that has **two or more distinct leftmost derivations** (equivalently, two or more distinct rightmost derivations, or two or more distinct parse trees).

### 4.2 Why Ambiguity Matters in Compilers
In $E \to E + E \mid E * E \mid i$, the string `i + i * i` has two distinct parse trees:
1. `i + (i * i)` — multiplication binds tighter (correct arithmetic precedence).
2. `(i + i) * i` — addition happens first (wrong precedence!).

Even though both trees yield `i + i * i`, the **tree structure dictates evaluation order (semantics)**, which is unacceptable for a compiler.

### 4.3 Unambiguous Expression Grammar (Encoding Precedence)
To enforce standard arithmetic precedence (`()` > `*`, `/` > `+`, `-`) and left-associativity, stratify the grammar into **Expression ($E$)**, **Term ($T$)**, and **Factor ($F$)**:

$$\begin{aligned}
E &\to E + T \mid E - T \mid T \\
T &\to T * F \mid T / F \mid F \\
F &\to (E) \mid i
\end{aligned}$$

- **Lowest precedence** (`+`, `-`) is closest to the root ($E$).
- **Higher precedence** (`*`, `/`) is deeper in the tree ($T$).
- **Highest precedence** (`(E)`, `i`) is at the bottom ($F$).
- **Left-recursion** ($E \to E + T$) enforces left-to-right associativity.

---

## 5. Chomsky Normal Form (CNF)

### 5.1 Definition
A CFG is in **Chomsky Normal Form (CNF)** if every production rule has one of only two forms:
1. $A \to BC$ (one non-terminal produces **exactly two** non-terminals, neither being $S$ if $S \to \lambda$ is allowed)
2. $A \to a$ (one non-terminal produces **one** terminal)
*(Plus optionally $S \to \lambda$ if $\lambda \in L(G)$.)*

### 5.2 Conversion Steps (Public/Textbook Reference)
Every CFG can be converted to an equivalent CNF grammar via four steps:
1. **START:** Add a new start symbol $S_0 \to S$.
2. **TERM / $\lambda$-removal:** Eliminate $\lambda$-productions ($A \to \lambda$, for $A \ne S_0$) by adding combinations where $A$ is omitted.
3. **UNIT removal:** Eliminate unit productions ($A \to B$).
4. **BIN & Terminal isolation:** Replace terminals inside longer RHS with new non-terminals ($X_a \to a$), and break any RHS of length $\ge 3$ into binary rules ($A \to B C_1$, $C_1 \to D E$, etc.).

**Why use CNF?** While awkward for humans to read, CNF guarantees every parse tree is a **binary tree**, which is essential for **mathematical proofs** (such as the CFL Pumping Lemma) and parsing algorithms like **CYK** ($O(n^3)$).

---

## 6. Context-Free Languages (CFL) & Key Examples

A language is **context-free** if it can be generated by some CFG.
- **Hierarchy:** Every **regular language** is also **context-free** ($\text{Regular} \subsetneq \text{CFL}$), because any DFA/NFA can be written as a right-linear CFG. However, many CFLs are **not** regular.

### Classic Non-Regular CFL Examples
1. **$L = \{a^n b^n \mid n \ge 0\}$:**
   $$S \to aSb \mid \lambda$$
   *(Every $a$ added on the left forces a matching $b$ on the right.)*
2. **Palindromes over $\{a, b\}$:**
   $$S \to aSa \mid bSb \mid a \mid b \mid \lambda$$
   - Choosing $\lambda$ produces **even-length** palindromes; choosing $a$ or $b$ produces **odd-length** palindromes.
3. **Balanced Parentheses:**
   $$S \to (S)S \mid \lambda \quad \text{or} \quad S \to (S) \mid SS \mid \lambda$$
   *(Handles both nested `((()))` and sequential `()()` parentheses.)*
4. **Unequal counts $\{a^m b^n \mid m \ne n\}$** *(Assignment 4, Problem 4)*:
   Split into two cases: more $a$'s than $b$'s ($m > n$), or more $b$'s than $a$'s ($m < n$):
   $$\begin{aligned}
   S &\to X \mid Y \\
   X &\to aX \mid aA \quad &\text{(at least one extra } a\text{)} \\
   Y &\to Yb \mid Ab \quad &\text{(at least one extra } b\text{)} \\
   A &\to aAb \mid \lambda \quad &\text{(balanced } a^k b^k\text{)}
   \end{aligned}$$