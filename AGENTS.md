# Agent guidance

## Project overview

- This is a C++20 project built with CMake.
- The application target is `matrices`; its entry point is `src/main.cpp`.
- `include/` contains the matrix and buffer APIs. Template declarations are
  generally in `.hpp` files, with definitions in `include/detail/*.tpp`
  included by their corresponding headers.
- `SqMatrixBf<T>` and `SqMatrixJg<T>` are two square-matrix
  representations. Shared matrix algorithms are in
  `include/detail/SqMatrixOp.tpp`.
- `buffers::VLA<T>` is the project’s custom dynamically allocated,
  fixed-size storage type. The project avoids standard containers; do not
  replace it with `std::vector` or another standard container.
- `tests/` contains GoogleTest coverage for VLA and matrix behavior.
- `docs/` contains architecture documentation and should be synced with
the current state of the project upon request.

## Working conventions

- Follow the existing namespaces, naming,
  formatting, and header/`.tpp` organization.
- Keep template definitions visible to users by including their `.tpp` from
  the declaring header.
- Preserve C++20 constraints and keep type requirements local to the
  operations that need them.
- Preserve established documented exception guarantees.
- Use `EXPECT_EQ`-like macros in tests for custom class comparisons so failures
  retain call-site file and line information. Keep independent test scenarios
  isolated in separate tests or scopes.
- Prefer focused changes and add or update tests when behavior changes.
  Avoid unrelated refactors.

## Build and tests

From the repository root:

```sh
cmake -B build
cmake --build build
```

The root CMake configuration enables tests by default when no build type is
set. To configure explicitly with tests enabled:

```sh
cmake -B build -DBUILD_TESTS=ON
cmake --build build
```

The test executable is named `test`. GoogleTest must be available to CMake as
the `gtest` and `gtest_main` targets.

Follow the active `opencode.json` permissions before reading or changing files
or running commands.
