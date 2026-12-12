---
tags:
  - school/math/linear-algebra
aliases:
  - "linear 2.2"
---
[[Linear Algebra]]
# Linear Algebra Notes: Section 2.2 — The Inverse of a Matrix

## 1. What Is an Inverse?

The inverse of a square matrix A is the unique matrix A⁻¹ satisfying:

$$A \cdot A^{-1} = A^{-1} \cdot A = I$$

- Only **square** matrices can have inverses (but not all square matrices do)
- If A⁻¹ exists, A is called **invertible** (or **nonsingular**)
- If A⁻¹ doesn't exist, A is **singular**

---

## 2. The 2×2 Shortcut Formula

For $A = \begin{bmatrix} a & b \\ c & d \end{bmatrix}$:

$$A^{-1} = \frac{1}{ad - bc}\begin{bmatrix} d & -b \\ -c & a \end{bmatrix}$$

**Steps in plain English:**
1. Compute the **determinant**: ad − bc
2. If det = 0 → **no inverse exists**. Stop.
3. **Swap** the two diagonal entries (a and d trade places)
4. **Negate** the two off-diagonal entries (b → −b, c → −c)
5. **Divide** every entry by the determinant

**Why the divide?** The swap-and-negate step gives you the *adjugate*, and A · adj(A) = det(A) · I. To get I on the right, you divide by det(A). If det = 0, you'd be dividing by zero — that's exactly why singular matrices have no inverse.

**Example:** $A = \begin{bmatrix} 5 & -4 \\ 3 & -2 \end{bmatrix}$

- det = (5)(−2) − (−4)(3) = −10 + 12 = **2**
- Swap and negate: $\begin{bmatrix} -2 & 4 \\ -3 & 5 \end{bmatrix}$
- Divide by 2: $A^{-1} = \begin{bmatrix} -1 & 2 \\ -3/2 & 5/2 \end{bmatrix}$

---

## 3. The Row Reduction Algorithm (Any Size)

For n×n matrices, use the augmented-matrix method:

$$[A \ | \ I] \xrightarrow{\text{row reduce}} [I \ | \ A^{-1}]$$

**Steps:**
1. Write A next to the identity matrix of the same size to form [A | I]
2. Row reduce until the left side becomes I
3. Whatever ends up on the right side is A⁻¹
4. **If you can't reduce the left side to I** (you hit a zero row on the left), the matrix is **not invertible**

**Example:** Find the inverse of $A = \begin{bmatrix} 3 & 3 \\ 2 & 7 \end{bmatrix}$

Start with:
$$\left[\begin{array}{cc|cc} 3 & 3 & 1 & 0 \\ 2 & 7 & 0 & 1 \end{array}\right]$$

- $R_1 \to \frac{1}{3}R_1$: $\left[\begin{array}{cc|cc} 1 & 1 & 1/3 & 0 \\ 2 & 7 & 0 & 1 \end{array}\right]$
- $R_2 \to R_2 - 2R_1$: $\left[\begin{array}{cc|cc} 1 & 1 & 1/3 & 0 \\ 0 & 5 & -2/3 & 1 \end{array}\right]$
- $R_2 \to \frac{1}{5}R_2$: $\left[\begin{array}{cc|cc} 1 & 1 & 1/3 & 0 \\ 0 & 1 & -2/15 & 1/5 \end{array}\right]$
- $R_1 \to R_1 - R_2$: $\left[\begin{array}{cc|cc} 1 & 0 & 7/15 & -1/5 \\ 0 & 1 & -2/15 & 1/5 \end{array}\right]$

$$A^{-1} = \begin{bmatrix} 7/15 & -1/5 \\ -2/15 & 1/5 \end{bmatrix}$$

---

## 4. Detecting a Non-Invertible Matrix

A matrix has **no inverse** if any of these hold:
- det(A) = 0
- Rows (or columns) are linearly dependent
- Row reduction produces a zero row
- A has fewer than n pivots

**Example:** $A = \begin{bmatrix} 1 & -2 & 1 \\ -4 & 9 & -5 \\ 3 & -7 & 4 \end{bmatrix}$

Notice R₁ + R₂ + R₃ = (0, 0, 0), so the rows are linearly dependent. det(A) = 0 → **A is not invertible.**

---

## 5. Using A⁻¹ to Solve Ax = b

If A is invertible, the unique solution to A**x** = **b** is:

$$\mathbf{x} = A^{-1}\mathbf{b}$$

**Example (from the 6-part problem):** With $A^{-1} = \begin{bmatrix} 9 & -1 \\ -4 & 1/2 \end{bmatrix}$

Solving A**x** = **b**₁ where **b**₁ = $\begin{bmatrix} -4 \\ -28 \end{bmatrix}$:

$$\mathbf{x} = \begin{bmatrix} 9 & -1 \\ -4 & 1/2 \end{bmatrix}\begin{bmatrix} -4 \\ -28 \end{bmatrix} = \begin{bmatrix} -36+28 \\ 16-14 \end{bmatrix} = \begin{bmatrix} -8 \\ 2 \end{bmatrix}$$

Repeat for **b**₂, **b**₃, **b**₄ — same A⁻¹, different right-hand side each time. That's the efficiency win: compute A⁻¹ once, reuse it.

---

## 6. Solving Multiple Systems at Once

When you have several equations A**x** = **b**₁, A**x** = **b**₂, ..., A**x** = **b**ₖ with the **same** coefficient matrix, you can bundle them into one augmented matrix:

$$[A \ | \ \mathbf{b}_1 \ \mathbf{b}_2 \ \cdots \ \mathbf{b}_k] \xrightarrow{\text{row reduce}} [I \ | \ \mathbf{x}_1 \ \mathbf{x}_2 \ \cdots \ \mathbf{x}_k]$$

Each column after the bar becomes the solution to the corresponding equation.

**Example (from problem 2.2.9):** After row-reducing $[A \ | \ \mathbf{b}_1 \ \mathbf{b}_2 \ \mathbf{b}_3 \ \mathbf{b}_4]$ we get:

$$\left[\begin{array}{cc|cccc} 1 & 0 & -8 & 11 & 5 & 13 \\ 0 & 1 & 2 & -3 & -3 & -4 \end{array}\right]$$

The four right-hand columns are the four solutions.

---

## 7. Key Properties of Inverses

Let A and B be invertible n×n matrices. Then:

| Property | Formula |
|---|---|
| Inverse of the inverse | $(A^{-1})^{-1} = A$ |
| Inverse of a product | $(AB)^{-1} = B^{-1}A^{-1}$ **(order reverses!)** |
| Inverse of a transpose | $(A^T)^{-1} = (A^{-1})^T$ |
| Inverse of a scalar multiple | $(kA)^{-1} = \frac{1}{k}A^{-1}$ (k ≠ 0) |

**Common trap:** $(AB)^{-1} \neq A^{-1}B^{-1}$. The order flips.

---

## 8. The Invertible Matrix Theorem (Highlights)

For an n×n matrix A, the following are **equivalent** — if any one is true, they're all true:

- A is invertible
- A has n pivot positions
- A**x** = 0 has only the trivial solution
- The columns of A are linearly independent
- The columns of A span ℝⁿ
- A**x** = **b** has a unique solution for every **b** in ℝⁿ
- det(A) ≠ 0
- The transformation **x** ↦ A**x** is one-to-one and onto
- There exists a matrix C with CA = I (and then C = A⁻¹)
- There exists a matrix D with AD = I (and then D = A⁻¹)

If any one of these fails, A is not invertible and all of them fail.

---

## 9. On the Calculator (TI-83/84)

1. `2nd → MATRIX → EDIT`, choose [A], enter dimensions and entries
2. On the home screen: `2nd → MATRIX`, select [A], press `x⁻¹`, then `ENTER`
3. Get the inverse displayed. If the calculator returns "ERR: SINGULAR MAT", the matrix has no inverse.

For fractions: press `MATH → 1: ▶Frac` to convert decimals.

---

## Problem-Solving Checklist

1. **Is it square?** Only square matrices can have inverses.
2. **Is the determinant nonzero?** For 2×2, just check ad − bc. For larger, try row reduction.
3. **Pick the right method:**
   - 2×2 → shortcut formula (fastest)
   - 3×3 or bigger → row reduce [A | I], or use a calculator
4. **Verify:** Multiply A · A⁻¹ and confirm you get I. Cheap insurance.
5. **For solving A**x** = **b**:** Use **x** = A⁻¹**b**, especially when you need to solve for several different **b** vectors with the same A.

---
### Related
- **Hub:** [[Linear Algebra]]
- **Previous:** [[Linear Algebra 1.10 & 2.1 - Applications and Matrix Operations]] · **Next:** [[Linear Algebra 2.9 - Dimension and Rank]]
- **See also:** [[Linear Algebra 2.9 - Dimension and Rank]] (more Invertible Matrix Theorem), [[Linear Algebra 3.2 - Properties of Determinants]] (determinants and invertibility)
