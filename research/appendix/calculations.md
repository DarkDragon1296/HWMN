# Calculations used in the report

Let $T(n)$ be the median CPU time per determinant at dimension $n$.
Compare medians within a launch. Sections 4.1–4.3 use the three randomized
runs. Section 4.4 uses the [earlier four-algorithm run](../work/experiments/01-dense-small.md)
separately. At 8×8, dividing the recursive median by the Gaussian elimination
median in the same units gives 6,961× on Bf and 9,003× on Jg.

## Relative times

- The percentage of Jg time saved by using Bf is $100(1-T_{\mathrm{Bf}}/T_{\mathrm{Jg}})$.
  Reported ranges give the minimum and maximum across the indicated sizes
  and runs. The ± values in the timing table are within-run sample SDs.
- Figure 2 uses $T_{\mathrm{Bareiss}}/T_{\mathrm{LU}}$ within a layout.
  At 8 on Jg in run 1, $623.73/495.43=1.259$, so Bareiss took 25.9% longer.

## Effective growth exponent

For $T(n)=Cn^p$, dividing two timings cancels $C$. Taking logarithms gives

$$
p=\frac{\log(T(n_2)/T(n_1))}{\log(n_2/n_1)}.
$$

For the small dense experiment use $n_1=2$ and $n_2=8$. For example, LU
on Bf in run 1 gives approximately $\log(215.64/30.1)/\log(4)=1.42$.
The estimate uses the endpoints only. Its variation across launches is
separate from the variation between repetitions within each launch.

[Layout ratios](../results/01-5-confirmation/tables/pairs.csv) ·
[Algorithm ratios](../results/01-5-confirmation/tables/algorithms.csv) ·
[Timings](../results/01-5-confirmation/tables/timings.csv).
Filter to `dataset=dense_small` and `run` equal to `1`, `2` or `3`.
