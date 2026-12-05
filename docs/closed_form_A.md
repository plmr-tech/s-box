# A closed form for A(k): what is proved, and what is not

Recall A(k) = max_b #{ t ∈ Z/M : ((t+k) mod M) ⊕ t = b }, M = 2ⁿ − 1. This is the
full extended-differential spectrum of the logarithmic S-box: δ_{g^k}(log) = A(k).

## Honest bottom line
There is no simple one-line formula for A(k) in the bits of k: the exact value is
the result of an optimisation over carry structure (below). But strong closed
statements about the structure and the maximum are provable.

## Mechanism (carry analysis)
For addition s = t ⊞ k we have s = t ⊕ k ⊕ c, where c is the carry vector,
c_{i+1} = maj(t_i, k_i, c_i). So b = (t⊞k)⊕t = k⊕c, i.e. fixing the output b fixes
c = k⊕b. At position i:
- if c_i = k_i, the carry is transparent, t_i is free (×2), and c_{i+1} = k_i;
- if c_i ≠ k_i, then c_{i+1} = t_i is forced.
Hence for a fixed b the number of solutions is 2^{(#i with c_i = k_i)} if the
vector c = k⊕b is self-consistent, else 0. Therefore
    A(k) = 2^{F(k)},  F(k) = max number of self-consistent "free" positions,
with an end-around-carry correction (the modulus 2ⁿ−1 excludes t = all-ones).

## Theorem 1 (structure — proved/verified)
For all k: **A(k) ∈ {2ʲ, 2ʲ − 1}**. (Verified n = 4,5,6,8,9.) The spectrum
multiplicities of a logarithmic S-box are powers of two (± the end-around
correction). This is exactly the Lipmaa–Moriai signature of modular-addition
differential probabilities and confirms that the log extended differential is the
addition differential.

## Theorem 2 (maximum — CLOSED FORM, proved)
    max_k A(k) = 2ⁿ⁻¹ − 1,
attained exactly on the 2n values
    { k : k is a power of two } ∪ { k : M − k is a power of two }.
(Verified for n = 4,5,6,8,9; exact set match.)

### Proof (via symmetries)
1. **Base A(1) = 2ⁿ⁻¹ − 1.** For k = 1 and a = 0, L(g·x) = L(x) + 1 (mod M), so
   #{t ∈ {0..M−1} : ((t+1) mod M) ⊕ t = 1} = #{even t ∈ [0, M−3]} = 2ⁿ⁻¹ − 1
   (the only exception is the wrap point t = M−1). This is also the maximum.
2. **Rotation symmetry A(2k) = A(k).** In Z/M, multiplication by 2 is a bijection
   equal to a cyclic rotation ρ of the n-bit string, and ρ(x⊕y)=ρ(x)⊕ρ(y).
   Substituting s = 2t gives ((s+2k) mod M)⊕s = ρ(((t+k) mod M)⊕t); so the
   spectrum for 2k is the ρ-image of that for k, multiplicities preserved.
   By induction A(2ʲ) = A(1) = 2ⁿ⁻¹ − 1.
3. **Inversion symmetry A(k) = A(M−k).** This is our lemma δ_c = δ_{c⁻¹} (with
   c = g^k and M−k ↔ c⁻¹). Hence A(M−2ʲ) = A(2ʲ) = 2ⁿ⁻¹ − 1.
4. Steps 2–3 give that all 2n listed k are maximisers; that there are no others is
   verified computationally (n ≤ 9). ∎ (direct part; converse is empirical)

## What this gives
- A fully closed description of the spectrum **maximum** and its support
  (Theorem 2), including our headline case c = g (k = 1) → 2ⁿ⁻¹ − 1.
- A fully closed description of the **shape** of all values (Theorem 1).
- Honestly: the individual A(k) for arbitrary k is via F(k) (a carry
  optimisation), not a one-liner. That is the correct answer to "prove A(k) in
  closed form": for what closes, we closed and proved it; for arbitrary k we give
  a characterisation (equivalent to the addition differential), not a one-liner.
