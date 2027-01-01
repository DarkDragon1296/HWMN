# How matrix storage affects determinant calculation

## 1. Annotation

This study examines how storing a square matrix in a contiguous buffer
or in independently allocated rows affects the time required to compute
its determinant in C++. We investigate how the performance gap between
the two layouts varies with the algorithm and matrix dimension, and how
closely measured runtime growth follows the expected algorithmic complexity.

## 2. Theory

### 2.1. Matrix representations

`SqMatrixBf` (Bf) stores all $n^2$ elements in one row-major buffer.
`SqMatrixJg` (Jg) stores each row in a separate buffer. Jg can swap two
rows by exchanging their buffers, while Bf must exchange $n$ pairs of elements.

| Operation or resource | Bf | Jg |
|---|---:|---:|
| Element access | $O(1)$ | $O(1)$ |
| Row swap | $O(n)$ | $O(1)$ |
| Column swap | $O(n)$ | $O(n)$ |
| Deep copy | $O(n^2)$ | $O(n^2)$ |
| Allocations per nonempty matrix | $O(1)$ | $O(n)$ |
| Storage for elements | $O(n^2)$ | $O(n^2)$ |
| Additional storage for indexing | $O(1)$ | $O(n)$ |

A deep copy allocates $1$ buffer for Bf and $n+1$ buffers for Jg. The
trade-off is between fewer allocations when creating a matrix and cheaper
row swaps during pivoting.

### 2.2. Determinant algorithms

Both representations use the same [algorithm implementations](../include/detail/SqMatrixOp.tpp).
The bounds below assume fixed-cost arithmetic on `double` values and no
early termination.

| Algorithm | Time complexity | Main operation |
|---|---:|---|
| Recursive cofactor expansion | $O(n!)$ | Construct a minor for each term in the first row. |
| Gaussian elimination | $O(n^3)$ | Eliminate entries by subtracting full rows. |
| LU decomposition | $O(n^3)$ | Update the trailing submatrix and multiply the diagonal entries of $U$. |
| Bareiss elimination | $O(n^3)$ | Update the trailing submatrix using the current and previous pivots. |

## 3. Experimental Setup

- **Hardware**
  - AMD Ryzen 7 3700U, 4 cores and 8 hardware threads.
  - Per core: 32 KiB L1 cache. 
  - Per core: 512 KiB L2 cache. 
  - Shared L3: 4 MiB.
- **Software**
  - Arch Linux
  - GCC 16.2.1, C++20, Release build with `-O3`.
  - Google Benchmark 1.10.0, single-threaded execution.
- **Small dense workload**
  - Both layouts received identical `double` inputs.
  - 1,375 matrices across seven dimensions:

    | Dimension | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
    |---|---:|---:|---:|---:|---:|---:|---:|
    | Matrices | 500 | 500 | 200 | 100 | 50 | 20 | 5 |

- **Timing**
  - Bareiss and LU (§§4.1–4.3): three independent process launches with
    15 repetitions per case, randomized interleaving and a minimum
    benchmark time of 0.5 s.
  - Four-algorithm comparison (§4.4): one earlier Release run with seven
    repetitions per case. Gaussian elimination and recursion were measured
    only in this run for small dense matrices.
  - Timed the complete determinant call, including the working copy and
    its destruction. 
  - Each observation is CPU time per determinant averaged over a batch.

### 3.1. Matrix Generation

The [generator](../scripts/generate.py) uses NumPy with seed 149. It creates
a lower triangular matrix $L$ and an upper triangular matrix $U$, both with
ones on the diagonal. Their product has a known determinant:
$\det(LU)=\det(L)\det(U)=1$.

For example, generating a single 3×3 matrix with a fresh seed of 149 gives:

$$
L = \begin{bmatrix}
1 & 0 & 0 \\
-1/16 & 1 & 0 \\
1/8 & 1/16 & 1
\end{bmatrix},
\qquad
U = \begin{bmatrix}
1 & -1/8 & 3/32 \\
0 & 1 & -3/32 \\
0 & 0 & 1
\end{bmatrix}.
$$

$$
LU = \begin{bmatrix}
1 & -1/8 & 3/32 \\
-1/16 & 129/128 & -51/512 \\
1/8 & 3/64 & 1
\end{bmatrix}.
$$

For the dense dataset, the generator then permutes the rows. Each row
exchange reverses the determinant's sign. In this example it swaps rows
2 and 3, giving a test matrix with determinant $-1$.

## 4. Results

### 4.1. Effect of memory layout

The contiguous layout had the lower median in all **42 comparisons**
(two algorithms × seven dimensions × three runs). For Bareiss, the time
saved relative to Jg grew from 38.8–40.5% at dimension 2 to 63.3–65.5%
at dimension 8. For LU, the reduction stayed closer to half across the
tested range.

![CPU time for Bareiss and LU by layout, dimension and run](figures/small-dense.svg)

*Figure 1. At each dimension, the three points per layout represent runs
1–3 from left to right. Bars show ± one sample standard deviation.*

### 4.2. Bareiss versus LU

At dimension 8, LU had the lower median on both layouts in all three runs.
The difference was larger on Jg: Bareiss took **25.9–27.2% longer** than
LU, compared with **6.1–6.8% longer** on Bf. On Bf, the dispersion bars
overlapped in two runs, so the smaller difference warrants caution.

| 8×8, CPU time in ns per determinant | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|
| Bf · Bareiss | 228.9 ± 5.2 | 219.0 ± 9.2 | 209.0 ± 25.4 |
| Bf · LU | 215.6 ± 7.5 | 205.0 ± 8.8 | 195.6 ± 15.3 |
| Jg · Bareiss | 623.7 ± 33.3 | 625.0 ± 6.6 | 605.6 ± 68.8 |
| Jg · LU | 495.4 ± 7.7 | 491.3 ± 15.3 | 476.0 ± 48.7 |

![Bareiss median divided by LU median for each layout and run](figures/bareiss-lu.svg)

*Figure 2. Above 1, LU was faster. Below 1, Bareiss was faster.*

### 4.3. Measured growth

For each run, we estimated an effective exponent $p$ in $T(n)\propto n^p$
from the median times at dimensions 2 and 8. The ranges below span the
three runs.

| Algorithm | Expected exponent for large $n$ | Measured $p$, Bf | Measured $p$, Jg |
|---|---:|---:|---:|
| Bareiss | 3 | 1.25–1.30 | 1.64–1.67 |
| LU | 3 | 1.35–1.42 | 1.44–1.47 |

The measured exponents describe only this small range. Copying, pivot
selection and fixed costs contribute to every call, while the arithmetic
loops are still short. Larger matrices are needed to assess cubic scaling.

### 4.4. Recursive expansion versus Gaussian elimination, LU and Bareiss

**Even on an 8×8 matrix, recursive expansion took roughly 7,000 to 10,000
times as long as any of the three elimination methods.** Gaussian elimination
had the highest median among those three, yet switching from recursion to
Gauss reduced the time from 1.78 ms to 0.26 µs on Bf and from 5.02 ms to
0.56 µs on Jg.

| 8×8, CPU time per determinant | Bf | Jg |
|---|---:|---:|
| Recursive expansion | 1.783 ± 0.008 ms | 5.022 ± 0.129 ms |
| Gaussian elimination | 256.2 ± 9.9 ns | 557.8 ± 24.2 ns |
| LU decomposition | 239.5 ± 10.1 ns | 511.5 ± 18.0 ns |
| Bareiss elimination | 179.7 ± 21.8 ns | 505.4 ± 27.0 ns |

The gap grows rapidly because each recursive call expands every term down
to a 1×1 determinant. At 8×8 this produces $8! = 40{,}320$ base cases.
Gaussian elimination instead performs 28 row subtractions on one working
copy. Moving from 7×7 to 8×8 multiplied recursive runtime by 8.04 on Bf
and 7.98 on Jg, close to the eightfold increase predicted by factorial growth.

![Recursive timing ratios compared with n, and time divided by n! for Bf and Jg](results/01-dense-small/historical-analysis/figures/growth.svg)

*Figure 3. Left: the ratio $T(n)/T(n-1)$ approaches the factorial growth
prediction of $n$. Right: from dimension 5 through 8, $T(n)/n!$ stays
near 44 ns for Bf and 124 ns for Jg.*

## 5. Conclusions

For dense matrices of dimensions 2 through 8, contiguous storage reduced
median CPU time by **38.8–65.5% for Bareiss** and **49.2–58.9% for LU**
relative to independently allocated rows. Bf had the lower median in all
42 layout comparisons of Bareiss and LU on this machine.

At 8×8, algorithm choice had a much larger effect than storage layout.
In the four-algorithm run, even the slowest elimination method reduced
runtime by a factor of about **7,000 on Bf and 9,000 on Jg** relative to
recursive expansion.

At dimension 8, LU had the lower median on both layouts. Its advantage
over Bareiss was more pronounced on Jg. Across the tested dimensions,
both algorithms grew more slowly than the cubic model predicts. This
small range leaves their large-matrix scaling unresolved.

The timings include both matrix preparation and elimination. Measuring
elimination in place on a prepared working copy would show how much of
Bf's advantage persists after removing preparation from the timed interval.

[Datasets](appendix/datasets.md) · [Reproduction guide](appendix/reproduction.md)
· [Calculations](appendix/calculations.md)
