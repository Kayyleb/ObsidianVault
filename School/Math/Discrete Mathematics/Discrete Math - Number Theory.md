---
tags:
  - school/math/discrete
aliases:
  - "number_theory_notes"
---
[[Discrete]]
# Number Theory Study Notes
### Divisibility, Modular Arithmetic, GCD/LCM, Euclidean Algorithm, Congruences

---

## 1. Divisibility

### Definition
$a \mid b$ ("$a$ divides $b$") means there exists an integer $k$ such that
$$b = a \cdot k$$

**⚠️ The single most common mistake:** The letter on the **left** of the bar is the **divisor**, the letter on the **right** is the **multiple**.
- $a \mid b \;\Rightarrow\; b = ak$ ✅
- $a \mid b \;\Rightarrow\; a = bk$ ❌ (backwards!)

Read $a \mid b$ as *"$a$ goes into $b$"* or *"$b$ is a multiple of $a$"*.

### Key Properties
Let $a, b, c$ be integers.

| Property | Statement |
|---|---|
| Reflexive | $a \mid a$ (if $a \ne 0$) |
| Transitive | If $a \mid b$ and $b \mid c$, then $a \mid c$ |
| Linearity | If $a \mid b$ and $a \mid c$, then $a \mid (bx + cy)$ for all integers $x,y$ |
| Antisymmetric-ish | If $a \mid b$ and $b \mid a$, then $a = \pm b$ |
| Multiplication | If $a \mid b$, then $a \mid bc$ for any integer $c$ |
| Zero | $a \mid 0$ for every $a \ne 0$; $0 \mid b$ only if $b = 0$ |

### Proving transitivity ($a \mid b$ and $b \mid c$ ⇒ $a \mid c$)
1. Unpack definitions: $b = at$ and $c = bs$ for some integers $s, t$.
2. Substitute: $c = bs = (at)s = a(ts)$.
3. Since $ts$ is an integer, $a \mid c$. ∎

### Proving $a \mid b$ and $b \mid a$ ⇒ $a = \pm b$
1. Write $b = ac$ and $a = bd$.
2. Substitute: $a = bd = (ac)d = acd$, so $a(cd - 1) = 0$.
3. If $a \ne 0$, then $cd = 1$, so $(c,d) = (1,1)$ or $(-1,-1)$.
4. Hence $a = b$ or $a = -b$. ∎

---

## 2. Modular Arithmetic

### Two equivalent definitions of $a \equiv b \pmod{m}$
1. $m \mid (a - b)$ ← **the difference**, not the sum!
2. $a$ and $b$ leave the same remainder when divided by $m$.

**⚠️ Common trap:** it's $a - b$, never $a + b$.

### Arithmetic Rules (crucial)
If $a \equiv b \pmod m$ and $c \equiv d \pmod m$:

| Operation | Result |
|---|---|
| Addition | $a + c \equiv b + d \pmod m$ |
| Subtraction | $a - c \equiv b - d \pmod m$ |
| Multiplication | $ac \equiv bd \pmod m$ |
| Powers | $a^n \equiv b^n \pmod m$ |

**⚠️ Division is NOT free:** you can only "divide" by $c$ if $\gcd(c, m) = 1$, and what you actually do is multiply by $c^{-1} \pmod m$.

### Congruence is an equivalence relation
Reflexive, symmetric, transitive — so it partitions the integers into **residue classes** $[0], [1], \ldots, [m-1]$.

### Checking $n \equiv r \pmod m$
Compute $n - r$ and check if $m$ divides it. Example: is $-34 \equiv 5 \pmod{13}$?
$-34 - 5 = -39 = 13 \cdot (-3)$ ✓ Yes.

### Proving $a \bmod m = b \bmod m$ when $a \equiv b \pmod m$
1. Write $b = qm + r$ with $0 \le r < m$ (division algorithm).
2. From $a \equiv b$: $a = b + mc$ for some integer $c$.
3. So $a = qm + r + mc = (q + c)m + r$, with $0 \le r < m$.
4. Uniqueness of division algorithm ⇒ $r = a \bmod m = b \bmod m$. ∎

---

## 3. Division Algorithm

For any integer $a$ and positive integer $m$, there exist **unique** integers $q$ (quotient) and $r$ (remainder) with
$$a = qm + r, \qquad 0 \le r < m.$$

**Example:** $789 \div 23$ → $789 = 23 \cdot 34 + 7$, so $(q, r) = (34, 7)$.

The uniqueness is what makes "mod" well-defined.

---

## 4. Euclidean Algorithm (Finding GCD)

### The engine
$$\gcd(a, b) = \gcd(b, a \bmod b)$$

Repeat until the remainder is 0. The **last nonzero remainder** is the gcd.

### Example: $\gcd(13671, 1470)$
$$
\begin{aligned}
13671 &= 9 \cdot 1470 + 441 \\
1470 &= 3 \cdot 441 + 147 \\
441 &= 3 \cdot 147 + 0
\end{aligned}
$$
So $\gcd = 147$.

### What is NOT a step
- ❌ $1470 = 1 \cdot 1470 + 0$ (never divide a number by itself)
- ❌ $441 = 441 \cdot 1 + 0$ (same issue)

Every step must be "divide the previous divisor by the previous remainder."

---

## 5. Bézout's Identity / Extended Euclidean

### The theorem
For any integers $a, b$ (not both zero), there exist integers $s, t$ with
$$sa + tb = \gcd(a, b).$$

### How to find $s, t$: back-substitute
1. Run the Euclidean algorithm forward.
2. Solve each equation for the remainder.
3. Starting from the line with the gcd, substitute upward, always keeping the expression as a combination of the two most recent quantities.

### Example: express $\gcd(36, 48) = 12$
Forward: $48 = 1 \cdot 36 + 12$
Solve: $12 = 48 - 1 \cdot 36 = (-1) \cdot 36 + 1 \cdot 48$ ✓

### Longer example: $\gcd(34, 89) = 1$
Forward chain: $89 = 2 \cdot 34 + 21$, $34 = 1 \cdot 21 + 13$, $21 = 1 \cdot 13 + 8$, $13 = 1 \cdot 8 + 5$, $8 = 1 \cdot 5 + 3$, $5 = 1 \cdot 3 + 2$, $3 = 1 \cdot 2 + 1$.

Reverse (each line rewrites $1$ as a combo of *two* numbers, marching upward):
$$
\begin{aligned}
1 &= 3 - 2 \\
&= 3 - (5 - 3) = 2 \cdot 3 - 5 \\
&\;\;\vdots \\
&= 13 \cdot 89 - 34 \cdot 34.
\end{aligned}
$$
So $s = -34$, $t = 13$.

---

## 6. Modular Inverses

### Definition
An **inverse of $a$ modulo $m$** is an integer $s$ with $as \equiv 1 \pmod m$.
We write $s = a^{-1} \pmod m$.

### Existence
$a^{-1} \pmod m$ **exists if and only if $\gcd(a, m) = 1$.**

### How to compute
1. Run extended Euclidean to get $sa + tm = 1$.
2. Then $sa \equiv 1 \pmod m$, so $s$ is the inverse.
3. Reduce $s$ mod $m$ if you want the standard representative in $\{0, 1, \ldots, m-1\}$.

### Example: inverse of 34 mod 89
From above: $-34 \cdot 34 + 13 \cdot 89 = 1$, so $s = -34$.
Standard form: $-34 + 89 = 55$. Check: $34 \cdot 55 = 1870 = 21 \cdot 89 + 1$ ✓

### Example: inverse of 200 mod 1001
$1001 = 5 \cdot 200 + 1$ ⇒ $1 = 1001 - 5 \cdot 200$, so $s = -5 \equiv 996 \pmod{1001}$.

---

## 7. Solving Linear Congruences

### The problem
Solve $ax \equiv b \pmod m$ for $x$.

### Case 1: $\gcd(a, m) = 1$
Multiply both sides by $a^{-1}$:
$$x \equiv a^{-1} b \pmod m.$$
Unique solution mod $m$.

### Example: $2x \equiv 7 \pmod{17}$
Inverse of 2 mod 17 is 9 (since $2 \cdot 9 = 18 \equiv 1$).
Multiply: $x \equiv 9 \cdot 7 = 63 \equiv 12 \pmod{17}$.
Solutions: $\ldots, -5, 12, 29, 46, \ldots$

### Case 2: $\gcd(a, m) = d > 1$
- If $d \nmid b$: **no solutions**.
- If $d \mid b$: divide the whole congruence by $d$ to get $(a/d) x \equiv (b/d) \pmod{m/d}$, then solve with case 1. There will be exactly $d$ solutions mod $m$.

---

## 8. GCD and LCM via Prime Factorization

Suppose $a = p_1^{a_1} p_2^{a_2} \cdots$ and $b = p_1^{b_1} p_2^{b_2} \cdots$ (using **all** primes that appear in either).

### GCD: take the **min** exponent
$$\gcd(a, b) = \prod p_i^{\min(a_i, b_i)}$$

### LCM: take the **max** exponent
$$\operatorname{lcm}(a, b) = \prod p_i^{\max(a_i, b_i)}$$

### The magic identity
$$\boxed{\;a \cdot b = \gcd(a, b) \cdot \operatorname{lcm}(a, b)\;}$$
So $\operatorname{lcm}(a, b) = \dfrac{a b}{\gcd(a, b)}$.

### Worked example
Given product $= 2^7 \cdot 3^8 \cdot 5^2 \cdot 7^{11}$ and gcd $= 2^3 \cdot 3^4 \cdot 5$.
lcm = product / gcd → subtract exponents: $2^{7-3} \cdot 3^{8-4} \cdot 5^{2-1} \cdot 7^{11-0} = 2^4 \cdot 3^4 \cdot 5 \cdot 7^{11}$.

### Another worked example
$a = 2^6 \cdot 3^2 \cdot 5 \cdot 7 \cdot 11 \cdot 13$, $b = 2^{11} \cdot 3^6 \cdot 11^2 \cdot 17$.
- $\gcd = 2^{\min(6,11)} \cdot 3^{\min(2,6)} \cdot 11^{\min(1,2)} = 2^6 \cdot 3^2 \cdot 11$ (drop primes not in both)
- $\operatorname{lcm} = 2^{11} \cdot 3^6 \cdot 5 \cdot 7 \cdot 11^2 \cdot 13 \cdot 17$

---

## 9. Relatively Prime

### Two integers
$a$ and $b$ are **relatively prime** (coprime) if $\gcd(a, b) = 1$.

### More than two integers — two flavors!
Let $a_1, \ldots, a_n$ be integers.

| Term | Meaning |
|---|---|
| **Pairwise relatively prime** | $\gcd(a_i, a_j) = 1$ for **every pair** $i \ne j$ |
| **(Collectively) relatively prime** | $\gcd(a_1, \ldots, a_n) = 1$ — no prime divides all of them |

**Pairwise ⇒ collectively**, but **not the reverse**.

### Classic counterexample
$\{6, 10, 15\}$:
- No single prime divides all three ⇒ collectively relatively prime ✓
- But $\gcd(6, 10) = 2$, so **not** pairwise relatively prime ✗

### How to check "pairwise" quickly
Factor each number. Every pair must share **no prime** in common.

Example: $\{19, 41, 49, 64\}$
- $19$ = prime, $41$ = prime, $49 = 7^2$, $64 = 2^6$.
- Prime sets: $\{19\}, \{41\}, \{7\}, \{2\}$ — all disjoint ⇒ **pairwise** relatively prime ✓

---

## 10. Congruence Techniques for Tests

### Reducing large numbers
To compute $n \bmod m$, subtract multiples of $m$ until you're in $[0, m)$.
- $63 \bmod 17$: $63 - 3 \cdot 17 = 63 - 51 = 12$.
- For negatives, add $m$ until positive: $-5 \bmod 17 = -5 + 17 = 12$.

### Fast exponentiation mod $m$ (repeated squaring)
To compute $a^n \bmod m$:
1. Write $n$ in binary.
2. Repeatedly square $a$ mod $m$, multiplying into the answer whenever the corresponding bit is 1.

Example: $3^{13} \bmod 7$. $13 = 1101_2$.
- $3^1 = 3$, $3^2 = 9 \equiv 2$, $3^4 \equiv 2^2 = 4$, $3^8 \equiv 4^2 = 16 \equiv 2$.
- $3^{13} = 3^{8+4+1} = 2 \cdot 4 \cdot 3 = 24 \equiv 3 \pmod 7$.

---

## 11. Bonus Theorems (often on tests)

### Fermat's Little Theorem
If $p$ is prime and $\gcd(a, p) = 1$:
$$a^{p-1} \equiv 1 \pmod p.$$
Equivalently, $a^p \equiv a \pmod p$ for **all** integers $a$.

**Use:** quickly reduce huge exponents. To find $2^{100} \bmod 7$: since $2^6 \equiv 1$, $2^{100} = 2^{96} \cdot 2^4 = (2^6)^{16} \cdot 16 \equiv 1 \cdot 2 = 2 \pmod 7$.

### Euler's Theorem (generalization)
If $\gcd(a, m) = 1$: $\;a^{\phi(m)} \equiv 1 \pmod m$, where $\phi(m)$ is Euler's totient (count of integers in $[1, m]$ coprime to $m$).
- $\phi(p) = p - 1$ for prime $p$.
- $\phi(p^k) = p^k - p^{k-1}$.
- $\phi$ is multiplicative: if $\gcd(m, n) = 1$, $\phi(mn) = \phi(m)\phi(n)$.

### Chinese Remainder Theorem (CRT)
If $m_1, m_2, \ldots, m_k$ are **pairwise coprime**, the system
$$x \equiv a_1 \pmod{m_1}, \; x \equiv a_2 \pmod{m_2}, \; \ldots, \; x \equiv a_k \pmod{m_k}$$
has a **unique solution mod $M = m_1 m_2 \cdots m_k$**.

**Construction:** let $M_i = M / m_i$ and $y_i = M_i^{-1} \pmod{m_i}$. Then
$$x = \sum_{i} a_i M_i y_i \pmod M.$$

---

## 12. Cheat Sheet: Common Traps

| Trap | Correction |
|---|---|
| $a \mid b$ means $a = bk$ | **No** — it means $b = ak$ |
| $a \equiv b \pmod m$ means $m \mid (a+b)$ | **No** — it's $m \mid (a - b)$ |
| gcd = max of exponents | **No** — that's **lcm**. gcd = **min** |
| "No prime divides all of them" = pairwise coprime | **No** — that's the weaker collective version |
| Dividing both sides of a congruence by $c$ | Only legal if $\gcd(c, m) = 1$; otherwise multiply by $c^{-1}$ |
| Standard remainder $r$ satisfies $0 \le r < m$ | If you get a negative, add $m$ |
| $1470 = 1 \cdot 1470 + 0$ is a Euclidean step | **No** — never divide a number by itself |

---

## 13. Proof-Ordering Strategy (for "drag the steps" questions)

These questions are almost all built on the same skeleton:

1. **State assumptions / definitions.** ("Suppose $a \mid b$ and $b \mid c$..." or "Assume $a \equiv b \pmod m$.")
2. **Unpack definitions into equations.** (Turn "divides" into "equals times an integer.")
3. **Manipulate algebraically.** (Substitute, combine.)
4. **Recognize the target form.** (Match the manipulated result to the definition of the conclusion.)
5. **Conclude.**

**Traps to watch for in the label pool:**
- Wrong direction of divisibility (e.g. $a = bt$ instead of $b = at$)
- Wrong sign (sum vs. difference)
- Sum vs. product confusion ($b = a + c$ vs. $b = ac$)
- Concluding about the wrong variable (e.g. saying "$b$ equals $a \bmod m$" when it should be "$r$ equals $a \bmod m$")

---

## 14. Worked Templates You Should Be Able to Reproduce

### Template A: Find $a^{-1} \pmod m$
1. Run Euclidean algorithm on $(a, m)$.
2. Back-substitute to get $sa + tm = 1$.
3. Answer: $a^{-1} \equiv s \pmod m$. Reduce to $[0, m)$ if needed.

### Template B: Solve $ax \equiv b \pmod m$ (with $\gcd(a, m) = 1$)
1. Find $a^{-1} \pmod m$.
2. $x \equiv a^{-1} b \pmod m$.
3. Reduce.

### Template C: Prove a divisibility fact
Turn every "divides" into an equation with an integer multiplier, do algebra, then re-recognize the definition.

### Template D: Compute $\gcd$ and $\operatorname{lcm}$ from factorizations
Line up primes, take min for gcd, max for lcm. Sanity-check with $ab = \gcd \cdot \operatorname{lcm}$.

---

## 15. Quick Numerical Facts to Have Cold

- $\gcd(a, 0) = |a|$
- $\gcd(a, 1) = 1$
- $\operatorname{lcm}(a, 1) = |a|$
- $a \bmod 1 = 0$ always
- If $p$ is prime and $p \mid ab$, then $p \mid a$ or $p \mid b$ (**Euclid's lemma**)
- Fundamental Theorem of Arithmetic: every integer $> 1$ has a **unique** prime factorization (up to order)

---

*Good luck on the test! Most of these problems reward doing the mechanical steps carefully more than clever insight — if you can execute the Euclidean algorithm without arithmetic slips and remember which direction the divisibility bar points, you're in great shape.*

---
### Related
- **Hub:** [[Discrete]]
- **See also:** [[Discrete Math - Final Review]]
