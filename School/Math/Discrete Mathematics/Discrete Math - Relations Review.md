---
tags:
  - school/math/discrete
---
**Review for Exam 3**
Created On: 6/3/2026
Tags:  [[Discrete Math - Final Review]]

Pillar 1: Relations
- A relation is a simple way to describe how elements of two sets (or one) are linked.

- 3 main properties; 
	- Reflexive: Does every element relate to itself? X=X?
	- Symmetric: If a related to b, does be also relate to a? 
		- if Bob is Alice's sibling, then is Alice Bob's sibling?
	- Transitive: if a relates to b, and b relates to c, then does a relate to c?

**Equivalence Relation**: If a relation is reflexive, symmetric, and transitive
**Partitions**: An equivalence relation breaks a set into separate, non-overlapping groups called **partitions**. Every element belongs to exactly one group

**Notes From the Textbook: Section 1.5.4**
- A relation R on a set A is transitive provided for all x, y, z ∈ A, if xRy and
yRz, then xRz.

Example 1:
*Consider the relation ∼ on the set of students in your Discrete Math course*
*that holds of two students, provided they have some other class together. Is*
*this relation transitive?*
*Solution. No, not necessarily (although for some sets of students it could be).*
*For example, suppose Alice has another class with Bruce, say Introduction to*
*Programming. Carlos is not in Intro to Programming, but he and Bruce are*
*both in Organic Chemistry. So then Alice∼Bruce and Bruce∼Carlos, but it*
*might not be the case that Alice∼Carlos (since Alice need not be in Organic*
*Chemistry with Carlos).*

Example 2:
*Consider the set of all students in your Discrete Mathematics class, and define
the relation ∼ that holds of students a and b (so a ∼ b is true), provided a is
taller than b. Prove that this relation is transitive.
Solution. The definition of transitive is an implication, so we can try a direct
proof.
Proof. Let a, b, and c be arbitrary students in your Discrete Math course.
Assume, a ∼ b and b ∼ c. That means that a is taller than b, and that b is taller
than c. But then surely a must be even taller than c than they are taller than b,
so we have that a ∼ c is true as well. Thus ∼ is transitive on this set.*

- Proving that a relation is NOT transitive takes nothing more than finding the counter example
	- elements a,b,c such that a~b b~c but a~/c

Quiz Example: 
	- Define a relation R on Z as xRy iff x^2 + y^2 is even. Prove that R is an equivalence relation. Describe its equivalence classes.
		- x has the same parity as x even if x^2
		- so x^2 and y^2 have the same parity
**Reflexive.** Let x ∈ ℤ be arbitrary. Then x² + x² = 2x², which is even. So xRx. ✓

**Symmetric.** Let x, y ∈ ℤ and suppose xRy. Then x² + y² is even. Since addition is commutative, y² + x² = x² + y² is also even, so yRx. ✓

**Transitive.** Let x, y, z ∈ ℤ and suppose xRy and yRz. Then x² + y² is even and y² + z² is even. Adding these:

(x2+y2)+(y2+z2)=x2+z2+2y2(x^2 + y^2) + (y^2 + z^2) = x^2 + z^2 + 2y^2(x2+y2)+(y2+z2)=x2+z2+2y2

The left side is a sum of two even numbers, so it's even. Subtracting the even number 2y² from both sides, x² + z² is even. Therefore xRz. ✓

Since R is reflexive, symmetric, and transitive, **R is an equivalence relation.** ∎

### Equivalence classes

From the key observation, xRy holds exactly when x and y have the same parity. So there are **two equivalence classes**:

- **[0] = the even integers** = {..., −4, −2, 0, 2, 4, ...} = {2k : k ∈ ℤ}
- **[1] = the odd integers** = {..., −3, −1, 1, 3, ...} = {2k + 1 : k ∈ ℤ}

Every integer is related to every other integer of the same parity, and to none of the opposite parity. These two classes partition ℤ, as expected.

---
### Related
- **Hub:** [[Discrete]]
- **See also:** [[Discrete Math - Sequences Review]] (Exam 3), [[Discrete Math - Graph Theory]] (Exam 3), [[Discrete Math - Final Review]]
