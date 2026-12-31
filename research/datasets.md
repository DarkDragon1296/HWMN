# Historical inputs and raw measurements

Each recipe link points to the complete reconstructed command in the procedure.
The user confirmed the recipes and seed 149. Historical redirections refer to
the old locations. For a fresh run, redirect to a **new** file under
`research/datasets/` and record that invocation. Preserve family and batch order.

| Recipe | Input | JSON | Batches | Matrices |
|---|---|---|---:|---:|
| [dense_small](00-experimental-integrity.md#dense_small) | [TXT](datasets/historical/dense_small.txt) | [JSON](results/historical/dense_small.json) | 7 | 1,375 |
| [dense_large](00-experimental-integrity.md#dense_large) | [TXT](datasets/historical/dense_large.txt) | [JSON](results/historical/dense_large.json) | 14 | 1,023 |
| [pivoting](00-experimental-integrity.md#pivoting) | [TXT](datasets/historical/pivoting.txt) | [JSON](results/historical/pivoting.json) | 18 | 870 |
| [structured](00-experimental-integrity.md#structured) | [TXT](datasets/historical/structured.txt) | [JSON](results/historical/structured.json) | 21 | 894 |
| [cache](00-experimental-integrity.md#cache) | [TXT](datasets/historical/cache.txt) | [JSON](results/historical/cache.json) | 12 | 285 |

The [generator](../scripts/generate.py) resets NumPy's random stream for
each family and consumes the same draws including a shuffle. Unit lower and
upper triangular factors have determinant one, as does their product.
Off-diagonal entries are binary fractions. `no_swap` uses the product directly;
`dense` permutes rows and records the permutation sign; `max_swap` rotates
rows once, contributing sign \((-1)^{n-1}\). Thus the three pivoting families
share underlying values at matching positions. Actual solver swap counts
remain a Step 3 question.

`triangular` returns the upper factor. `sparse` multiplies unit bidiagonal
factors, producing a tridiagonal matrix of determinant one. `singular`
duplicates the first column into the second, giving determinant zero at all
tested dimensions. The cache dataset uses `no_swap` only.

The [input audit](audit/inputs.py) compared each header, determinant, shape
and parsed element with the current generator in order, and checked EOF.
All 4,447 matched [numerically](audit/logs/inputs.log). The
[C++ parser](../src/io.cpp) independently checks finite values and full input
consumption. This comparison does not establish historical package versions.

`structured` uses 15 matrices at 256 versus 10 in `pivoting`, then adds
1024. The extra draws also affect the 512 inputs. Generate a matched
`no_swap` control with the entire structured schedule before attributing
cross-file differences to matrix structure.
