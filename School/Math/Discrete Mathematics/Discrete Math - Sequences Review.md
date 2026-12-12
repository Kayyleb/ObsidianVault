---
tags:
  - school/math/discrete
---
**Review for Exam 3**
Created On: 6/3/2026
Tags: [[Tags/Discrete]]

Pillar 2: Sequences & Induction
- Summary from the textbook

***A sequence is just an ordered list of numbers. The exam focuses on how to find the "rule" for these lists.***

- **Two Ways to Describe a Sequence:**
    - **Recursive Definition:** Tells you how to get the next number using the previous ones (e.g., "double the last number and add 1").
	    - A **recursive formula (recurrence relation)** gives a term using _previous_ terms, e.g. aₙ = 2aₙ₋₁ − aₙ₋₂, plus initial conditions like a₀ = 3, a₁ = 4. You must build up term by term.
		    - if a of n-1 is referenced it is a closed formula
	
    - **Closed Formula:** A "shortcut" that lets you calculate any term (like the 100th term) directly without knowing the ones before it.
	    - A **closed formula** gives aₙ directly from n, e.g. aₙ = n + 3. You can compute any term instantly.
- **Finding closed formulas by comparison:** Relating a mystery sequence to a known one
	  - Square numbers: 1, 4, 9, 16, … → sₙ = n²
	  - Triangular numbers: 1, 3, 6, 10, 15, … → Tₙ = n(n+1)/2
	  - Powers of 2: 1, 2, 4, 8, … → aₙ = 2ⁿ
	  - Fibonacci: 1, 1, 2, 3, 5, 8, … → Fₙ = **Fₙ₋₁ + Fₙ₋₂**

![[Pasted image 20260604022527.png]]
The two operations that connect sequences: the **sequence of differences** dₙ = aₙ₊₁ − aₙ, and **partial sums** bₙ = a₀ + a₁ + ⋯ + aₙ. They're inverses of each other — the original sequence is the partial sums of its own differences.

- **Arithmetic vs. Geometric Growth:**
    - **Arithmetic:** You add the same number every time.
    - **Geometric:** You multiply by the same number every time.
    
- **Polynomial Fitting:** If a sequence isn't arithmetic or geometric, you look at the **differences between terms**. if the differences eventually become constant, the rule is a **polynomial** (like n2 or n3).
		Example: 
		- **Worked example (Example 4.3.6):** Find a formula for 3, 7, 14, 24, … (a₁ = 3).
			1. First differences: 4, 7, 10, … — arithmetic. Second differences: 3, 3, … — constant. So it's **Δ²-constant → degree 2**: aₙ = an² + bn + c.
			2. Work backward one step to get a₀ = 2 (subtract the first difference 1 from 3). Plugging n=0 gives **c = 2**.
			3. Plug in n=1 and n=2: 3 = a + b + 2 and 7 = 4a + 2b + 2.
			4. Solve: a = 3/2, b = −1/2. So **aₙ = (3/2)n² − (1/2)n + 2**.

- **The Characteristic Root Technique:** A specific algebraic method used to solve more complex "Fibonacci-style" recursive rules.
	- for sequences that dont have constant differences (expo growth)
	- **The core idea:** guess that the solution looks like aₙ = rⁿ. Plug it in:
		![[Pasted image 20260604023627.png]]
**The recipe (distinct roots):**

1. Write the recurrence as aₙ − (coeff)aₙ₋₁ − (coeff)aₙ₋₂ = 0.
2. Form the characteristic equation r² − (coeff)r − (coeff) = 0.
3. Solve for the two roots r₁, r₂.
4. General solution: aₙ = a·r₁ⁿ + b·r₂ⁿ.
5. Plug in a₀ and a₁ to solve for a and b.

- **Mathematical Induction:** This is a formal way to **prove** a rule is true for every single number forever. Think of it like climbing a ladder:
    - **Base Case:** Prove you can get on the first rung.
    - **Inductive Step:** Prove that **if** you are on any rung (k), you can always reach the next rung (k+1).
The big payoff: proving the formulas from earlier sections actually hold for _all_ n.

**The structure (memorize this skeleton):**

> Let P(n) be the statement "…". **Base case:** Show P(0) (or P(1), or whatever the smallest n is) is true — usually by direct computation. **Inductive case:** Let k ≥ 0 be arbitrary. _Assume P(k) is true_ (this is the **inductive hypothesis**). Then prove P(k+1) follows. Conclude: by the principle of mathematical induction, P(n) holds for all n.

The mental image is **dominoes**: the base case tips the first one; the inductive step guarantees each one knocks over the next.

**Worked example (Example 4.5.1):** Prove 1 + 2 + ⋯ + n = n(n+1)/2 for all n ≥ 1.

- _Base case:_ P(1): 1 = 1·2/2 = 1. ✓
- *Inductive step:* Assume 1 + 2 + ⋯ + k = k(k+1)/2. Add (k+1) to both sides: 1+2+⋯+k+(k+1)=k(k+1)2+(k+1)=k(k+1)+2(k+1)2=(k+1)(k+2)21 + 2 + \cdots + k + (k+1) = \frac{k(k+1)}{2} + (k+1) = \frac{k(k+1) + 2(k+1)}{2} = \frac{(k+1)(k+2)}{2}1+2+⋯+k+(k+1)=2k(k+1)​+(k+1)=2k(k+1)+2(k+1)​=2(k+1)(k+2)​ which is P(k+1). ✓

**Divisibility example (4.5.2):** Prove 6ⁿ − 1 is a multiple of 5. The clever move in the inductive step: assume 6ᵏ − 1 = 5j, so 6ᵏ = 5j + 1, then multiply by 6: 6ᵏ⁺¹ = 30j + 6, subtract 1: 6ᵏ⁺¹ − 1 = 30j + 5 = 5(6j+1). ✓ The recurring skill is **algebraically locating the P(k) expression inside the P(k+1) expression** so you can substitute the hypothesis.

**Inequality example (4.5.3):** Prove n² < 2ⁿ for n ≥ 5. Base case P(5): 25 < 32. ✓ Inductive step uses (k+1)² = k² + 2k + 1 < 2ᵏ + 2k + 1 < 2ᵏ + 2ᵏ = 2ᵏ⁺¹ (the middle inequality works because 2k+1 < 2ᵏ for k ≥ 5).

**One warning the book stresses:** induction can "prove" false things if you're sloppy — the famous "all Canadians have the same eye color" fallacy fails because the inductive step secretly needs k ≥ 2 while only P(1) was established. Always check that your base case actually connects to your inductive step.

**PILLAR 3:** [[Discrete Math - Graph Theory]]

---
### Related
- **Hub:** [[Discrete]]
- **See also:** [[Discrete Math - Relations Review]] (Exam 3), [[Discrete Math - Graph Theory]] (Exam 3)
