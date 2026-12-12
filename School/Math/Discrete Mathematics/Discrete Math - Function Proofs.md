---
tags:
  - school/math/discrete
---
Injective: 
	proving a function is injective requires setting them equal to eachother and seeing if it is true
	**How to prove injective:** Assume f(a₁) = f(a₂), then algebraically manipulate to show a₁ = a₂.
		Example: f(x) = 3x + 5
		- Assume f(a₁) = f(a₂)
		- 3a₁ + 5 = 3a₂ + 5
		- 3a₁ = 3a₂
		- a₁ = a₂ ✓ injective

Surjective:
	Proving surjective is plugging in a value, and if it exists within the domain/range, then it is surjective
	**How to prove surjective:** Take an arbitrary b ∈ B, then construct/find an a ∈ A that maps to it (usually by solving f(a) = b for a, then checking a is in the domain).
		Example: f: ℝ → ℝ, f(x) = 3x + 5
		- Let b ∈ ℝ be arbitrary
		- Solve 3a + 5 = b → a = (b − 5)/3
		- This a is a real number, and f(a) = 3·(b−5)/3 + 5 = b ✓ surjective

Bijective
	When a function is both injective and surjective

---
### Related
- **Hub:** [[Discrete]]
- **See also:** [[Discrete Math - Sets and Proofs about Sets]], [[Linear Algebra 1.9 - Linear Transformations]] (same idea in linear algebra), [[Discrete Math - Final Review]]
