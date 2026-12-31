#include "io.hpp"
#include <charconv>
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>

using namespace mat;
using namespace buffers;

namespace io {

namespace {

constexpr struct {
    MatrixFamily family;
    const char *name;
} FAMILIES[] = {
    {MatrixFamily::Dense, "dense"},
    {MatrixFamily::NoSwap, "no_swap"},
    {MatrixFamily::MaxSwap, "max_swap"},
    {MatrixFamily::Triangular, "triangular"},
    {MatrixFamily::Singular, "singular"},
    {MatrixFamily::Sparse, "sparse"},
};

std::optional<MatrixFamily> parse_family(const std::string &name) {
    for (const auto &entry : FAMILIES)
        if (name == entry.name)
            return entry.family;
    return std::nullopt;
}

bool read_size(std::istream &source, size_t &value) {
    std::string token;
    if (!(source >> token))
        return false;

    const char *end = token.data() + token.size();
    auto [ptr, error] = std::from_chars(token.data(), end, value);
    return error == std::errc{} && ptr == end && value > 0;
}

} // namespace

const char *family_name(MatrixFamily family) {
    for (const auto &entry : FAMILIES)
        if (family == entry.family)
            return entry.name;
    throw std::invalid_argument("Unknown matrix family");
}

std::optional<Input> read_input(std::istream &source) {
    constexpr size_t max_size = std::numeric_limits<size_t>::max();
    size_t batch_count = 0;
    if (!read_size(source, batch_count) || batch_count > max_size / sizeof(MatrixBatch)) {
        std::cerr << "Invalid batch count\n";
        return std::nullopt;
    }

    Input input = Input::create(batch_count);
    for (size_t b = 0; b < batch_count; ++b) {
        size_t n = 0;
        size_t count = 0;
        std::string name;
        if (!read_size(source, n) || !read_size(source, count) || !(source >> name)) {
            std::cerr << "Invalid header for batch " << b + 1
                      << " (expected: dimension count family)\n";
            return std::nullopt;
        }
        const auto family = parse_family(name);
        if (!family) {
            std::cerr << "Unknown family '" << name << "' in batch " << b + 1 << '\n';
            return std::nullopt;
        }
        // Check the space for both copies before forming n * n.
        constexpr size_t max_elements = max_size / (2 * sizeof(double));
        if (n > max_elements / n / count ||
            count > max_size / sizeof(SqMatrixBf<double>) ||
            count > max_size / sizeof(SqMatrixJg<double>)) {
            std::cerr << "Batch " << b + 1 << " is too large\n";
            return std::nullopt;
        }

        MatrixBatch &batch = input[b];
        batch = MatrixBatch{
            .matrix_size = n,
            .family = *family,
            .bfs = Bfs::create(count),
            .jgs = Jgs::create(count),
            .determinants = VLA<double>::create(count),
        };

        auto values = VLA<double>::create(n * n);
        for (size_t i = 0; i < count; ++i) {
            double &expected = batch.determinants[i];
            if (!(source >> expected) || !std::isfinite(expected) || !(source >> values)) {
                std::cerr << "Invalid data in batch " << b + 1
                          << ", matrix " << i + 1 << '\n';
                return std::nullopt;
            }
            batch.bfs[i] = SqMatrixBf<double>(n, values.cbegin(), values.cend());
            batch.jgs[i] = SqMatrixJg<double>(n, values.cbegin(), values.cend());
        }
    }

    if (!source.eof())
        source >> std::ws;
    if (!source.eof() || source.bad()) {
        std::cerr << "Unexpected data after final batch\n";
        return std::nullopt;
    }
    return input;
}

std::istream &operator>>(std::istream &source, VLA<double> &vla) {
    if (!read_vla(source, vla))
        source.setstate(std::ios::failbit);
    return source;
}

bool read_vla(std::istream &source, VLA<double> &vla) {
    for (double &it : vla) {
        double dbl = 0.0f;
        if (!(source >> dbl) || 
            !std::isfinite(dbl)) {
            return false;
        }
        it = dbl;
    }
    return true;
}

}
