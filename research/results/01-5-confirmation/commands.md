# Step 1.5 · serial runs from repository root

## dense_small / 1

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/2/batch_1|Bareiss/Bf/dense/3/batch_2|Bareiss/Bf/dense/4/batch_3|Bareiss/Bf/dense/5/batch_4|Bareiss/Bf/dense/6/batch_5|Bareiss/Bf/dense/7/batch_6|Bareiss/Bf/dense/8/batch_7|Bareiss/Jg/dense/2/batch_1|Bareiss/Jg/dense/3/batch_2|Bareiss/Jg/dense/4/batch_3|Bareiss/Jg/dense/5/batch_4|Bareiss/Jg/dense/6/batch_5|Bareiss/Jg/dense/7/batch_6|Bareiss/Jg/dense/8/batch_7|LU/Bf/dense/2/batch_1|LU/Bf/dense/3/batch_2|LU/Bf/dense/4/batch_3|LU/Bf/dense/5/batch_4|LU/Bf/dense/6/batch_5|LU/Bf/dense/7/batch_6|LU/Bf/dense/8/batch_7|LU/Jg/dense/2/batch_1|LU/Jg/dense/3/batch_2|LU/Jg/dense/4/batch_3|LU/Jg/dense/5/batch_4|LU/Jg/dense/6/batch_5|LU/Jg/dense/7/batch_6|LU/Jg/dense/8/batch_7)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/dense_small/1/benchmark.json < research/datasets/historical/dense_small.txt
```

- Before: 2026-12-31T19:44:14+03:00 · load 0.35 · AC [1.0] · k10temp °C [63.5] · MHz [3690.9, 2300.0, 1487.5, 1400.0, 1455.5, 1464.6, 1542.4, 1619.3]
- After: 2026-12-31T19:49:14+03:00 · load 1.05 · AC [1.0] · k10temp °C [69.8] · MHz [1357.5, 1351.7, 1352.9, 1352.7, 1400.0, 3389.6, 1356.6, 2300.0]
- Exit 0, 299.2 s · [JSON](dense_small/1/benchmark.json) · [stdout](dense_small/1/stdout.log) · [stderr](dense_small/1/stderr.log)
- Passed: 28 cases × 15 samples.

## cache / 1

```bash
./build-release/matrices '--benchmark_filter=^(Gauss/Bf/no_swap/255/batch_7|Gauss/Bf/no_swap/256/batch_8|Gauss/Bf/no_swap/257/batch_9|Gauss/Bf/no_swap/63/batch_1|Gauss/Bf/no_swap/64/batch_2|Gauss/Bf/no_swap/65/batch_3|Gauss/Jg/no_swap/255/batch_7|Gauss/Jg/no_swap/256/batch_8|Gauss/Jg/no_swap/257/batch_9|Gauss/Jg/no_swap/63/batch_1|Gauss/Jg/no_swap/64/batch_2|Gauss/Jg/no_swap/65/batch_3|LU/Bf/no_swap/127/batch_4|LU/Bf/no_swap/128/batch_5|LU/Bf/no_swap/129/batch_6|LU/Bf/no_swap/511/batch_10|LU/Bf/no_swap/512/batch_11|LU/Bf/no_swap/513/batch_12|LU/Bf/no_swap/63/batch_1|LU/Bf/no_swap/64/batch_2|LU/Bf/no_swap/65/batch_3|LU/Jg/no_swap/127/batch_4|LU/Jg/no_swap/128/batch_5|LU/Jg/no_swap/129/batch_6|LU/Jg/no_swap/511/batch_10|LU/Jg/no_swap/512/batch_11|LU/Jg/no_swap/513/batch_12|LU/Jg/no_swap/63/batch_1|LU/Jg/no_swap/64/batch_2|LU/Jg/no_swap/65/batch_3)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/cache/1/benchmark.json < research/datasets/historical/cache.txt
```

- Before: 2026-12-31T19:49:14+03:00 · load 1.05 · AC [1.0] · k10temp °C [69.8] · MHz [1963.0, 1376.2, 1334.1, 1352.7, 1400.0, 3386.1, 1496.7, 1357.1]
- After: 2026-12-31T19:54:43+03:00 · load 1.13 · AC [1.0] · k10temp °C [71.2] · MHz [1487.2, 1400.0, 1487.0, 1400.0, 3709.6, 1400.0, 2300.0, 1400.0]
- Exit 0, 329.3 s · [JSON](cache/1/benchmark.json) · [stdout](cache/1/stdout.log) · [stderr](cache/1/stderr.log)
- Passed: 30 cases × 15 samples.

## pivoting / 1

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/256/batch_11|Bareiss/Bf/max_swap/256/batch_17|Bareiss/Bf/no_swap/256/batch_5|Bareiss/Jg/dense/256/batch_11|Bareiss/Jg/max_swap/256/batch_17|Bareiss/Jg/no_swap/256/batch_5)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/pivoting/1/benchmark.json < research/datasets/historical/pivoting.txt
```

- Before: 2026-12-31T19:54:43+03:00 · load 1.13 · AC [1.0] · k10temp °C [71.2] · MHz [1963.1, 1400.0, 1177.2, 1400.0, 2936.3, 1400.0, 1353.1, 1400.0]
- After: 2026-12-31T19:56:00+03:00 · load 1.15 · AC [1.0] · k10temp °C [70.8] · MHz [1417.4, 1400.0, 1400.0, 1400.0, 1401.0, 1400.0, 3533.4, 1400.0]
- Exit 0, 77.2 s · [JSON](pivoting/1/benchmark.json) · [stdout](pivoting/1/stdout.log) · [stderr](pivoting/1/stderr.log)
- Passed: 6 cases × 15 samples.

## dense_large / 1

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/64/batch_6|Bareiss/Jg/dense/64/batch_6|LU/Bf/dense/192/batch_9|LU/Bf/dense/256/batch_10|LU/Bf/dense/384/batch_11|LU/Jg/dense/192/batch_9|LU/Jg/dense/256/batch_10|LU/Jg/dense/384/batch_11)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/dense_large/1/benchmark.json < research/datasets/historical/dense_large.txt
```

- Before: 2026-12-31T19:56:00+03:00 · load 1.15 · AC [1.0] · k10temp °C [70.8] · MHz [1412.6, 1400.0, 1401.0, 1400.0, 1417.2, 1400.0, 3470.7, 1400.0]
- After: 2026-12-31T19:57:47+03:00 · load 1.11 · AC [1.0] · k10temp °C [70.2] · MHz [1396.0, 1400.0, 3468.7, 3405.8, 1336.7, 1400.0, 2300.0, 1400.0]
- Exit 0, 107.2 s · [JSON](dense_large/1/benchmark.json) · [stdout](dense_large/1/stdout.log) · [stderr](dense_large/1/stderr.log)
- Passed: 8 cases × 15 samples.

## structured / 1

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/sparse/128/batch_11|Bareiss/Bf/sparse/64/batch_10|Bareiss/Jg/sparse/128/batch_11|Bareiss/Jg/sparse/64/batch_10|LU/Bf/sparse/128/batch_11|LU/Bf/sparse/64/batch_10|LU/Jg/sparse/128/batch_11|LU/Jg/sparse/64/batch_10)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/structured/1/benchmark.json < research/datasets/historical/structured.txt
```

- Before: 2026-12-31T19:57:47+03:00 · load 1.11 · AC [1.0] · k10temp °C [70.2] · MHz [1329.8, 1400.0, 3394.1, 3405.8, 1392.6, 1400.0, 1368.5, 1400.0]
- After: 2026-12-31T19:59:37+03:00 · load 1.12 · AC [1.0] · k10temp °C [69.9] · MHz [1457.3, 1423.8, 1400.0, 3634.6, 1400.0, 1400.0, 2300.0, 1400.0]
- Exit 0, 109.6 s · [JSON](structured/1/benchmark.json) · [stdout](structured/1/stdout.log) · [stderr](structured/1/stderr.log)
- Passed: 8 cases × 15 samples.

## dense_small / 2

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/2/batch_1|Bareiss/Bf/dense/3/batch_2|Bareiss/Bf/dense/4/batch_3|Bareiss/Bf/dense/5/batch_4|Bareiss/Bf/dense/6/batch_5|Bareiss/Bf/dense/7/batch_6|Bareiss/Bf/dense/8/batch_7|Bareiss/Jg/dense/2/batch_1|Bareiss/Jg/dense/3/batch_2|Bareiss/Jg/dense/4/batch_3|Bareiss/Jg/dense/5/batch_4|Bareiss/Jg/dense/6/batch_5|Bareiss/Jg/dense/7/batch_6|Bareiss/Jg/dense/8/batch_7|LU/Bf/dense/2/batch_1|LU/Bf/dense/3/batch_2|LU/Bf/dense/4/batch_3|LU/Bf/dense/5/batch_4|LU/Bf/dense/6/batch_5|LU/Bf/dense/7/batch_6|LU/Bf/dense/8/batch_7|LU/Jg/dense/2/batch_1|LU/Jg/dense/3/batch_2|LU/Jg/dense/4/batch_3|LU/Jg/dense/5/batch_4|LU/Jg/dense/6/batch_5|LU/Jg/dense/7/batch_6|LU/Jg/dense/8/batch_7)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/dense_small/2/benchmark.json < research/datasets/historical/dense_small.txt
```

- Before: 2026-12-31T19:59:37+03:00 · load 1.12 · AC [1.0] · k10temp °C [69.9] · MHz [1237.7, 1423.8, 3566.3, 3091.9, 1400.0, 1400.0, 1435.5, 1400.0]
- After: 2026-12-31T20:26:15+03:00 · load 1.11 · AC [1.0] · k10temp °C [72.9] · MHz [1833.3, 1720.8, 1352.5, 1183.5, 1260.3, 1400.0, 3073.9, 3078.4]
- Exit 0, 304.6 s · [JSON](dense_small/2/benchmark.json) · [stdout](dense_small/2/stdout.log) · [stderr](dense_small/2/stderr.log)
- Passed: 28 cases × 15 samples.

## cache / 2

```bash
./build-release/matrices '--benchmark_filter=^(Gauss/Bf/no_swap/255/batch_7|Gauss/Bf/no_swap/256/batch_8|Gauss/Bf/no_swap/257/batch_9|Gauss/Bf/no_swap/63/batch_1|Gauss/Bf/no_swap/64/batch_2|Gauss/Bf/no_swap/65/batch_3|Gauss/Jg/no_swap/255/batch_7|Gauss/Jg/no_swap/256/batch_8|Gauss/Jg/no_swap/257/batch_9|Gauss/Jg/no_swap/63/batch_1|Gauss/Jg/no_swap/64/batch_2|Gauss/Jg/no_swap/65/batch_3|LU/Bf/no_swap/127/batch_4|LU/Bf/no_swap/128/batch_5|LU/Bf/no_swap/129/batch_6|LU/Bf/no_swap/511/batch_10|LU/Bf/no_swap/512/batch_11|LU/Bf/no_swap/513/batch_12|LU/Bf/no_swap/63/batch_1|LU/Bf/no_swap/64/batch_2|LU/Bf/no_swap/65/batch_3|LU/Jg/no_swap/127/batch_4|LU/Jg/no_swap/128/batch_5|LU/Jg/no_swap/129/batch_6|LU/Jg/no_swap/511/batch_10|LU/Jg/no_swap/512/batch_11|LU/Jg/no_swap/513/batch_12|LU/Jg/no_swap/63/batch_1|LU/Jg/no_swap/64/batch_2|LU/Jg/no_swap/65/batch_3)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/cache/2/benchmark.json < research/datasets/historical/cache.txt
```

- Before: 2026-12-31T20:26:15+03:00 · load 1.11 · AC [1.0] · k10temp °C [72.9] · MHz [3168.0, 1905.9, 1268.6, 1371.8, 1341.0, 1400.0, 3003.3, 3149.9]
- After: 2026-12-31T20:31:58+03:00 · load 1.35 · AC [1.0] · k10temp °C [67.4] · MHz [1882.0, 1400.0, 1267.7, 1266.1, 3169.3, 3168.1, 1435.9, 2081.5]
- Exit 0, 342.8 s · [JSON](cache/2/benchmark.json) · [stdout](cache/2/stdout.log) · [stderr](cache/2/stderr.log)
- Passed: 30 cases × 15 samples.

## pivoting / 2

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/256/batch_11|Bareiss/Bf/max_swap/256/batch_17|Bareiss/Bf/no_swap/256/batch_5|Bareiss/Jg/dense/256/batch_11|Bareiss/Jg/max_swap/256/batch_17|Bareiss/Jg/no_swap/256/batch_5)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/pivoting/2/benchmark.json < research/datasets/historical/pivoting.txt
```

- Before: 2026-12-31T20:31:58+03:00 · load 1.35 · AC [1.0] · k10temp °C [67.4] · MHz [2703.8, 1453.0, 3333.1, 3009.4, 2429.2, 2429.9, 1435.9, 2081.5]
- After: 2026-12-31T20:33:12+03:00 · load 1.24 · AC [1.0] · k10temp °C [74.8] · MHz [3894.3, 1400.0, 1557.1, 1400.0, 1400.0, 1400.0, 1523.5, 1400.0]
- Exit 0, 74.0 s · [JSON](pivoting/2/benchmark.json) · [stdout](pivoting/2/stdout.log) · [stderr](pivoting/2/stderr.log)
- Passed: 6 cases × 15 samples.

## dense_large / 2

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/64/batch_6|Bareiss/Jg/dense/64/batch_6|LU/Bf/dense/192/batch_9|LU/Bf/dense/256/batch_10|LU/Bf/dense/384/batch_11|LU/Jg/dense/192/batch_9|LU/Jg/dense/256/batch_10|LU/Jg/dense/384/batch_11)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/dense_large/2/benchmark.json < research/datasets/historical/dense_large.txt
```

- Before: 2026-12-31T20:33:12+03:00 · load 1.24 · AC [1.0] · k10temp °C [74.8] · MHz [3569.2, 1400.0, 2920.4, 1400.0, 1456.8, 1400.0, 1536.8, 1400.0]
- After: 2026-12-31T20:34:58+03:00 · load 1.04 · AC [1.0] · k10temp °C [73.8] · MHz [1400.0, 3885.2, 1557.1, 1400.0, 1400.0, 1400.0, 1400.0, 1504.1]
- Exit 0, 106.2 s · [JSON](dense_large/2/benchmark.json) · [stdout](dense_large/2/stdout.log) · [stderr](dense_large/2/stderr.log)
- Passed: 8 cases × 15 samples.

## structured / 2

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/sparse/128/batch_11|Bareiss/Bf/sparse/64/batch_10|Bareiss/Jg/sparse/128/batch_11|Bareiss/Jg/sparse/64/batch_10|LU/Bf/sparse/128/batch_11|LU/Bf/sparse/64/batch_10|LU/Jg/sparse/128/batch_11|LU/Jg/sparse/64/batch_10)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/structured/2/benchmark.json < research/datasets/historical/structured.txt
```

- Before: 2026-12-31T20:34:58+03:00 · load 1.04 · AC [1.0] · k10temp °C [73.8] · MHz [1400.0, 3476.8, 1469.6, 1518.6, 1400.0, 1400.0, 1447.3, 1504.1]
- After: 2026-12-31T20:36:44+03:00 · load 1.00 · AC [1.0] · k10temp °C [72.8] · MHz [1479.2, 1400.0, 1544.5, 1400.0, 1400.0, 3853.3, 1497.1, 1400.0]
- Exit 0, 106.3 s · [JSON](structured/2/benchmark.json) · [stdout](structured/2/stdout.log) · [stderr](structured/2/stderr.log)
- Passed: 8 cases × 15 samples.

## dense_small / 3

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/2/batch_1|Bareiss/Bf/dense/3/batch_2|Bareiss/Bf/dense/4/batch_3|Bareiss/Bf/dense/5/batch_4|Bareiss/Bf/dense/6/batch_5|Bareiss/Bf/dense/7/batch_6|Bareiss/Bf/dense/8/batch_7|Bareiss/Jg/dense/2/batch_1|Bareiss/Jg/dense/3/batch_2|Bareiss/Jg/dense/4/batch_3|Bareiss/Jg/dense/5/batch_4|Bareiss/Jg/dense/6/batch_5|Bareiss/Jg/dense/7/batch_6|Bareiss/Jg/dense/8/batch_7|LU/Bf/dense/2/batch_1|LU/Bf/dense/3/batch_2|LU/Bf/dense/4/batch_3|LU/Bf/dense/5/batch_4|LU/Bf/dense/6/batch_5|LU/Bf/dense/7/batch_6|LU/Bf/dense/8/batch_7|LU/Jg/dense/2/batch_1|LU/Jg/dense/3/batch_2|LU/Jg/dense/4/batch_3|LU/Jg/dense/5/batch_4|LU/Jg/dense/6/batch_5|LU/Jg/dense/7/batch_6|LU/Jg/dense/8/batch_7)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/dense_small/3/benchmark.json < research/datasets/historical/dense_small.txt
```

- Before: 2026-12-31T20:36:44+03:00 · load 1.00 · AC [1.0] · k10temp °C [72.8] · MHz [1528.7, 1406.2, 1474.5, 1467.1, 3511.0, 3549.9, 1538.1, 1481.2]
- After: 2026-12-31T20:41:58+03:00 · load 1.08 · AC [1.0] · k10temp °C [69.9] · MHz [1496.6, 1400.0, 1501.0, 1400.0, 3768.4, 3708.8, 1400.0, 1400.0]
- Exit 0, 314.1 s · [JSON](dense_small/3/benchmark.json) · [stdout](dense_small/3/stdout.log) · [stderr](dense_small/3/stderr.log)
- Passed: 28 cases × 15 samples.

## cache / 3

```bash
./build-release/matrices '--benchmark_filter=^(Gauss/Bf/no_swap/255/batch_7|Gauss/Bf/no_swap/256/batch_8|Gauss/Bf/no_swap/257/batch_9|Gauss/Bf/no_swap/63/batch_1|Gauss/Bf/no_swap/64/batch_2|Gauss/Bf/no_swap/65/batch_3|Gauss/Jg/no_swap/255/batch_7|Gauss/Jg/no_swap/256/batch_8|Gauss/Jg/no_swap/257/batch_9|Gauss/Jg/no_swap/63/batch_1|Gauss/Jg/no_swap/64/batch_2|Gauss/Jg/no_swap/65/batch_3|LU/Bf/no_swap/127/batch_4|LU/Bf/no_swap/128/batch_5|LU/Bf/no_swap/129/batch_6|LU/Bf/no_swap/511/batch_10|LU/Bf/no_swap/512/batch_11|LU/Bf/no_swap/513/batch_12|LU/Bf/no_swap/63/batch_1|LU/Bf/no_swap/64/batch_2|LU/Bf/no_swap/65/batch_3|LU/Jg/no_swap/127/batch_4|LU/Jg/no_swap/128/batch_5|LU/Jg/no_swap/129/batch_6|LU/Jg/no_swap/511/batch_10|LU/Jg/no_swap/512/batch_11|LU/Jg/no_swap/513/batch_12|LU/Jg/no_swap/63/batch_1|LU/Jg/no_swap/64/batch_2|LU/Jg/no_swap/65/batch_3)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/cache/3/benchmark.json < research/datasets/historical/cache.txt
```

- Before: 2026-12-31T20:41:58+03:00 · load 1.08 · AC [1.0] · k10temp °C [69.9] · MHz [1675.6, 1400.0, 1111.2, 1473.0, 1141.4, 3708.8, 1400.0, 1400.0]
- After: 2026-12-31T20:47:34+03:00 · load 1.01 · AC [1.0] · k10temp °C [74.8] · MHz [1400.0, 1400.0, 1218.2, 1400.0, 1400.0, 1400.0, 3439.3, 1400.0]
- Exit 0, 335.8 s · [JSON](cache/3/benchmark.json) · [stdout](cache/3/stdout.log) · [stderr](cache/3/stderr.log)
- Passed: 30 cases × 15 samples.

## pivoting / 3

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/256/batch_11|Bareiss/Bf/max_swap/256/batch_17|Bareiss/Bf/no_swap/256/batch_5|Bareiss/Jg/dense/256/batch_11|Bareiss/Jg/max_swap/256/batch_17|Bareiss/Jg/no_swap/256/batch_5)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/pivoting/3/benchmark.json < research/datasets/historical/pivoting.txt
```

- Before: 2026-12-31T20:47:34+03:00 · load 1.01 · AC [1.0] · k10temp °C [74.8] · MHz [2634.0, 1400.0, 1177.8, 1400.0, 1400.0, 1400.0, 2943.8, 1400.0]
- After: 2026-12-31T20:48:51+03:00 · load 1.00 · AC [1.0] · k10temp °C [71.1] · MHz [1400.0, 1400.0, 1537.2, 1400.0, 1400.0, 3839.9, 1493.8, 1400.0]
- Exit 0, 76.8 s · [JSON](pivoting/3/benchmark.json) · [stdout](pivoting/3/stdout.log) · [stderr](pivoting/3/stderr.log)
- Passed: 6 cases × 15 samples.

## dense_large / 3

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/dense/64/batch_6|Bareiss/Jg/dense/64/batch_6|LU/Bf/dense/192/batch_9|LU/Bf/dense/256/batch_10|LU/Bf/dense/384/batch_11|LU/Jg/dense/192/batch_9|LU/Jg/dense/256/batch_10|LU/Jg/dense/384/batch_11)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/dense_large/3/benchmark.json < research/datasets/historical/dense_large.txt
```

- Before: 2026-12-31T20:48:51+03:00 · load 1.00 · AC [1.0] · k10temp °C [71.1] · MHz [1511.9, 1400.0, 1247.7, 1400.0, 1400.0, 3115.5, 1508.7, 1400.0]
- After: 2026-12-31T20:50:39+03:00 · load 1.07 · AC [1.0] · k10temp °C [70.9] · MHz [1400.0, 1400.0, 1517.2, 1400.0, 3792.3, 1400.0, 1400.0, 1400.0]
- Exit 0, 108.2 s · [JSON](dense_large/3/benchmark.json) · [stdout](dense_large/3/stdout.log) · [stderr](dense_large/3/stderr.log)
- Passed: 8 cases × 15 samples.

## structured / 3

```bash
./build-release/matrices '--benchmark_filter=^(Bareiss/Bf/sparse/128/batch_11|Bareiss/Bf/sparse/64/batch_10|Bareiss/Jg/sparse/128/batch_11|Bareiss/Jg/sparse/64/batch_10|LU/Bf/sparse/128/batch_11|LU/Bf/sparse/64/batch_10|LU/Jg/sparse/128/batch_11|LU/Jg/sparse/64/batch_10)$' --benchmark_repetitions=15 --benchmark_min_time=0.5s --benchmark_enable_random_interleaving=true --benchmark_out_format=json --benchmark_out=research/results/01-5-confirmation/structured/3/benchmark.json < research/datasets/historical/structured.txt
```

- Before: 2026-12-31T20:50:39+03:00 · load 1.07 · AC [1.0] · k10temp °C [70.9] · MHz [2300.0, 1449.2, 1357.5, 1400.0, 3386.2, 1400.0, 1435.1, 1400.0]
- After: 2026-12-31T20:52:25+03:00 · load 1.01 · AC [1.0] · k10temp °C [72.2] · MHz [3891.3, 1400.0, 1557.2, 1400.0, 1524.3, 1400.0, 1400.0, 1400.0]
- Exit 0, 105.4 s · [JSON](structured/3/benchmark.json) · [stdout](structured/3/stdout.log) · [stderr](structured/3/stderr.log)
- Passed: 8 cases × 15 samples.

