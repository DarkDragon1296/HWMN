#include "benchmarks.hpp"
#include "io.hpp"
#include <benchmark/benchmark.h>
#include <cstdlib>
#include <iostream>

int main(int argc, char **argv) {
    benchmark::Initialize(&argc, argv);
    if (benchmark::ReportUnrecognizedArguments(argc, argv)) {
        benchmark::Shutdown();
        return EXIT_FAILURE;
    }

    auto input = io::read_input(std::cin);
    if (!input) {
        benchmark::Shutdown();
        return EXIT_FAILURE;
    }

    const bool valid = benchmarks::register_batches(*input, std::cerr);
    const auto matched = benchmark::RunSpecifiedBenchmarks();
    benchmark::Shutdown();
    return valid && matched > 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
