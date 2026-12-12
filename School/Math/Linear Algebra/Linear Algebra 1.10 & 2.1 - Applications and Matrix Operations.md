---
tags:
  - school/math/linear-algebra
aliases:
  - "linear 1.10 & 2.1"
---
[[Linear Algebra]]
# Linear Algebra Notes: Sections 1.10 & 2.1

## Section 1.10 — Applications of Linear Systems

### 1. Setting Up a Vector Equation from a Word Problem

For mixture/nutrition problems where you're combining multiple ingredients to hit target amounts:

**Format:**

$$x_1 \mathbf{a}_1 + x_2 \mathbf{a}_2 + \cdots + x_n \mathbf{a}_n = \mathbf{b}$$

- Each **xᵢ** = number of servings/units of ingredient i (unknown)
- Each **aᵢ** = column vector of nutrients per unit of ingredient i
- **b** = column vector of target nutrient totals

**Row = one nutrient (protein, carb, fat, etc.). Column = one ingredient.**

**Example (cereal mixture):**

$$x_1 \begin{bmatrix} 110 \\ 4 \\ 18 \\ 2 \end{bmatrix} + x_2 \begin{bmatrix} 130 \\ 5 \\ 16 \\ 4 \end{bmatrix} = \begin{bmatrix} 295 \\ 11 \\ 43 \\ 7 \end{bmatrix}$$

---

### 2. Converting to a Matrix Equation Ax = b

The vector equation above is equivalent to:

$$\begin{bmatrix} 110 & 130 \\ 4 & 5 \\ 18 & 16 \\ 2 & 4 \end{bmatrix} \begin{bmatrix} x_1 \\ x_2 \end{bmatrix} = \begin{bmatrix} 295 \\ 11 \\ 43 \\ 7 \end{bmatrix}$$

**Common mistake:** Writing the right-hand side as an expanded product like
$\begin{bmatrix} 110x_1 & 130x_2 \\ 4x_1 & 5x_2 \\ \vdots & \vdots \end{bmatrix}$ is **wrong**. The matrix equation always has a **single column vector** on the right — the multiplication A**x** automatically combines terms (110x₁ + 130x₂ becomes one entry).

---

### 3. Solving the Matrix Equation

**By hand (small systems):**
- Use elimination between rows to find x₁, x₂, etc.
- Two equations with a shared column can often be subtracted to eliminate one variable.

**On a calculator (for 3×3 or larger, decimals):**
- TI-83/84: `2nd → MATRIX → EDIT`, enter augmented matrix [A | b], then `MATRIX → MATH → rref(` gives reduced row echelon form. Last column = solution.
- Online: any RREF calculator (Desmos matrix calculator, Symbolab, etc.).

**Interpreting results:**
- Unique solution → mixture can be prepared with those exact amounts
- No solution → mixture cannot be prepared
- Negative solution → mathematically valid but physically impossible (can't have negative servings)

---

### 4. Larger Diet Problems (n×n Systems)

Same idea, more ingredients. Example matrix equation for 4 ingredients supplying 4 nutrients:

$$\begin{bmatrix} 37 & 50 & 13 & 79 \\ 51 & 34 & 73 & 0 \\ 0 & 6 & 1.1 & 3.6 \\ 1.24 & 0.17 & 0.7 & 0.18 \end{bmatrix} \begin{bmatrix} x_1 \\ x_2 \\ x_3 \\ x_4 \end{bmatrix} = \begin{bmatrix} 32 \\ 44 \\ 3 \\ 0.9 \end{bmatrix}$$

- Rows: protein, carbohydrate, fat, calcium
- Columns: nonfat milk, soy flour, whey, isolated soy protein
- Always use `rref` on a calculator for these — hand computation is impractical.

---

## Section 2.1 — Matrix Operations

### 1. Matrix Addition and Scalar Multiplication

**Addition:** A + B is defined **only when A and B have the same size**. Add entry-by-entry.

**Scalar multiplication:** kA multiplies every entry of A by k.

**Example:** For A (2×3) and B (2×3):

$$A + 2B = \begin{bmatrix} a_{11} + 2b_{11} & a_{12} + 2b_{12} & a_{13} + 2b_{13} \\ a_{21} + 2b_{21} & a_{22} + 2b_{22} & a_{23} + 2b_{23} \end{bmatrix}$$

**When is a sum undefined?** When the matrices have different sizes. Don't fall for the "A is not square" distractor — squareness has nothing to do with addition.

---

### 2. Matrix Multiplication

**Size rule:** For AB to be defined, the number of **columns of A** must equal the number of **rows of B**.

$$\underbrace{A}_{m \times n} \cdot \underbrace{B}_{n \times p} = \underbrace{AB}_{m \times p}$$

- Inner dimensions must match (that's the n)
- Outer dimensions give the product's size (m × p)

**How to compute entry (i, j) of AB:** Dot the ith row of A with the jth column of B.

$$(AB)_{ij} = a_{i1}b_{1j} + a_{i2}b_{2j} + \cdots + a_{in}b_{nj}$$

**Example:**

$$\begin{bmatrix} 4 & -6 \\ -8 & 12 \end{bmatrix}\begin{bmatrix} 4 & -1 \\ 8 & 1 \end{bmatrix}$$

- Entry (1,1): 4(4) + (−6)(8) = −32
- Entry (1,2): 4(−1) + (−6)(1) = −10
- Entry (2,1): −8(4) + 12(8) = 64
- Entry (2,2): −8(−1) + 12(1) = 20

---

### 3. Key Properties AND Common Traps

**Matrix multiplication is NOT commutative:** AB ≠ BA in general.

**Finding k so that AB = BA:**
- Compute both AB and BA symbolically (leaving k as a variable)
- Set corresponding entries equal
- Solve for k
- **Verify** the same k works for all entries

**Matrix cancellation FAILS:** AB = AC does **not** imply B = C.
- You can find distinct matrices B and C with AB = AC.
- Example: A = `[[4, −6], [−8, 12]]` has AB = AC for B = `[[4, −1], [8, 1]]` and C = `[[−2, −7], [4, −3]]`.

**AB = 0 does NOT imply A = 0 or B = 0.**
- Nonzero matrices can multiply to give the zero matrix.

---

### 4. Constructing B so that AB = 0

To make each column of B satisfy A·(column) = 0:
1. Solve the homogeneous system A**x** = 0
2. Write the general solution (usually one free variable → columns of form t·**v**)
3. Pick two different nonzero values of the free variable → two columns

**Example:** For A = $\begin{bmatrix} 4 & -16 \\ -3 & 12 \end{bmatrix}$, solving A**x** = 0 gives x₁ = 4x₂.

General solution: $\begin{bmatrix} 4t \\ t \end{bmatrix}$. Pick t = 1 and t = 2:

$$B = \begin{bmatrix} 4 & 8 \\ 1 & 2 \end{bmatrix}$$

---

### 5. Finding Columns of B Given A and AB

If A**b**ⱼ = (jth column of AB), then each column of B is found by solving a linear system.

**Example:** Given A = $\begin{bmatrix} 1 & -4 \\ -4 & 5 \end{bmatrix}$ and AB has first column $\begin{bmatrix} -1 \\ -7 \end{bmatrix}$:

Solve $\begin{cases} x - 4y = -1 \\ -4x + 5y = -7 \end{cases}$ → gives **b**₁ = $\begin{bmatrix} 3 \\ 1 \end{bmatrix}$.

Repeat for each column of AB to build all columns of B.

**Sanity check:** Multiply A · **b**ⱼ and confirm you get the correct column of AB.

---

## Quick Reference: What's Defined vs Undefined?

| Operation | Requirement |
|---|---|
| A + B | Same size |
| kA | Always defined |
| AB | (# cols of A) = (# rows of B) |
| Aᵀ | Always defined |

---

## Problem-Solving Checklist

Before jumping to computation:
1. **Check sizes.** Is the operation even defined?
2. **For sums/differences:** entries line up 1-to-1.
3. **For products:** row-of-A dot column-of-B, and know the result size (outer dims).
4. **For "find B" problems:** set up A**b**ⱼ = target column and solve one system per column.
5. **Verify by multiplying out** at the end — cheap insurance.

---
### Related
- **Hub:** [[Linear Algebra]]
- **Previous:** [[Linear Algebra 1.9 - Linear Transformations]] · **Next:** [[Linear Algebra 2.2 - Inverse of a Matrix]]
