---
tags:
  - school/math/stats
aliases:
  - "Stats 12.3"
---
[[Stats 12.2 - Chi-Square Independence and Homogeneity]]

## Chi-Square Tests: Complete Study Summary

### The Four Types of Tests You Practiced

|Test|When to use|df|
|---|---|---|
|**Independence / Homogeneity**|Two categorical variables, one sample — are they related?|(r−1)(c−1)|
|**Goodness-of-Fit (model)**|Does data follow a probability distribution (Poisson, etc.)?|k−1|
|**Goodness-of-Fit (known dist.)**|Does one group match a reference distribution?|k−1|
|**McNemar's Test**|Two proportions, **dependent/paired** samples|1|

---

### 1. Hypothesis Templates (memorize)

**Independence / Homogeneity:**

- H₀: Variables are independent (proportions equal across groups)
- H₁: Variables are dependent (at least one proportion differs)

**Goodness-of-Fit:**

- H₀: Data _does_ follow the proposed distribution
- H₁: Data does _not_ follow the proposed distribution

**McNemar's (two proportions, paired):**

- H₀: p₁ = p₂
- H₁: p₁ ≠ p₂ (or > or <, depending on wording)

🔑 **Key rule:** H₀ always contains the equality / "no effect" / "matches model" case.

**Wording cues for one vs. two tailed:**

- "differ / different / not equal" → two-tailed (≠)
- "greater / higher / better" → right-tailed (>)
- "less / lower / worse" → left-tailed (<)

---

### 2. Test Statistic Formulas

#### General Chi-Square

χ02=∑(Oi−Ei)2Ei\chi_0^2 = \sum \frac{(O_i - E_i)^2}{E_i}χ02​=∑Ei​(Oi​−Ei​)2​

**Expected count formulas:**

- Goodness-of-fit: **E = n·p**
- Independence table: **E = (row total × column total) / grand total**

#### McNemar's (this textbook's convention)

χ02=(b−c)2b+c,df=1\chi_0^2 = \frac{(b - c)^2}{b + c}, \quad df = 1χ02​=b+c(b−c)2​,df=1

where b and c are the two **disagreement cells** of a 2×2 paired table.

---

### 3. Requirements Check (Goodness-of-Fit)

Both must be satisfied:

1. All expected counts ≥ 1
2. No more than 20% of expected counts < 5

If violated → **combine categories** (e.g., merge the tail into "4 or more") and rerun.

---

### 4. Decision Framework

|P-value vs. α|Decision|Conclusion phrasing|
|---|---|---|
|p ≤ α|Reject H₀|"Sufficient evidence that…"|
|p > α|Fail to reject H₀|"Not sufficient evidence that…"|

**Watch the α!** You saw α values of 0.01, 0.05, and 0.10 tonight — the same p-value can lead to different conclusions.

---

### 5. Problems You Worked Through

|Problem|Test type|Test stat|P-value|Decision|
|---|---|---|---|---|
|Socialism × Party|Independence|χ² ≈ 117.8|≈ 0|Reject H₀|
|Rocket hits (Poisson)|GoF (model)|χ² ≈ 0.107|≈ 0.999|Fail to reject|
|Motorcycle injuries|GoF (known dist.)|χ² ≈ 134.4|< 0.005|Reject H₀|
|Treatments A/B (46,26,13,21)|McNemar's|χ² ≈ 4.33|≈ 0.037|Reject at α=0.10|
|Happy vs. Healthy|McNemar's|χ² ≈ 4.29|≈ 0.038|Fail to reject at α=0.01|
|Treatments A/B (46,22,12,25)|McNemar's|χ² ≈ 2.94|≈ 0.086|Fail to reject at α=0.01|

---

### 6. Common Traps You Encountered

1. **Reversed hypotheses** (e.g., putting "dependent" in H₀) — H₀ is _always_ the "no effect" statement.
2. **Wrong df for goodness-of-fit** — this textbook uses k−1 (doesn't subtract for estimated parameters).
3. **McNemar's has multiple formulations** — this textbook uses (b−c)²/(b+c), no continuity correction.
4. **Confusing "differ" with directional** — "differ" = two-tailed (≠), not > or <.
5. **Categorical vs. quantitative** — chi-square is for **counts/frequencies**, not means.

---

### 7. Quick Recognition Guide

Ask yourself these questions in order:

1. **Are we measuring counts in categories?** → Chi-square family (yes, continue)
2. **How many variables?**
    - One variable, comparing to a distribution → **Goodness-of-Fit**
    - Two variables → continue
3. **Are the samples paired (same subjects measured twice)?**
    - Yes → **McNemar's**
    - No → **Independence / Homogeneity**

---
### Related
- **Hub:** [[Mathematical Stats]]
- **Previous:** [[Stats 12.2 - Chi-Square Independence and Homogeneity]] · **Next:** [[Stats 14.1]]
- **See also:** [[Stats 12.1 - Goodness-of-Fit Test]] (homework summary)
