---
tags:
  - school/math/linear-algebra
aliases:
  - "Linear_Algebra_3.1_Study_Notes"
---
[[Linear Algebra]]
# Linear Algebra Study Notes — Section 3.1 (Introduction to Determinants)

**Coverage:** Determinants of 2×2 and 3×3 matrices, cofactor expansion (any row/column), minors and cofactors, sign patterns, triangular matrix shortcut, Sarrus' rule, and strategic row/column selection.

---

## 1. What Is a Determinant?

The **determinant** is a single number $\det(A)$ (also written $|A|$) computed from a **square** matrix that tells you important geometric and algebraic information:

- $\det(A) \neq 0 \iff A$ is invertible
- $\det(A) = 0 \iff$ columns of $A$ are linearly dependent
- $|\det(A)|$ = volume/area scaling factor of the linear transformation $\mathbf{x} \mapsto A\mathbf{x}$
- Sign of $\det(A)$ tells you whether orientation is preserved or reversed

**Determinants are only defined for square matrices.**

---

## 2. The 2×2 Case (Memorize This)

$$\det\begin{bmatrix} a & b \\ c & d \end{bmatrix} = ad - bc$$

**Mnemonic:** "main diagonal minus anti-diagonal."

**Examples:**
- $\det\begin{bmatrix}5&1\\6&-5\end{bmatrix} = (5)(-5) - (1)(6) = -25 - 6 = -31$
- $\det\begin{bmatrix}0&6\\4&5\end{bmatrix} = (0)(5) - (6)(4) = -24$

---

## 3. Minors and Cofactors

### 3.1 Minor $M_{ij}$
The **$(i,j)$-minor** of $A$ is the determinant of the smaller matrix obtained by **deleting row $i$ and column $j$** from $A$.

### 3.2 Cofactor $C_{ij}$
The **$(i,j)$-cofactor** is the minor with a sign attached:
$$C_{ij} = (-1)^{i+j} M_{ij}$$

The factor $(-1)^{i+j}$ flips sign in a checkerboard pattern.

### 3.3 Sign Pattern (Checkerboard) ⭐
$$\begin{bmatrix} + & - & + & - & \cdots \\ - & + & - & + & \cdots \\ + & - & + & - & \cdots \\ - & + & - & + & \cdots \\ \vdots & & & & \ddots \end{bmatrix}$$

- Top-left is always **+**
- Adjacent entries alternate signs (horizontally and vertically)
- Quick check: sign is **+** if $i + j$ is even, **−** if $i + j$ is odd

---

## 4. Cofactor Expansion (The Main Formula)

### 4.1 Expansion Across Row $i$
$$\det(A) = a_{i1}C_{i1} + a_{i2}C_{i2} + \dots + a_{in}C_{in}$$

### 4.2 Expansion Down Column $j$
$$\det(A) = a_{1j}C_{1j} + a_{2j}C_{2j} + \dots + a_{nj}C_{nj}$$

**Key theorem:** You get the same answer no matter which row or column you expand along.

### 4.3 Row 1 Sign Pattern for a 3×3
$$\det(A) = +a_{11}M_{11} - a_{12}M_{12} + a_{13}M_{13}$$

### 4.4 Column 2 Sign Pattern for a 3×3
$$\det(A) = -a_{12}M_{12} + a_{22}M_{22} - a_{32}M_{32}$$

**⚠️ Do NOT skip the alternating sign** even when the matrix entry itself is negative. The sign comes from **position**, not from the entry.

---

## 5. Worked Example — Cofactor Expansion Across Row 1

$$A = \begin{bmatrix} 5 & 3 & -4 \\ 4 & 0 & 6 \\ 2 & 4 & 5 \end{bmatrix}$$

**Compute the three minors** (delete row 1, then each column):

$$M_{11} = \det\begin{bmatrix}0&6\\4&5\end{bmatrix} = 0 - 24 = -24$$

$$M_{12} = \det\begin{bmatrix}4&6\\2&5\end{bmatrix} = 20 - 12 = 8$$

$$M_{13} = \det\begin{bmatrix}4&0\\2&4\end{bmatrix} = 16 - 0 = 16$$

**Apply the sign pattern +, −, +:**
$$\det(A) = (5)(-24) - (3)(8) + (-4)(16) = -120 - 24 - 64 = -208$$

---

## 6. Worked Example — Cofactor Expansion Down Column 2

$$A = \begin{bmatrix} 1 & -1 & 6 \\ 6 & 5 & 1 \\ 5 & 6 & -5 \end{bmatrix}$$

**Compute the three minors** (delete column 2, then each row):

$$M_{12} = \det\begin{bmatrix}6&1\\5&-5\end{bmatrix} = -30 - 5 = -35$$

$$M_{22} = \det\begin{bmatrix}1&6\\5&-5\end{bmatrix} = -5 - 30 = -35$$

$$M_{32} = \det\begin{bmatrix}1&6\\6&1\end{bmatrix} = 1 - 36 = -35$$

**Apply the column 2 sign pattern −, +, −:**
$$\det(A) = -(-1)(-35) + (5)(-35) - (6)(-35) = -35 - 175 + 210 = 0$$

---

## 7. Strategic Choice — Least Computation ⭐

**Rule:** Expand along the row or column with the most **zeros**. Each zero entry kills a whole minor computation.

### 7.1 Example (like 3.1.11)
$$A = \begin{bmatrix} 3 & 8 & -6 & 6 \\ 0 & -4 & 5 & -1 \\ 0 & 0 & 1 & 3 \\ 0 & 0 & 0 & 5 \end{bmatrix}$$

**Column 1** has three zeros → expand there. Only one nonzero term remains, and the 3×3 minor is *also* triangular. Continue cascading.

### 7.2 Triangular Matrix Shortcut ⭐⭐
**If $A$ is triangular (upper or lower), then:**
$$\det(A) = \text{product of diagonal entries}$$

For the matrix above: $3 \cdot (-4) \cdot 1 \cdot 5 = -60$.

**Definitions:**
- **Upper triangular:** all entries below the main diagonal are 0
- **Lower triangular:** all entries above the main diagonal are 0
- **Diagonal:** both, so still just the product of diagonal entries

**Special case:** $\det(I_n) = 1$.

---

## 8. Sarrus' Rule (3×3 Diagonal Method)

**Only works for 3×3 matrices.** Do NOT try to extend to 4×4.

### 8.1 Setup
Write columns 1 and 2 to the right of the matrix:
$$\begin{array}{ccc|cc} a_{11} & a_{12} & a_{13} & a_{11} & a_{12} \\ a_{21} & a_{22} & a_{23} & a_{21} & a_{22} \\ a_{31} & a_{32} & a_{33} & a_{31} & a_{32} \end{array}$$

### 8.2 Compute
- **Add** three downward diagonals (top-left to bottom-right)
- **Subtract** three upward diagonals (bottom-left to top-right)

$$\det(A) = \underbrace{a_{11}a_{22}a_{33} + a_{12}a_{23}a_{31} + a_{13}a_{21}a_{32}}_{\text{downward}} - \underbrace{(a_{31}a_{22}a_{13} + a_{32}a_{23}a_{11} + a_{33}a_{21}a_{12})}_{\text{upward}}$$

### 8.3 Worked Example (like 3.1.17)
$$A = \begin{bmatrix} -1 & 1 & -4 \\ -4 & -3 & 1 \\ 1 & 5 & 4 \end{bmatrix}$$

**Downward:**
- $(-1)(-3)(4) = 12$
- $(1)(1)(1) = 1$
- $(-4)(-4)(5) = 80$
- **Sum:** $93$

**Upward:**
- $(1)(-3)(-4) = 12$
- $(5)(1)(-1) = -5$
- $(4)(-4)(1) = -16$
- **Sum:** $-9$

**Result:** $93 - (-9) = 102$

---

## 9. Choosing a Method — Decision Tree

```
Is A triangular (upper, lower, or diagonal)?
  YES → product of diagonal entries. DONE.
  NO ↓
Does A have a row or column with lots of zeros?
  YES → cofactor-expand along that row/column
  NO ↓
Is A a 3×3 with no zero-rich row?
  YES → use Sarrus' rule (fast)
  NO → cofactor expansion, pick any row/column
```

---

## 10. Properties Worth Knowing Now

Some properties are covered more in later sections but come up here:

- **Zero row or column** → $\det(A) = 0$
- **Two identical rows/columns** → $\det(A) = 0$
- **Row/column of all zeros** below a nonzero row → still $\det(A) = 0$
- **Triangular matrices** → product of diagonal (see §7.2)
- Swapping two rows/columns **flips the sign** of the determinant
- Multiplying a row/column by $k$ multiplies $\det(A)$ by $k$
- Adding a multiple of one row to another does **not** change $\det(A)$
- $\det(A^T) = \det(A)$ — so expanding along a row of $A$ is the same as expanding down a column of $A^T$

---

## 11. Common Mistakes to Avoid ⚠️

1. **Forgetting the alternating sign** in cofactor expansion. The formula is $+a_{i1}M_{i1} - a_{i2}M_{i2} + a_{i3}M_{i3}$ regardless of whether the entries $a_{ij}$ are positive or negative.

2. **Confusing minor $M_{ij}$ with cofactor $C_{ij}$.** The cofactor includes the $(-1)^{i+j}$ sign; the minor doesn't.

3. **Deleting the wrong row/column when computing minors.** For $M_{12}$ delete row 1 AND column 2 — not just one of them.

4. **Applying Sarrus' rule to 4×4 or larger matrices.** It only works for 3×3.

5. **Sign errors on 2×2 minors.** Always $ad - bc$, not $ad + bc$ or $bc - ad$.

6. **Forgetting that a triangular matrix's determinant is diagonal-product.** Students often burn time cofactor-expanding when the shortcut is right there.

7. **Not checking for a zero-rich row or column** before starting. Save yourself work by scanning first.

8. **Computing determinants of non-square matrices.** Undefined — only square matrices have determinants.

---

## 12. Sign Reference — 3×3 Position Signs

$$\begin{bmatrix} + & - & + \\ - & + & - \\ + & - & + \end{bmatrix}$$

Use this to instantly read off the sign in front of $M_{ij}$ during any cofactor expansion. Position (1,1) is always +.

---

## 13. Master Procedure — Cofactor Expansion

### 13.1 Given an $n \times n$ matrix $A$, compute $\det(A)$
```
1. Pick a row or column with the most zeros (call it row i or column j)
2. For each nonzero entry a_{ij} in that row/column:
   a. Delete row i and column j to get the (n-1)×(n-1) minor matrix
   b. Compute the minor M_{ij} = det of that smaller matrix
   c. Attach the sign (-1)^(i+j) to get the cofactor C_{ij}
   d. Multiply: a_{ij} × C_{ij}
3. Sum all the products from step 2
```

### 13.2 Special Shortcuts
- **Triangular?** → multiply diagonal entries. Skip everything else.
- **Row/column of zeros?** → $\det = 0$. Skip everything else.
- **Two equal rows/columns?** → $\det = 0$. Skip everything else.
- **3×3 with no zeros?** → Sarrus' rule is often fastest.

---

## 14. Formula Recap

| Situation | Formula |
|-----------|---------|
| 2×2 determinant | $ad - bc$ |
| 3×3 cofactor across row 1 | $a_{11}M_{11} - a_{12}M_{12} + a_{13}M_{13}$ |
| Cofactor sign | $C_{ij} = (-1)^{i+j}M_{ij}$ |
| Triangular matrix | Product of diagonal entries |
| Identity matrix | $\det(I_n) = 1$ |
| Transpose | $\det(A^T) = \det(A)$ |
| Sarrus (3×3 only) | (Sum of 3 down diagonals) − (Sum of 3 up diagonals) |

---

## 15. Test-Day Workflow

1. **Scan the matrix first** — look for triangular structure, zero rows/columns, or a row/column dominated by zeros. Don't just start cranking.
2. **Choose your method:**
   - Triangular → diagonal product
   - Zero-rich row/col → cofactor expansion there
   - 3×3 with no zeros → Sarrus
3. **When cofactor-expanding, write the sign pattern first** — this prevents forgetting the alternation.
4. **Compute minors carefully** — a 2×2 sign error propagates through everything.
5. **Double-check with a different row/column** if you have time. The answer must match.
6. **Sanity check:** if you notice two rows are equal or a row is all zeros, $\det = 0$ instantly.

---

## 16. When Section 3.1 Meets Section 2.9

Watch for these bridging ideas — they often appear on tests:

- $\det(A) = 0$ ⇔ columns of $A$ are linearly dependent ⇔ $A$ is not invertible ⇔ Nul $A \neq \{\mathbf{0}\}$ ⇔ rank $A < n$
- $\det(A) \neq 0$ ⇔ $A$ is invertible ⇔ columns of $A$ form a basis for $\mathbb{R}^n$ ⇔ rank $A = n$
- For an $n \times n$ matrix, "$\det(A) \neq 0$" is one more equivalent condition to add to the Invertible Matrix Theorem

Good luck! 📝

---
### Related
- **Hub:** [[Linear Algebra]]
- **Previous:** [[Linear Algebra 2.9 - Dimension and Rank]] · **Next:** [[Linear Algebra 3.2 - Properties of Determinants]]
