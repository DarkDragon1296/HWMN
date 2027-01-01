# Step 0 execution record

Commands run from the repository root. The historical entries below preserve
the original paths; replace `research/audit/` with `research/work/audit/`
when replaying them. Logs combine stdout and stderr.
`python3 research/work/audit/run.py LABEL COMMAND ...` records a command; pass
`'<' INPUT` as the last two arguments to redirect stdin inside the recorder.
Use fresh labels for repeats. Times include process startup.

- 2026-12-31T18:31:29+03:00 · `cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=ON -DENABLE_PYTHON_TESTS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` · exit 0 · 2.06 s · [output](logs/configure.log)
- 2026-12-31T18:31:38+03:00 · `cmake --build build-release --config Release -j 3` · exit 0 · 12.16 s · [output](logs/build.log)
- 2026-12-31T18:32:00+03:00 · `ctest --test-dir build-release -C Release -V` · exit 0 · 0.44 s · [output](logs/tests.log)
- 2026-12-31T18:32:00+03:00 · `env OPENBLAS_NUM_THREADS=1 python3 research/audit/inputs.py` · exit 0 · 24.02 s · [output](logs/inputs.log)
- 2026-12-31T18:32:31+03:00 · `./build-release/matrices --benchmark_list_tests=true < research/datasets/historical/cache.txt` · exit 0 · 10.33 s · [output](logs/validate-cache.log)
- 2026-12-31T18:32:41+03:00 · `./build-release/matrices --benchmark_list_tests=true < research/datasets/historical/dense_large.txt` · exit 0 · 22.39 s · [output](logs/validate-dense_large.log)
- 2026-12-31T18:33:04+03:00 · `./build-release/matrices --benchmark_list_tests=true < research/datasets/historical/dense_small.txt` · exit 0 · 0.09 s · [output](logs/validate-dense_small.log)
- 2026-12-31T18:33:04+03:00 · `./build-release/matrices --benchmark_list_tests=true < research/datasets/historical/pivoting.txt` · exit 0 · 9.47 s · [output](logs/validate-pivoting.log)
- 2026-12-31T18:33:30+03:00 · `python3 -B research/audit/test_analyze.py` · exit 0 · 0.15 s · [output](logs/fixtures.log)
- 2026-12-31T18:33:13+03:00 · `./build-release/matrices --benchmark_list_tests=true < research/datasets/historical/structured.txt` · exit 0 · 21.58 s · [output](logs/validate-structured.log)
- 2026-12-31T18:35:22+03:00 · `python3 research/audit/analyze.py` · exit 0 · 1.72 s · [output](logs/analysis.log)
- 2026-12-31T18:35:56+03:00 · `python3 research/audit/repetitions.py` · exit 0 · 0.93 s · [output](logs/repetitions.log)
