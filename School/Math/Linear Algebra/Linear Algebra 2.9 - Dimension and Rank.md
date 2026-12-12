---
tags:
  - school/math/linear-algebra
aliases:
  - "Linear_Algebra_2.9_Study_Notes"
---

[[Linear Algebra]]
# Linear Algebra Study Notes — Section 2.9 (Dimension and Rank)

**Coverage:** Coordinate vectors, dimension, column space, null space, rank, Rank Theorem, Basis Theorem, plus prerequisites you need to fluently apply them.

---

## 1. Prerequisite Concepts (know these cold)

### 1.1 Subspace of ℝⁿ
A set $H \subseteq \mathbb{R}^n$ is a **subspace** if:
1. The zero vector is in $H$
2. $H$ is closed under addition: $\mathbf{u}, \mathbf{v} \in H \Rightarrow \mathbf{u} + \mathbf{v} \in H$
3. $H$ is closed under scalar multiplication: $\mathbf{u} \in H, c \in \mathbb{R} \Rightarrow c\mathbf{u} \in H$

**Key examples:** $\{\mathbf{0}\}$, any line through the origin, any plane through the origin, all of $\mathbb{R}^n$, Col A, Nul A, Row A, Span$\{\mathbf{v}_1, \dots, \mathbf{v}_p\}$.

### 1.2 Linear Independence
Vectors $\{\mathbf{v}_1, \dots, \mathbf{v}_p\}$ are **linearly independent** if the only solution to
$$c_1\mathbf{v}_1 + c_2\mathbf{v}_2 + \dots + c_p\mathbf{v}_p = \mathbf{0}$$
is $c_1 = c_2 = \dots = c_p = 0$. Otherwise they are **linearly dependent**.

**Test:** Form the matrix $[\mathbf{v}_1 \; \mathbf{v}_2 \; \cdots \; \mathbf{v}_p]$ and row reduce. If every column has a pivot → independent. If any column lacks a pivot → dependent.

### 1.3 Basis of a Subspace
A **basis** for subspace $H$ is a set $\mathcal{B} = \{\mathbf{b}_1, \dots, \mathbf{b}_p\}$ that satisfies BOTH:
1. $\mathcal{B}$ is linearly independent
2. $\mathcal{B}$ spans $H$ (every vector in $H$ is a linear combination of basis vectors)

**Standard basis for ℝⁿ:** $\{\mathbf{e}_1, \mathbf{e}_2, \dots, \mathbf{e}_n\}$ where $\mathbf{e}_i$ has a 1 in position $i$ and 0s elsewhere.

---

## 2. Coordinate Vectors Relative to a Basis

### 2.1 Definition
If $\mathcal{B} = \{\mathbf{b}_1, \dots, \mathbf{b}_p\}$ is a basis for $H$ and $\mathbf{x} \in H$, then there exist **unique** scalars $c_1, \dots, c_p$ such that
$$\mathbf{x} = c_1\mathbf{b}_1 + c_2\mathbf{b}_2 + \dots + c_p\mathbf{b}_p$$

The **B-coordinate vector** of $\mathbf{x}$ is
$$[\mathbf{x}]_\mathcal{B} = \begin{bmatrix} c_1 \\ c_2 \\ \vdots \\ c_p \end{bmatrix}$$

**Critical:** $[\mathbf{x}]_\mathcal{B}$ lives in $\mathbb{R}^p$ (one entry per basis vector), even if $\mathbf{x}$ itself has more components.

### 2.2 Procedure — Finding [x]ᵦ
1. Set up: $c_1\mathbf{b}_1 + c_2\mathbf{b}_2 + \dots + c_p\mathbf{b}_p = \mathbf{x}$
2. This becomes an augmented matrix $[\mathbf{b}_1 \; \mathbf{b}_2 \; \cdots \; \mathbf{b}_p \;|\; \mathbf{x}]$
3. Row reduce and solve for $c_1, \dots, c_p$
4. Write $[\mathbf{x}]_\mathcal{B} = (c_1, \dots, c_p)^T$
5. **If the system is over-determined** (more rows than unknowns), the extra rows verify $\mathbf{x}$ is actually in $H$ — check for consistency.

### 2.3 Worked Example (like 2.9.5)
Given $\mathbf{b}_1 = \begin{bmatrix}1\\2\\-4\end{bmatrix}$, $\mathbf{b}_2 = \begin{bmatrix}-3\\-5\\11\end{bmatrix}$, $\mathbf{x} = \begin{bmatrix}-11\\-17\\39\end{bmatrix}$.

Solve $c_1\mathbf{b}_1 + c_2\mathbf{b}_2 = \mathbf{x}$:
- Row 1: $c_1 - 3c_2 = -11$ → $c_1 = -11 + 3c_2$
- Row 2: $2c_1 - 5c_2 = -17$ → substituting: $c_2 = 5$, so $c_1 = 4$
- Row 3 (check): $-4(4) + 11(5) = 39$ ✓

$$[\mathbf{x}]_\mathcal{B} = \begin{bmatrix}4\\5\end{bmatrix}$$

### 2.4 Common Trick — Reading Coordinates from a Grid
When the problem gives a picture with a grid drawn along $\mathbf{b}_1$ and $\mathbf{b}_2$, just count grid units to the point. $[\mathbf{x}]_\mathcal{B}$ tells you "how many $\mathbf{b}_1$-steps and $\mathbf{b}_2$-steps to reach $\mathbf{x}$."

---

## 3. Dimension of a Subspace

### 3.1 Definition
The **dimension** of a nonzero subspace $H$, written $\dim H$, is the number of vectors in *any* basis for $H$. By convention, $\dim\{\mathbf{0}\} = 0$.

**Fact:** Every basis of $H$ has the same number of vectors, so dimension is well-defined.

### 3.2 Standard Dimensions
| Subspace | Dimension |
|----------|-----------|
| $\{\mathbf{0}\}$ | 0 |
| Line through origin | 1 |
| Plane through origin in $\mathbb{R}^3$ | 2 |
| $\mathbb{R}^n$ | $n$ |

---

## 4. Column Space (Col A)

### 4.1 Definition
For an $m \times n$ matrix $A$, the **column space** is
$$\text{Col } A = \text{Span}\{\mathbf{a}_1, \mathbf{a}_2, \dots, \mathbf{a}_n\}$$
where $\mathbf{a}_i$ are the columns of $A$.

- Col A is a **subspace of $\mathbb{R}^m$** (each column has $m$ entries)
- Col A = set of all $\mathbf{b}$ such that $A\mathbf{x} = \mathbf{b}$ has a solution

### 4.2 Finding a Basis for Col A ⚠️ CRITICAL
**Procedure:**
1. Row reduce $A$ to echelon form
2. Identify **pivot columns** (columns containing a pivot)
3. **Basis = the pivot columns of the ORIGINAL matrix A** (NOT of the echelon form!)

**Why?** Row operations change the column space, but preserve linear dependence relationships among columns. So pivot positions still tell you which original columns are independent.

### 4.3 Worked Example (like 2.9.11)
$$A = \begin{bmatrix} 1 & 3 & 1 & 1 & -7 \\ 2 & 7 & 4 & 4 & -14 \\ -3 & -12 & -9 & -4 & 31 \\ 3 & 13 & 11 & 6 & -31 \end{bmatrix} \sim \begin{bmatrix} \boxed{1} & 3 & 1 & 1 & -7 \\ 0 & \boxed{1} & 2 & 2 & 0 \\ 0 & 0 & 0 & \boxed{1} & 2 \\ 0 & 0 & 0 & 0 & 0 \end{bmatrix}$$

Pivots in columns 1, 2, 4 → take those from **original A**:

$$\text{Basis for Col } A = \left\{\begin{bmatrix}1\\2\\-3\\3\end{bmatrix}, \begin{bmatrix}3\\7\\-12\\13\end{bmatrix}, \begin{bmatrix}1\\4\\-4\\6\end{bmatrix}\right\}, \quad \dim(\text{Col } A) = 3$$

---

## 5. Null Space (Nul A)

### 5.1 Definition
For an $m \times n$ matrix $A$,
$$\text{Nul } A = \{\mathbf{x} \in \mathbb{R}^n : A\mathbf{x} = \mathbf{0}\}$$

- Nul A is a **subspace of $\mathbb{R}^n$** (solutions have $n$ entries — one per column of A)
- Always contains $\mathbf{0}$

### 5.2 Finding a Basis for Nul A
**Procedure:**
1. Row reduce $A$ to (reduced) echelon form
2. Identify **free variables** = variables corresponding to **non-pivot** columns
3. Write each basic variable in terms of the free variables (back-substitute)
4. Express the general solution as $\mathbf{x} = x_{f_1}\mathbf{v}_1 + x_{f_2}\mathbf{v}_2 + \dots$
5. Basis = $\{\mathbf{v}_1, \mathbf{v}_2, \dots\}$ (one vector per free variable)

### 5.3 Worked Example (like 2.9.11)
From the echelon form above, non-pivot columns are 3 and 5 → free variables $x_3, x_5$.

- Row 3: $x_4 + 2x_5 = 0 \Rightarrow x_4 = -2x_5$
- Row 2: $x_2 + 2x_3 + 2x_4 = 0 \Rightarrow x_2 = -2x_3 + 4x_5$
- Row 1: $x_1 + 3x_2 + x_3 + x_4 - 7x_5 = 0 \Rightarrow x_1 = 5x_3 - 3x_5$

$$\mathbf{x} = x_3\begin{bmatrix}5\\-2\\1\\0\\0\end{bmatrix} + x_5\begin{bmatrix}-3\\4\\0\\-2\\1\end{bmatrix}$$

$$\text{Basis for Nul } A = \left\{\begin{bmatrix}5\\-2\\1\\0\\0\end{bmatrix}, \begin{bmatrix}-3\\4\\0\\-2\\1\end{bmatrix}\right\}, \quad \dim(\text{Nul } A) = 2$$

### 5.4 Shortcut — Dimensions Without Full Computation
- $\dim(\text{Col } A)$ = number of pivot columns
- $\dim(\text{Nul } A)$ = number of free variables = number of non-pivot columns

---

## 6. Rank of a Matrix

### 6.1 Definition
$$\text{rank } A = \dim(\text{Col } A) = \text{number of pivot columns}$$

Equivalently, rank = number of pivot positions in any echelon form of $A$.

### 6.2 The Rank Theorem (Rank-Nullity) ⭐
For an $m \times n$ matrix $A$:
$$\boxed{\text{rank } A + \dim(\text{Nul } A) = n}$$

where $n$ = number of columns of $A$.

**In words:** (pivot columns) + (non-pivot columns) = (all columns).

**Use this constantly to sanity-check your work.**

---

## 7. Comparing Col A and Nul A — Watch the Ambient Space

For an $m \times n$ matrix $A$:

| Feature | Col A | Nul A |
|---------|-------|-------|
| Lives in | $\mathbb{R}^m$ | $\mathbb{R}^n$ |
| Vectors have | $m$ entries | $n$ entries |
| Dimension | rank $A$ | $n - $ rank $A$ |
| Basis from | pivot columns of original $A$ | back-substitution → free-variable vectors |

### 7.1 Common Conceptual Question (like 2.9.15)
> "Is Col A = ℝ⁵? Is Nul A = ℝ³?"

**A subspace equals $\mathbb{R}^k$ only if BOTH:**
1. It literally sits inside $\mathbb{R}^k$ (vectors have $k$ components)
2. Its dimension equals $k$

**Example:** 5×8 matrix with 5 pivot columns:
- Col A ⊆ ℝ⁵ (columns have 5 entries) and dim = 5 → **Col A = ℝ⁵** ✓
- Nul A ⊆ ℝ⁸ (solutions have 8 entries) and dim = 8 − 5 = 3
  - Nul A is *isomorphic* to ℝ³ but **not equal** — different ambient space
  - **Nul A ≠ ℝ³**

Same-dimension ≠ same-space. Always check ambient dimension first.

---

## 8. The Basis Theorem

Let $H$ be a $p$-dimensional subspace of $\mathbb{R}^n$. Then:
- Any set of exactly $p$ **linearly independent** vectors in $H$ is automatically a basis for $H$.
- Any set of exactly $p$ vectors that **spans** $H$ is automatically a basis for $H$.

**Meaning:** Once you know the dimension, you only need to check *one* of (independence, spanning) — the other comes free.

---

## 9. Extensions to the Invertible Matrix Theorem

For an $n \times n$ matrix $A$, the following are equivalent to $A$ being invertible:
- Columns of $A$ form a basis for $\mathbb{R}^n$
- Col $A = \mathbb{R}^n$
- $\dim(\text{Col } A) = n$
- rank $A = n$
- Nul $A = \{\mathbf{0}\}$
- $\dim(\text{Nul } A) = 0$

**Only for square matrices.** These don't apply directly to rectangular $A$.

---

## 10. Master Procedures Cheat Sheet

### 10.1 Given matrix A, find basis for Col A
```
1. Row reduce A to echelon form
2. Identify pivot columns (columns 1, 3, 4, etc.)
3. Take those SAME columns from the ORIGINAL A
4. dim(Col A) = number of pivot columns
```

### 10.2 Given matrix A, find basis for Nul A
```
1. Row reduce A to (reduced) echelon form
2. Non-pivot columns → free variables
3. Solve for basic variables in terms of free variables (bottom-up)
4. Write general solution as x = (free var 1)·v₁ + (free var 2)·v₂ + ...
5. Basis = {v₁, v₂, ...}
6. dim(Nul A) = number of free variables
```

### 10.3 Given basis B and vector x, find [x]ᵦ
```
1. Set up c₁b₁ + c₂b₂ + ... + cₚbₚ = x as an augmented matrix
2. Row reduce
3. [x]ᵦ = (c₁, c₂, ..., cₚ)ᵀ
4. If system is over-determined, check remaining rows for consistency
```

### 10.4 Given [x]ᵦ and basis B, find x
```
Just compute: x = c₁b₁ + c₂b₂ + ... + cₚbₚ
(This is the reverse direction — much easier)
```

---

## 11. Common Mistakes to Avoid ⚠️

1. **Using echelon form columns as basis for Col A** — WRONG. Use original A's columns at pivot positions.
2. **Confusing dim(Nul A) with the ambient space** — Nul A of a 5×8 matrix lives in ℝ⁸, not ℝ⁵.
3. **Forgetting to check consistency in over-determined systems** for coordinate vectors — always verify with the extra row.
4. **Mixing up rows vs columns** — rank = # pivots (same either way), but Col A uses columns and Nul A uses column-count for its ambient space.
5. **Applying the IMT to non-square matrices** — the equivalences only work for $n \times n$.
6. **Basis for Nul A: missing the "1 and 0s" pattern in free variable positions** — each basis vector should have a 1 in "its" free variable slot and 0 in the other free variable slots.

---

## 12. Quick Formula Recall

| Quantity | Formula |
|----------|---------|
| dim(Col A) | number of pivot columns = rank A |
| dim(Nul A) | number of non-pivot columns = number of free variables |
| Rank-Nullity | rank A + dim(Nul A) = # columns of A |
| Col A subspace of | ℝᵐ (where A is m×n) |
| Nul A subspace of | ℝⁿ (where A is m×n) |
| [x]ᵦ lives in | ℝᵖ where p = dim H |

---

## 13. Test-Day Workflow

1. **Read the problem twice** — identify: are they asking for a basis, dimension, coordinate vector, or a conceptual comparison?
2. **Write down the size of A** — this immediately tells you the ambient space of Col A and Nul A.
3. **Row reduce carefully** — one arithmetic slip cascades everywhere. Double-check by verifying pivots.
4. **Circle pivot columns** in the echelon form before extracting anything.
5. **Sanity check with Rank-Nullity** at the end.
6. **Verify at least one basis vector** by plugging back in when time allows.

Good luck! 📝

---
### Related
- **Hub:** [[Linear Algebra]]
- **Previous:** [[Linear Algebra 2.2 - Inverse of a Matrix]] · **Next:** [[Linear Algebra 3.1 - Intro to Determinants]]
- **See also:** [[Linear Algebra 3.2 - Properties of Determinants]] (extended Invertible Matrix Theorem)
