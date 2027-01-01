# Historical inputs and raw measurements

Each recipe links to its reconstructed command below.
The original runs used seed 149. The local input files under
`research/datasets/historical/` are excluded from Git. To reconstruct them
in a fresh checkout, create that directory and run the recipes below from
the repository root. Preserve family and batch order.

| Recipe | Input | JSON | Batches | Matrices |
|---|---|---|---:|---:|
| [dense_small](#dense_small) | `dense_small.txt` | [JSON](../results/historical/dense_small.json) | 7 | 1,375 |
| [dense_large](#dense_large) | `dense_large.txt` | [JSON](../results/historical/dense_large.json) | 14 | 1,023 |
| [pivoting](#pivoting) | `pivoting.txt` | [JSON](../results/historical/pivoting.json) | 18 | 870 |
| [structured](#structured) | `structured.txt` | [JSON](../results/historical/structured.json) | 21 | 894 |
| [cache](#cache) | `cache.txt` | [JSON](../results/historical/cache.json) | 12 | 285 |

The [generator](../../scripts/generate.py) resets NumPy's random stream for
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

The [input audit](../work/audit/inputs.py) compared each header, determinant, shape
and parsed element with the current generator in order, and checked EOF.
All 4,447 matched [numerically](../work/audit/logs/inputs.log). The
[C++ parser](../../src/io.cpp) independently checks finite values and full input
consumption. This comparison does not establish historical package versions.

`structured` uses 15 matrices at 256 versus 10 in `pivoting`, then adds
1024. The extra draws also affect the 512 inputs. Generate a matched
`no_swap` control with the entire structured schedule before attributing
cross-file differences to matrix structure.


## Recipes

The commands reproduce the original arguments with only the output directory
updated. Use a fresh directory or enable shell overwrite protection first:

```bash
mkdir -p research/datasets/historical
set -C
```

### `dense_small`

```bash
python3 scripts/generate.py --family dense --seed 149 \
    --batch 2 500 --batch 3 500 --batch 4 200 --batch 5 100 \
    --batch 6 50 --batch 7 20 --batch 8 5 > research/datasets/historical/dense_small.txt
```

### `dense_large`

```bash
python3 scripts/generate.py --family dense --seed 149 \
    --batch 12 200 --batch 16 200 --batch 24 150 --batch 32 100 \
    --batch 48 100 --batch 64 100 --batch 96 50 --batch 128 50 \
    --batch 192 25 --batch 256 20 --batch 384 10 --batch 512 10 \
    --batch 768 5 --batch 1024 3 > research/datasets/historical/dense_large.txt
```

### `pivoting`

```bash
python3 scripts/generate.py --family no_swap dense max_swap --seed 149 \
    --batch 16 100 --batch 32 100 --batch 64 50 --batch 128 25 \
    --batch 256 10 --batch 512 5 > research/datasets/historical/pivoting.txt
```

### `structured`

```bash
python3 scripts/generate.py --family triangular sparse singular --seed 149 \
    --batch 16 100 --batch 32 100 --batch 64 50 --batch 128 25 \
    --batch 256 15 --batch 512 5 --batch 1024 3 > research/datasets/historical/structured.txt
```

### `cache`

```bash
python3 scripts/generate.py --family no_swap --seed 149 \
    --batch 63 50 --batch 64 50 --batch 65 50 \
    --batch 127 25 --batch 128 25 --batch 129 25 \
    --batch 255 15 --batch 256 15 --batch 257 15 \
    --batch 511 5 --batch 512 5 --batch 513 5 > research/datasets/historical/cache.txt
```
