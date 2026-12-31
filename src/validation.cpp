#include "validation.hpp"
#include <cmath>
#include <limits>

namespace validation {

bool matches(double actual, double expected) noexcept {
    constexpr double absolute_tolerance = 1e-12;
    constexpr double relative_tolerance = 1e-9;
    return std::isfinite(actual) && std::isfinite(expected) &&
           std::abs(actual - expected) <=
               absolute_tolerance + (relative_tolerance * std::abs(expected));
}

Result validate(const io::MatrixBatch &batch, size_t batch_number,
                const Algorithm &algorithm, std::ostream &errors) {
    if (batch.matrix_size > algorithm.max_size)
        return Result::Skipped;

    Result result = Result::Passed;
    for (size_t i = 0; i < batch.determinants.size(); ++i) {
        const double expected = batch.determinants[i];
        auto check = [&](const char *representation, double actual) {
            if (matches(actual, expected))
                return;

            result = Result::Failed;
            auto precision = errors.precision(std::numeric_limits<double>::max_digits10);
            errors << "Batch " << batch_number << ", matrix " << i + 1
                   << " (" << io::family_name(batch.family) << ", n=" << batch.matrix_size << "), "
                   << algorithm.name << '/' << representation
                   << ": expected " << expected << ", got " << actual
                   << ", absolute error " << std::abs(actual - expected) << '\n';
            errors.precision(precision);
        };
        check("Bf", (batch.bfs[i].*algorithm.bf)());
        check("Jg", (batch.jgs[i].*algorithm.jg)());
    }
    return result;
}

}
