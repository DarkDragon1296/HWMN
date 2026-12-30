#pragma once

#include "io.hpp"

namespace benchmarks {

// Registered callbacks borrow input until Google Benchmark shuts down.
// Returns false if any eligible algorithm failed validation.
bool register_batches(const io::Input &input, std::ostream &errors);

}
