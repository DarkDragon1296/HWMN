#include "benchmarks.hpp"
#include "validation.hpp"
#include <benchmark/benchmark.h>
#include <string>

namespace benchmarks {
namespace {

template <typename Matrices, typename Method>
void register_batch(const std::string &name, const Matrices &matrices,
                    Method determinant, validation::Result result) {
    benchmark::RegisterBenchmark(name.c_str(),
        [&matrices, determinant, result](benchmark::State &state) {
            if (result == validation::Result::Failed) {
                state.SkipWithError("Batch failed paired determinant validation");
                return;
            }

            for (auto _ : state) {
                for (const auto &matrix : matrices) {
                    double value = (matrix.*determinant)();
                    benchmark::DoNotOptimize(value);
                }
            }

            // Google Benchmark reports time per iteration (one whole batch).
            // Invert the determinant rate to also report seconds per matrix.
            const double count = static_cast<double>(matrices.size());
            state.counters["batch_size"] = count;
            state.counters["seconds_per_det"] = benchmark::Counter(
                count, benchmark::Counter::kIsIterationInvariantRate |
                       benchmark::Counter::kInvert);
        });
}

} // namespace

bool register_batches(const io::Input &input, std::ostream &errors) {
    bool valid = true;
    for (size_t i = 0; i < input.size(); ++i) {
        const auto &batch = input[i];
        const auto suffix = std::string("/") + io::family_name(batch.family)
                          + "/" + std::to_string(batch.matrix_size)
                          + "/batch_" + std::to_string(i + 1);
        for (const auto &algorithm : validation::ALGORITHMS) {
            const auto result = validation::validate(batch, i + 1, algorithm, errors);
            if (result == validation::Result::Skipped)
                continue;
            if (result == validation::Result::Failed)
                valid = false;

            const std::string name = algorithm.name;
            register_batch(name + "/Bf" + suffix, batch.bfs, algorithm.bf, result);
            register_batch(name + "/Jg" + suffix, batch.jgs, algorithm.jg, result);
        }
    }
    return valid;
}

}
