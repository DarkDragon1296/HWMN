#pragma once

#include "io.hpp"
#include <ostream>

namespace validation {

struct Algorithm {
    const char *name;
    size_t max_size;
    double (mat::SqMatrixBf<double>::*bf)() const;
    double (mat::SqMatrixJg<double>::*jg)() const;
};

inline constexpr Algorithm ALGORITHMS[] = {
    {"Recursion", 8, &mat::SqMatrixBf<double>::det_recursion,
                     &mat::SqMatrixJg<double>::det_recursion},
    {"Bareiss", 256, &mat::SqMatrixBf<double>::det_bareiss,
                     &mat::SqMatrixJg<double>::det_bareiss},
    {"Gauss",  1024, &mat::SqMatrixBf<double>::det_gauss,
                     &mat::SqMatrixJg<double>::det_gauss},
    {"LU",     1024, &mat::SqMatrixBf<double>::det_lu,
                     &mat::SqMatrixJg<double>::det_lu},
};

enum class Result {
    Passed, 
    Failed, 
    Skipped 
};

bool matches(double actual, double expected) noexcept;

// A batch is eligible for paired timing only if both representations pass.
Result validate(const io::MatrixBatch &batch, size_t batch_number,
                const Algorithm &algorithm, std::ostream &errors);

}
