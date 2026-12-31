#pragma once

#include "SqMatrixBf.hpp"
#include "SqMatrixJg.hpp"
#include <istream>
#include <optional>

namespace io {

using Bfs = buffers::VLA<mat::SqMatrixBf<double>>;
using Jgs = buffers::VLA<mat::SqMatrixJg<double>>;

enum class MatrixFamily { 
    Dense, 
    NoSwap, 
    MaxSwap, 
    Triangular, 
    Singular, 
    Sparse 
};

const char *family_name(MatrixFamily family);

struct MatrixBatch {
    size_t matrix_size = 0;
    MatrixFamily family = MatrixFamily::Dense;
    Bfs bfs = {};
    Jgs jgs = {};
    buffers::VLA<double> determinants = {};
};

using Input = buffers::VLA<MatrixBatch>;

// Batch count, then "dimension count family" and count pairs of
// expected determinant and row-major matrix data for each batch.
std::optional<Input> read_input(std::istream &source);
std::istream &operator>>(std::istream &source, buffers::VLA<double> &vla);
bool read_vla(std::istream &source, buffers::VLA<double> &vla);

template <typename T>
std::ostream &operator<<(std::ostream &sink, mat::SqMatrixBf<T> &mat);

template <typename T>
std::ostream &operator<<(std::ostream &sink, mat::SqMatrixJg<T> &mat);

}

#include "detail/io.tpp"
