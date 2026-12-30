#include <chrono>
#include "io.hpp"

using namespace mat;
using namespace buffers;
using namespace io;

int main(void) {
    std::optional<Input> opt_input = read_input(std::cin);
    if (!opt_input.has_value())
        return EXIT_FAILURE;

    Input &input = opt_input.value();

    for (const auto &batch : input) {
        for (const auto &matrix : batch.jgs) {
            auto start = std::chrono::steady_clock::now();
            matrix.det_lu();
            auto end = std::chrono::steady_clock::now();
            std::chrono::duration<double, std::milli> duration = end - start;

            std::cout << "( [" << matrix.size() << "] time = "
                      << duration.count() << " ms )" << std::endl;
        }
    }


    return EXIT_SUCCESS;
}
