#include "io.hpp"
#include "validation.hpp"
#include <cstdlib>
#include <iostream>

int main(void) {
    auto input = io::read_input(std::cin);
    if (!input)
        return EXIT_FAILURE;

    bool failed = false;
    for (size_t i = 0; i < input->size(); ++i) {
        const auto &batch = (*input)[i];
        std::cout << "Batch " << i + 1 << " (n=" << batch.matrix_size
                  << ", count=" << batch.determinants.size() << ")\n";
        for (const auto &algorithm : validation::ALGORITHMS) {
            const auto result = validation::validate(batch, i + 1, algorithm, std::cerr);
            std::cout << "  " << algorithm.name << ": ";
            switch (result) {
            case validation::Result::Passed:
                std::cout << "passed (Bf and Jg)\n";
                break;
            case validation::Result::Failed:
                std::cout << "failed\n";
                failed = true;
                break;
            case validation::Result::Skipped:
                std::cout << "skipped (max n=" << algorithm.max_size << ")\n";
                break;
            default:
                std::cout << "Unreachable";
                std::exit(EXIT_FAILURE);
            }
        }
    }

    return failed ? EXIT_FAILURE : EXIT_SUCCESS;
}
