---
tags:
  - school/math/linear-algebra
aliases:
  - "Linear_Algebra_3.2_Study_Notes"
---
[[Linear Algebra]]
# Linear Algebra Study Notes — Section 3.2 (Properties of Determinants)

**Coverage:** Effect of row operations on determinants, computing determinants via row reduction, multiplicative property, determinants and invertibility, transpose property, and the extended Invertible Matrix Theorem.

**Companion notes:** [Section 2.9](Linear%20Algebra%202.9%20-%20Dimension%20and%20Rank.md) · [Section 3.1](Linear%20Algebra%203.1%20-%20Intro%20to%20Determinants.md)

---

## 1. Why This Section Matters

Section 3.1 taught you *how* to compute determinants (cofactor expansion, Sarrus, triangular shortcut). But cofactor expansion on a 4×4 matrix requires computing four 3×3 determinants — that's a lot of arithmetic.

**Section 3.2 gives you a much faster method:** row-reduce to echelon form (making it triangular) and multiply the diagonal — while carefully tracking how each row operation affects the determinant.

---

## 2. Row Operations and Their Effect on det(A) ⭐⭐⭐

This is the single most important table in Section 3.2. **Memorize it.**

| Row Operation | Effect on det(A) |
|---------------|------------------|
| **Row replacement** ($R_i \to R_i + kR_j$) | **No change** |
| **Row swap** ($R_i \leftrightarrow R_j$) | **Flips sign** (multiply by −1) |
| **Row scaling** ($R_i \to kR_i$) | **Multiplies det by k** |

### 2.1 Why row replacement is "free"
Adding a multiple of one row to another does not change the determinant. This is the fundamental reason row reduction is the go-to method — as long as you stick to row replacements, the determinant is preserved through the entire reduction.

### 2.2 Sign-flip trap
Each row swap contributes a factor of **−1**. Two swaps cancel (factor of $+1$), three swaps give $-1$ again, etc. Keep a running count.

### 2.3 Scaling factor
If you multiply a row by $k$ (say, to clear fractions), you multiply the determinant by $k$. To recover the original determinant, divide the diagonal product by $k$ at the end. Best practice: **avoid scaling if possible** — stick to replacements and swaps.

---

## 3. Master Procedure — Determinant via Row Reduction ⭐

```
1. Row-reduce A to upper triangular form (echelon form).
   Use ONLY row replacements when possible.
   Use row swaps only when needed to bring nonzero pivots into place.
   Avoid row scaling.

2. Multiply the diagonal entries → call this D.

3. Adjust for operations that changed the determinant:
   - Row replacements: no adjustment
   - Each row swap: multiply by (−1)
   - Row scaling by k: divide by k

4. det(A) = D × (adjustments)
```

### 3.1 Worked Example (like 3.2.5) — replacements only

$$A = \begin{bmatrix} 1 & 5 & -7 \\ -1 & -4 & -5 \\ 1 & 4 & 7 \end{bmatrix}$$

**Row replacements:** $R_2 \to R_2 + R_1$, $R_3 \to R_3 - R_1$, then $R_3 \to R_3 + R_2$.

$$\to \begin{bmatrix} 1 & 5 & -7 \\ 0 & 1 & -12 \\ 0 & 0 & 2 \end{bmatrix}$$

**Diagonal product:** $(1)(1)(2) = 2$

**No swaps, no scaling** → $\det(A) = 2$.

### 3.2 Worked Example (like 3.2.8) — includes a row swap

$$A = \begin{bmatrix} 1 & 3 & -1 & -2 \\ 0 & 1 & -2 & 5 \\ -1 & 2 & -9 & 6 \\ 3 & -1 & -2 & 3 \end{bmatrix}$$

After replacements, we hit:

$$\begin{bmatrix} 1 & 3 & -1 & -2 \\ 0 & 1 & -2 & 5 \\ 0 & 0 & 0 & -21 \\ 0 & 0 & -19 & 59 \end{bmatrix}$$

Row 3 has a zero in column 3 where we need a pivot. **Swap $R_3 \leftrightarrow R_4$**:

$$\begin{bmatrix} 1 & 3 & -1 & -2 \\ 0 & 1 & -2 & 5 \\ 0 & 0 & -19 & 59 \\ 0 & 0 & 0 & -21 \end{bmatrix}$$

**Diagonal product:** $(1)(1)(-19)(-21) = 399$

**One swap** → multiply by $-1$:
$$\det(A) = -1 \cdot 399 = -399$$

---

## 4. Key Properties (Theorem List)

### 4.1 Determinant and Invertibility ⭐⭐
$$\boxed{A \text{ is invertible} \iff \det(A) \neq 0}$$

Equivalently, $A$ is **singular** (not invertible) $\iff \det(A) = 0$.

### 4.2 Multiplicative Property ⭐
For $n \times n$ matrices $A$ and $B$:
$$\boxed{\det(AB) = \det(A) \cdot \det(B)}$$

**Warning:** This does **NOT** work for addition. $\det(A + B) \neq \det(A) + \det(B)$ in general.

### 4.3 Determinant of Transpose
$$\det(A^T) = \det(A)$$

**Consequence:** Every row property has a corresponding column property. You can perform "column operations" analogously if convenient.

### 4.4 Determinant of Inverse
If $A$ is invertible:
$$\det(A^{-1}) = \frac{1}{\det(A)}$$

### 4.5 Determinant of Scalar Multiple
For an $n \times n$ matrix $A$:
$$\det(kA) = k^n \det(A)$$

**Why $k^n$?** Multiplying by $k$ scales every one of the $n$ rows.

### 4.6 Determinant of a Power
$$\det(A^k) = (\det A)^k$$

Follows directly from the multiplicative property.

### 4.7 When det(A) = 0 Instantly ⭐
Any of these means $\det(A) = 0$ with no computation:
- $A$ has a **zero row** or **zero column**
- $A$ has **two identical rows** or **two identical columns**
- One row is a **scalar multiple** of another row (same for columns)
- One row is a **linear combination** of other rows
- Columns of $A$ are **linearly dependent** (see 3.2.29)
- Rows of $A$ are **linearly dependent**
- $A$ is **not invertible** (equivalently, has fewer than $n$ pivots)

---

## 5. Property-Recognition Problems (like 3.2.4)

These problems show you an equation like $\det(A) = \det(B)$ where $B$ is obtained from $A$ by some operation, and ask which property is being illustrated.

### 5.1 Quick recognition chart
| What happened between A and B | Property |
|-------------------------------|----------|
| A row of B = a row of A + k·(another row of A) | Row replacement — $\det B = \det A$ |
| Two rows are swapped | Row swap — $\det B = -\det A$ |
| One row of B is k times the same row of A | Row scaling — $\det B = k \cdot \det A$ |
| B = AC (matrix product) | $\det B = \det A \cdot \det C$ |
| B = A^T | $\det B = \det A$ |

### 5.2 Reading the equation carefully
Compare row-by-row. If rows 1 and 3 of both matrices are identical, then something happened to row 2. Figure out **what** operation would transform row 2 of $A$ into row 2 of $B$.

---

## 6. True/False Style Problems (like 3.2.29)

These test your fluency with the equivalences in the Invertible Matrix Theorem. Every claim reduces to whether the property matches one of these chains:

### 6.1 The extended equivalence chain ⭐⭐⭐
For an $n \times n$ matrix $A$, the following are all equivalent:

$$A \text{ invertible} \iff \det A \neq 0 \iff \text{columns lin. indep.} \iff \text{rank } A = n$$
$$\iff \text{Nul } A = \{\mathbf{0}\} \iff \text{Col } A = \mathbb{R}^n \iff A\mathbf{x} = \mathbf{b} \text{ has unique solution for every } \mathbf{b}$$

**Any one of these** being true means **all of them** are true. Same for false.

### 6.2 Strategy for T/F questions
1. Translate the claim into "$A$ is invertible" or "$A$ is not invertible" using the chain.
2. Check the reasoning in each answer choice — many wrong answers use *correct conclusions* with *wrong reasoning* or vice versa.
3. Watch out for **counterexamples using the identity matrix** — $I$ has independent columns, det = 1, and is invertible. Handy for disproving false claims.

### 6.3 Example
> "If the columns of A are linearly dependent, then det A = 0." — TRUE
>
> Reasoning: linearly dependent columns ⟹ $A$ not invertible ⟹ $\det A = 0$. ✓

---

## 7. Combining Row Reduction with Cofactor Expansion (Hybrid Method)

Sometimes the fastest approach is:
1. Do a **few** row replacements to create zeros in a target row or column
2. Cofactor-expand along that now-sparse row/column

This is especially useful for messy 4×4 or 5×5 matrices where full row reduction feels tedious. Just remember: row replacements don't change det, so this hybrid is "free."

---

## 8. Common Mistakes to Avoid ⚠️

1. **Forgetting to track row swaps** — each swap flips the sign. Miss one and your answer will be off by a factor of −1.

2. **Forgetting to compensate for row scaling** — if you multiply row 2 by 3 to clear a fraction, you have to divide the final answer by 3.

3. **Assuming det(A + B) = det(A) + det(B)** — this is **FALSE**. Determinants are multiplicative, not additive.

4. **Assuming det(kA) = k·det(A)** — the correct rule is $\det(kA) = k^n \det(A)$ for an $n \times n$ matrix.

5. **Applying row-operation rules to column operations without knowing they work** — they do (via $\det A^T = \det A$), but only if you consciously use the same rules.

6. **Not spotting a "det = 0" freebie** — always scan for zero rows/columns, identical rows, or obvious linear dependence before doing any real work.

7. **Confusing "det A = 0" with "A = 0"** — a matrix can have plenty of nonzero entries yet still have det = 0 (e.g., any singular matrix).

8. **Mixing up the direction of the multiplicative property** — $\det(AB) = \det(A)\det(B)$, but $\det(A + B)$ is NOT $\det A + \det B$.

---

## 9. Full Method Comparison — When to Use What

| Situation | Fastest method |
|-----------|----------------|
| Triangular matrix | Diagonal product (§3.1) |
| Has zero row/column, identical rows, or lin. dep. | Answer is **0** immediately |
| 2×2 matrix | Direct formula $ad - bc$ |
| 3×3 with no zeros | Sarrus' rule or cofactor across row 1 |
| Row/column dominated by zeros | Cofactor expansion along it |
| 4×4 or larger, no special structure | **Row reduction** to triangular (§3.2) |
| Given as product $A = BC$ | Compute $\det B \cdot \det C$ |
| Given as $A^k$ or $A^{-1}$ | Compute $\det A$, then raise/invert |

---

## 10. Extended Invertible Matrix Theorem (Bridge to 2.9) 🌉

Building on your Section 2.9 notes, here's the full IMT with 3.2 additions. For an $n \times n$ matrix $A$, TFAE:

1. $A$ is invertible
2. $A$ is row-equivalent to $I_n$
3. $A$ has $n$ pivot positions
4. $A\mathbf{x} = \mathbf{0}$ has only the trivial solution
5. Columns of $A$ are linearly independent
6. Linear transformation $\mathbf{x} \mapsto A\mathbf{x}$ is one-to-one
7. $A\mathbf{x} = \mathbf{b}$ has a solution for every $\mathbf{b}$
8. Columns of $A$ span $\mathbb{R}^n$
9. Transformation is onto
10. There exists $C$ such that $CA = I$
11. There exists $D$ such that $AD = I$
12. $A^T$ is invertible
13. Columns of $A$ form a basis for $\mathbb{R}^n$
14. $\text{Col } A = \mathbb{R}^n$
15. $\dim(\text{Col } A) = n$
16. $\text{rank } A = n$
17. $\text{Nul } A = \{\mathbf{0}\}$
18. $\dim(\text{Nul } A) = 0$
19. **$\det A \neq 0$** ⭐ (new in 3.2)

Any one of these being true means **all** are true.

---

## 11. Formula Recap

| Property | Formula |
|----------|---------|
| Row replacement effect | No change |
| Row swap effect | Multiplies det by −1 |
| Row scaling by k | Multiplies det by k |
| Multiplicative | $\det(AB) = \det(A)\det(B)$ |
| Transpose | $\det(A^T) = \det(A)$ |
| Inverse | $\det(A^{-1}) = 1/\det(A)$ |
| Scalar multiple | $\det(kA) = k^n \det(A)$ |
| Power | $\det(A^k) = (\det A)^k$ |
| Invertibility | $A$ invertible $\iff \det A \neq 0$ |

---

## 12. Test-Day Workflow

1. **Scan first (always).** Look for zero rows, identical rows, or linear dependence → determinant is 0, done.
2. **Check for triangular structure** → diagonal product.
3. **For 3×3s:** Sarrus is usually fastest if no zero structure exists.
4. **For 4×4 or larger without special structure:** row reduction is your friend. Track swaps carefully.
5. **If you row-reduce:** favor row replacements (they don't affect det). Only use swaps when necessary; avoid scaling.
6. **Track every swap** with a running $\pm 1$ multiplier. At the end, multiply the diagonal product by this factor.
7. **For questions about $\det(AB)$, $\det(A^k)$, $\det(A^T)$:** use the property directly instead of computing the full product.
8. **True/False:** convert to invertibility statements and check against the IMT chain in §6.1.

---

## 13. Quick Reference — Answering Common Question Types

**"Find det by row reduction to echelon form"**
→ Reduce to upper triangular using row ops, track swaps, multiply diagonal, adjust for swaps.

**"What property is illustrated?"**
→ Compare row-by-row. Match to the property table in §5.1.

**"True or false: [property claim]"**
→ Translate to invertibility statement, check IMT chain.

**"Compute det(AB), det(A^3), det(A^T), det(A^-1)"**
→ Use the corresponding property; don't multiply out.

**"Suppose det A = k. Find det(2A)."** (for n×n matrix)
→ $\det(2A) = 2^n \cdot k$.

Good luck! 📝

---
### Related
- **Hub:** [[Linear Algebra]]
- **Previous:** [[Linear Algebra 3.1 - Intro to Determinants]]
- **See also:** [[Linear Algebra 2.2 - Inverse of a Matrix]] (inverses)
