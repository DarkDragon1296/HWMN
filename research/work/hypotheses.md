# Exploratory hypotheses

These questions reflect earlier observations. [Step 1](experiments/01-dense-small.md)
supports H1 for the historical small dense run. H3 and H5 still need isolated
measurements. Use independent runs for confirmation.

| ID | Prediction | Evidence to seek |
|---|---|---|
| H1 | Contiguous storage reduces complete determinant time. | Matched layout ratios, steps 1–5 |
| H2 | Jg gains relatively as swaps increase. | Verified pivot counts and family penalties, 3, 7–8 |
| H3 | Copy cost declines as a share of full elimination time with dimension. | Direct copy and in-place timings, 6–7 |
| H4 | Power-of-two effects depend on memory access. | Repeat neighborhoods, traversal and counters, 5, 8–9 |
| H5 | Minor allocations strongly affect recursion. | Growth and allocation evidence, 1, 6 |
| H6 | Sparse and triangular inputs give limited savings with dense loops. | Matched controls, 4 |
| H7 | Early exit increases preparation's relative cost. | Singular scaling, copy and in-place measurements, 4, 6–7 |
| H8 | Layout changes constants while preserving elimination complexity. | Operation counts and empirical scaling, 2, 4, 7 |
