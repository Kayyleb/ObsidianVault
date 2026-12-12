---
tags:
  - school/math/linear-algebra
aliases:
  - "linear transformations -- 1.9"
---
[[Linear Algebra]]
# Linear Algebra Notes: Linear Transformations (Section 1.9)

## 1. The Standard Matrix of a Linear Transformation

**Key theorem:** Every linear transformation T: ℝⁿ → ℝᵐ has a unique standard matrix A such that T(**x**) = A**x**.

**How to find A:** Apply T to each standard basis vector. The columns of A are T(**e**₁), T(**e**₂), ..., T(**e**ₙ):

$$A = [\,T(\mathbf{e}_1) \ \ T(\mathbf{e}_2) \ \cdots \ T(\mathbf{e}_n)\,]$$

where **e**ⱼ is the jth column of the n×n identity matrix.

**Dimensions:** T: ℝⁿ → ℝᵐ gives an **m×n** matrix (m rows, n columns).

---

## 2. Common Geometric Transformations in ℝ²

**Rotation by angle θ (counterclockwise):**

$$R_\theta = \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix}$$

- Negative θ means clockwise rotation
- Rotation by ±π gives $\begin{bmatrix} -1 & 0 \\ 0 & -1 \end{bmatrix} = -I$
- Rotation by ±π/2 gives $\begin{bmatrix} 0 & \mp 1 \\ \pm 1 & 0 \end{bmatrix}$

**Reflections:**

| Reflection through | Matrix |
|---|---|
| x₁-axis (horizontal) | $\begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}$ |
| x₂-axis (vertical) | $\begin{bmatrix} -1 & 0 \\ 0 & 1 \end{bmatrix}$ |
| line y = x | $\begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$ |
| line y = −x | $\begin{bmatrix} 0 & -1 \\ -1 & 0 \end{bmatrix}$ |
| origin | $\begin{bmatrix} -1 & 0 \\ 0 & -1 \end{bmatrix}$ |

**Composition rule:** If T does transformation R **first**, then transformation F, the combined matrix is **A = F · R** (last transformation on the left). Multiply matrices in reverse order of application.

**Worked example:** Rotate by −π then reflect through x₁-axis
- R = `[[−1, 0], [0, −1]]`, F = `[[1, 0], [0, −1]]`
- A = FR = `[[−1, 0], [0, 1]]`

**Sanity check with basis vectors** (safest method for compositions):
- Apply T to **e**₁ = (1,0) → that becomes column 1 of A
- Apply T to **e**₂ = (0,1) → that becomes column 2 of A

---

## 3. Matrix from a Coordinate Formula

If T(x₁, x₂, ..., xₙ) = (linear combos of xᵢ), just read off the coefficients row by row.

**Example:** T(x₁, x₂, x₃, x₄) = −4x₁ − 3x₂ − 2x₃ + 4x₄ maps ℝ⁴ → ℝ, so A is 1×4:

$$A = [\,-4 \ \ -3 \ \ -2 \ \ 4\,]$$

For T: ℝⁿ → ℝᵐ with multiple output components, each output component gives a row.

---

## 4. One-to-One and Onto Transformations

**One-to-one (injective):** T(**u**) = T(**v**) implies **u** = **v**.

**Equivalent conditions for T to be one-to-one:**
- The columns of A are linearly independent
- T(**x**) = **0** has only the trivial solution
- A has a **pivot in every column** (n pivots for n columns)

**Onto (surjective):** Every **b** in ℝᵐ is T(**x**) for some **x**.

**Equivalent conditions for T to be onto:**
- The columns of A span ℝᵐ
- A has a **pivot in every row** (m pivots for m rows)

**Quick size check:**

| T: ℝⁿ → ℝᵐ | Can it be one-to-one? | Can it be onto? |
|---|---|---|
| n < m (tall matrix) | Yes | No |
| n = m (square) | Both possible (together) | Both possible (together) |
| n > m (wide matrix) | No | Yes |

---

## 5. Possible Echelon Forms

**Echelon form rules:**
1. All zero rows are at the bottom
2. Each leading entry is strictly to the right of the leading entry in the row above
3. Entries below a leading entry (pivot) are zero

**For a one-to-one T: ℝⁿ → ℝᵐ (matrix is m×n):**
- Need pivot in every column → n pivots total
- Zero rows fill remaining (m − n) rows at the bottom
- Pivots must sit in rows 1, 2, ..., n and columns 1, 2, ..., n (staircase forced)

**Example:** T: ℝ³ → ℝ⁴ one-to-one → only possible echelon form is

$$\begin{bmatrix} \blacksquare & * & * \\ 0 & \blacksquare & * \\ 0 & 0 & \blacksquare \\ 0 & 0 & 0 \end{bmatrix}$$

**For an onto T: ℝⁿ → ℝᵐ (matrix is m×n):**
- Need pivot in every row → m pivots total
- Pivots can be in various columns, but every row must have one

---

## 6. Problem-Solving Checklist

Before choosing a matrix option:
1. **Check dimensions.** T: ℝⁿ → ℝᵐ ⟹ matrix is m×n.
2. **Count pivots.**
   - One-to-one → pivot in every column
   - Onto → pivot in every row
3. **Verify echelon rules.** No zero row above a nonzero row; pivots step down-right.
4. **Test with basis vectors** for compositions to avoid multiplication errors.

---
### Related
- **Hub:** [[Linear Algebra]]
- **Previous:** [[Linear Algebra 1.1-1.4 - Systems of Linear Equations]] · **Next:** [[Linear Algebra 1.10 & 2.1 - Applications and Matrix Operations]]

