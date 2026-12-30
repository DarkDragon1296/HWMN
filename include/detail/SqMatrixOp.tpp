#pragma once

#include <iostream>
#include <cmath>
#include <ostream>
#include <type_traits>
#include <optional>
#include <stdexcept>

namespace mat::operations {

static const double FLOAT_CMP_PRECISION = 1e-6;

inline void require_valid_index(size_t index, size_t n) {
    if (index >= n)
        throw std::out_of_range("matrix index out of range");
}

inline void require_valid_indices(size_t first, size_t second, size_t n) {
    require_valid_index(first, n);
    require_valid_index(second, n);
}

template <typename U, typename V>
void require_same_size(const U &lhs, const V &rhs) {
    if (lhs.size() != rhs.size())
        throw std::invalid_argument("matrix dimensions must match");
}

template <typename T>
void require_nonzero_divisor(const T &value) {
    if constexpr (std::is_integral_v<T>) {
        if (value == T{})
            throw std::domain_error("matrix division by zero");
    }
}

template <typename U>
decltype(auto) at(U &mat, size_t row, size_t col) {
    require_valid_indices(row, col, mat.size());
    return mat[row][col];
}

template <typename T>
void dump(const T &mat, std::ostream &sink) {
    size_t n = mat.size();
    for (size_t i = 0; i < n; i++) { 
        for (size_t j = 0; j < n; j++) {
            sink << mat[i][j] << " ";
        }
        sink << std::endl;
    }
}

template <typename T>
bool is_zero(T value) {
    return std::is_floating_point_v<T> 
           ? std::abs(value) <= FLOAT_CMP_PRECISION
           : value == T{};
}

template <typename U>
void add_assign(U &lhs, const U &rhs) {
    require_same_size(lhs, rhs);
    for (size_t i = 0, n = lhs.size(); i < n; i++)
        for (size_t j = 0; j < n; j++)
            lhs[i][j] += rhs[i][j];
}

template <typename U>
void sub_assign(U &lhs, const U &rhs) {
    require_same_size(lhs, rhs);
    for (size_t i = 0, n = lhs.size(); i < n; i++)
        for (size_t j = 0; j < n; j++)
            lhs[i][j] -= rhs[i][j];
}

template <typename U, typename T>
U create_eye(size_t n, T identity_value) {
    U mat(n);
    for (size_t i = 0; i < n; i++)
        mat[i][i] = identity_value;
    return mat;
}

template <typename U, typename T>
void scale_assign(U &mat, const T &value) {
    for (size_t i = 0, n = mat.size(); i < n; i++)
        for (size_t j = 0; j < n; j++)
            mat[i][j] *= value;
}

template <typename U, typename T>
void divide_assign(U &mat, const T &value) {
    require_nonzero_divisor(value);
    for (size_t i = 0, n = mat.size(); i < n; i++)
        for (size_t j = 0; j < n; j++)
            mat[i][j] /= value;
}

template <typename U, typename T>
void swap_cols(U &mat, size_t i, size_t j) {
    require_valid_indices(i, j, mat.size());
    T tmp;
    for (size_t l = 0, n = mat.size(); l < n; l++) {
        tmp = mat[l][i];
        mat[l][i] = mat[l][j];
        mat[l][j] = tmp;
    }
}

template <typename U, typename T>
void add_row(U &mat, size_t i, size_t j, T coeff) {
    require_valid_indices(i, j, mat.size());
    for (size_t col = 0, n = mat.size(); col < n; col++)
        mat[i][col] += coeff * mat[j][col];
}

template <typename U, typename T>
void add_col(U &mat, size_t i, size_t j, T coeff) {
    require_valid_indices(i, j, mat.size());
    for (size_t row = 0, n = mat.size(); row < n; row++)
        mat[row][i] += coeff * mat[row][j];
}

template <typename U, typename T>
void sub_row(U &mat, size_t i, size_t j, T coeff) {
    require_valid_indices(i, j, mat.size());
    for (size_t col = 0, n = mat.size(); col < n; col++)
        mat[i][col] -= coeff * mat[j][col];
}

template <typename U, typename T>
void sub_col(U &mat, size_t i, size_t j, T coeff) {
    require_valid_indices(i, j, mat.size());
    for (size_t row = 0, n = mat.size(); row < n; row++)
        mat[row][i] -= coeff * mat[row][j];
}

template <typename U, typename T>
void mul_row(U &mat, size_t row, T value) {
    require_valid_index(row, mat.size());
    for (size_t col = 0, n = mat.size(); col < n; col++)
        mat[row][col] *= value;
}

template <typename U, typename T>
void mul_col(U &mat, size_t col, T value) {
    require_valid_index(col, mat.size());
    for (size_t row = 0, n = mat.size(); row < n; row++)
        mat[row][col] *= value;
}

template <typename U, typename T>
void div_row(U &mat, size_t row, T value) {
    require_valid_index(row, mat.size());
    require_nonzero_divisor(value);
    for (size_t col = 0, n = mat.size(); col < n; col++)
        mat[row][col] /= value;
}

template <typename U, typename T>
void div_col(U &mat, size_t col, T value) {
    require_valid_index(col, mat.size());
    require_nonzero_divisor(value);
    for (size_t row = 0, n = mat.size(); row < n; row++)
        mat[row][col] /= value;
}

template <typename U, typename T>
size_t max_row_elem_index(const U &mat, size_t row, size_t start) {
    require_valid_indices(row, start, mat.size());
    size_t index = start;
    for (size_t col = start + 1, n = mat.size(); col < n; col++) {
        if (std::abs(mat[row][col]) > std::abs(mat[row][index]))
            index = col;
    }
    return index;
}

template <typename U, typename T>
size_t max_col_elem_index(const U &mat, size_t col, size_t start) {
    require_valid_indices(col, start, mat.size());
    size_t index = start;
    for (size_t row = start + 1, n = mat.size(); row < n; row++) {
        if (std::abs(mat[row][col]) > std::abs(mat[index][col]))
            index = row;
    }
    return index;
}

template <typename U, typename T>
std::optional<U> submatrix(const U &mat, size_t sub_n, size_t row, size_t col) {
    size_t n = mat.size();
    if (sub_n + std::max(row, col) > n)
        return std::nullopt; // impossible to construct such submatrix
    if (sub_n == n)
        return mat;

    U sub(sub_n);
    if (sub_n == 0)
        return sub;

    for (size_t i_dst = 0, i_src = row; i_dst < sub_n; i_dst++, i_src++)
        for (size_t j_dst = 0, j_src = col; j_dst < sub_n; j_dst++, j_src++)
            sub[i_dst][j_dst] = mat[i_src][j_src];

    return sub;
}

template <typename U>
std::optional<U> minor(const U &mat, size_t row, size_t col) {
    if (row >= mat.size() ||
        col >= mat.size())
        return std::nullopt; // impossible to construct such minor

    size_t n = mat.size() - 1; // minor's size is 1 less
    U res_mat(n);

    for (size_t i = 0; i < n; i++) {
        for (size_t j = 0; j < n; j++) {
            size_t is_col_skip = j >= col;
            size_t is_row_skip = i >= row;
            res_mat[i][j] = mat[i + is_row_skip][j + is_col_skip];
        }
    }

    return res_mat;
}

template <typename U>
U mul(const U &mat1, const U &mat2) {
    require_same_size(mat1, mat2);
    size_t n = mat1.size();
    U res_mat(n);

    for (size_t i = 0; i < n; i++) { 
        for (size_t j = 0; j < n; j++) {
            for (size_t l = 0; l < n; l++) {
                res_mat[i][j] += mat1[i][l] * mat2[l][j];
            }
        }
    }
    return res_mat;
}

template <typename U>
U transpose(const U &mat) {
    size_t n = mat.size();
    U res_mat(n);
    for (size_t i = 0; i < n; i++) { 
        for (size_t j = 0; j < n; j++) {
            res_mat[i][j] = mat[j][i];
        }
    }
    return res_mat;
}

template <typename U>
U neg(const U &mat) {
    size_t n = mat.size();
    U res_mat(n);
    res_mat = mat * (-1);
    return res_mat;
}

template <typename U, typename T>
T tr(const U &mat) {
    size_t n = mat.size();
    T tr{};
    for (size_t i = 0; i < n; i++)
        tr += mat[i][i];
    return tr;
}

template <typename U, typename T>
T det_recursion(const U &mat) {
    size_t n = mat.size();

    if (n == 1)
        return mat[0][0];
    if (n == 0)
        return T{};

    U submat(n - 1);
    T res{}, value{};
    for (size_t l = 0; l < n; l++) {
        submat = mat.minor(0, l).value();
        value = mat[0][l] * submat.det_recursion();
        res += l % 2 ? -value : value;
    }

    return res;
}

template <typename U, typename T>
T det_gauss(const U &src) {
    U mat = src;
    size_t n = mat.size();
    bool minus = false;

    if (n == 0)
        return T{};

    for (size_t i = 0; i < n; i++) {
        size_t max_index = mat.max_col_elem_index(i, i);

        if (is_zero(mat[max_index][i]))
            return T{};

        if (max_index != i) {
            mat.swap_rows(i, max_index);
            minus = !minus;
        }

        for (size_t j = i + 1; j < n; j++)
            mat.sub_row(j, i, mat[j][i] / mat[i][i]);
    }

    T res = mat[0][0];
    for (size_t i = 1; i < n; i++)
        res *= mat[i][i];

    res = minus ? -res : res;

    return res;
}

template <typename U, typename T>
T det_bareiss(const U &src) {
    U mat = src;
    size_t n = mat.size();
    bool minus = false;

    if (n == 0)
        return T{};

    for (size_t k = 0; k < n - 1; k++) {
        // For floating point, pivot before a small nonzero entry can
        // shrink subsequent minors below the zero tolerance.
        if (std::is_floating_point_v<T> || is_zero(mat[k][k])) {
            size_t max_index = mat.max_col_elem_index(k, k);
            if (is_zero(mat[max_index][k]))
                return T{};

            if (max_index != k) {
                mat.swap_rows(k, max_index);
                minus = !minus;
            }
        }

        for (size_t i = k + 1; i < n; i++) {
            for (size_t j = k + 1; j < n; j++) {
                if(k == 0) {
                    mat[i][j] = (mat[i][j] * mat[0][0] - mat[i][0] * mat[0][j]);
                } else {
                    mat[i][j] = (mat[i][j] * mat[k][k] - mat[i][k] * mat[k][j])
                              / mat[k - 1][k - 1];
                }
            }
        }
    }

    T res = minus ? -mat[n - 1][n - 1] : mat[n - 1][n - 1];
    return res;
}

template <typename U, typename T>
T det_lu(const U &src) {
    U mat = src;
    size_t n = mat.size();
    bool minus = false;

    if (n == 0)
        return T{};

    for (size_t k = 0; k < n; k++) {
        size_t max_index = mat.max_col_elem_index(k, k);
        if (is_zero(mat[max_index][k]))
            return T{};

        if (max_index != k) {
            mat.swap_rows(k, max_index);
            minus = !minus;
        }

        for (size_t i = k + 1; i < n; i++) {
            mat[i][k] /= mat[k][k];
            for (size_t j = k + 1; j < n; j++)
                mat[i][j] -= mat[i][k] * mat[k][j];
        }
    }

    T res = mat[0][0];
    for (size_t i = 1; i < n; i++)
        res *= mat[i][i];

    return minus ? -res : res;
}

} // namespace mat::operations
