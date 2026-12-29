#pragma once

#include "SqMatrixJg.hpp"
#include "detail/SqMatrixOp.tpp"

namespace mat {

template <typename T>
SqMatrixJg<T>::SqMatrixJg(size_t n_) 
    : n{n_},
      data{buffers::VLA<buffers::VLA<T>>::create(n_)}
{
    init_rows();
}

template <typename T>
SqMatrixJg<T>::SqMatrixJg(size_t n_, 
                          std::initializer_list<T> values)
    : SqMatrixJg(n_)
{
    auto value = values.begin();
    for (size_t i = 0; i < n && value != values.end(); i++)
        for (size_t j = 0; j < n && value != values.end(); j++, ++value)
            data[i][j] = *value;
} 

template <typename T>
template <typename It>
SqMatrixJg<T>::SqMatrixJg(size_t n_, It begin, It end) 
    : SqMatrixJg(n_)
{
    for (size_t i = 0; i < n && begin != end; i++)
        for (size_t j = 0; j < n && begin != end; j++, ++begin)
            data[i][j] = *begin;
}

template <typename T>
SqMatrixJg<T> SqMatrixJg<T>::create_scalar(size_t n_, T value) {
    SqMatrixJg<T> mat(n_);
    for (size_t i = 0; i < n_; i++)
        for (size_t j = 0; j < n_; j++)
            mat[i][j] = value;
    return mat;
}

template <typename T>
SqMatrixJg<T> SqMatrixJg<T>::create_eye(size_t n_, T identity_value) {
    SqMatrixJg<T> mat(n_);
    for (size_t i = 0; i < n_; i++)
        mat[i][i] = identity_value;

    return mat;
}

template <typename T>
size_t SqMatrixJg<T>::size() const noexcept {
    return n;
}

template <typename T>
void SqMatrixJg<T>::dump(std::ostream &sink) const {
    operations::dump<SqMatrixJg<T>>(*this, sink);
}

template <typename T>
buffers::VLA<T>& SqMatrixJg<T>::operator[](size_t row) noexcept {
    return data[row];
}

template <typename T>
const buffers::VLA<T>& SqMatrixJg<T>::operator[](size_t row) const noexcept {
    return data[row];
}

template <typename T>
T& SqMatrixJg<T>::at(size_t row, size_t col) {
    return operations::at(*this, row, col);
}

template <typename T>
const T& SqMatrixJg<T>::at(size_t row, size_t col) const {
    return operations::at(*this, row, col);
}

template <typename T>
SqMatrixJg<T> operator+(SqMatrixJg<T> lhs, const SqMatrixJg<T> &rhs) {
    lhs += rhs;
    return lhs;
}

template <typename T>
SqMatrixJg<T> operator-(SqMatrixJg<T> lhs, const SqMatrixJg<T> &rhs) {
    lhs -= rhs;
    return lhs;
}

template <typename T>
SqMatrixJg<T> operator-(SqMatrixJg<T> lhs) {
    return lhs.neg();
}

template <typename T>
SqMatrixJg<T> operator*(SqMatrixJg<T> lhs, 
                        const std::type_identity_t<T> &rhs) {
    lhs *= rhs;
    return lhs;
}

template <typename T>
SqMatrixJg<T> operator*(const std::type_identity_t<T> &lhs, 
                        SqMatrixJg<T> rhs) {
    rhs *= lhs;
    return rhs;
}

template <typename T>
SqMatrixJg<T> operator/(SqMatrixJg<T> lhs, 
                        const std::type_identity_t<T> &rhs) {
    lhs /= rhs;
    return lhs;
}

template <typename T>
void SqMatrixJg<T>::operator+=(const SqMatrixJg &mat) {
    operations::add_assign(*this, mat);
}

template <typename T>
void SqMatrixJg<T>::operator-=(const SqMatrixJg &mat) {
    operations::sub_assign(*this, mat);
}

template <typename T>
void SqMatrixJg<T>::operator*=(const T &value) {
    for (size_t i = 0; i < n; i++) { 
        for (size_t j = 0; j < n; j++) {
            (*this)[i][j] *= value;
        }
    }
}

template <typename T>
void SqMatrixJg<T>::operator/=(const T &value) {
    operations::require_nonzero_divisor(value);
    for (size_t i = 0; i < n; i++) { 
        for (size_t j = 0; j < n; j++) {
            (*this)[i][j] /= value;
        }
    }
}

template <typename T>
void SqMatrixJg<T>::swap_rows(size_t i, size_t j) {
    operations::require_valid_indices(i, j, n);
    std::swap(data[i], data[j]);
}

template <typename T>
void SqMatrixJg<T>::swap_cols(size_t i, size_t j) {
    operations::swap_cols<SqMatrixJg<T>, T>(*this, i, j);
}

template <typename T>
void SqMatrixJg<T>::add_row(size_t i, size_t j, T coeff) {
    operations::add_row<SqMatrixJg<T>, T>(*this, i, j, coeff);
}

template <typename T>
void SqMatrixJg<T>::add_col(size_t i, size_t j, T coeff) {
    operations::add_col<SqMatrixJg<T>, T>(*this, i, j, coeff);
}

template <typename T>
void SqMatrixJg<T>::sub_row(size_t i, size_t j, T coeff) {
    operations::sub_row<SqMatrixJg<T>, T>(*this, i, j, coeff);
}

template <typename T>
void SqMatrixJg<T>::sub_col(size_t i, size_t j, T coeff) {
    operations::sub_col<SqMatrixJg<T>, T>(*this, i, j, coeff);
}

template <typename T>
void SqMatrixJg<T>::mul_row(size_t row, T value) {
    operations::mul_row(*this, row, value);
}

template <typename T>
void SqMatrixJg<T>::mul_col(size_t col, T value) {
    operations::mul_col(*this, col, value);
}

template <typename T>
void SqMatrixJg<T>::div_row(size_t row, T value) {
    operations::div_row(*this, row, value);
}

template <typename T>
void SqMatrixJg<T>::div_col(size_t col, T value) {
    operations::div_col(*this, col, value);
}

template <typename T>
size_t SqMatrixJg<T>::max_row_elem_index(size_t row, size_t start) const {
    return operations::max_row_elem_index<SqMatrixJg<T>, T>(*this, row, start);
}

template <typename T>
size_t SqMatrixJg<T>::max_col_elem_index(size_t col, size_t start) const {
    return operations::max_col_elem_index<SqMatrixJg<T>, T>(*this, col, start);
}

template <typename T>
std::optional<SqMatrixJg<T>> 
SqMatrixJg<T>::submatrix(size_t sub_n, size_t row, size_t col) const {
    return operations::submatrix<SqMatrixJg<T>, T>(*this, sub_n, row, col);
}

template <typename T>
std::optional<SqMatrixJg<T>> SqMatrixJg<T>::minor(size_t row, size_t col) const {
    return operations::minor(*this, row, col);
}

template <typename T>
SqMatrixJg<T> SqMatrixJg<T>::mul(const SqMatrixJg<T> &mat) const {
    return operations::mul(*this, mat);
}

template <typename T>
SqMatrixJg<T> SqMatrixJg<T>::transpose(void) const {
    return operations::transpose(*this);
}

template <typename T>
SqMatrixJg<T> SqMatrixJg<T>::neg(void) const {
    return operations::neg(*this);
}

template <typename T>
T SqMatrixJg<T>::tr(void) const {
    return operations::tr<SqMatrixJg<T>, T>(*this);
}

template <typename T>
T SqMatrixJg<T>::det_recursion(void) const {
    return operations::det_recursion<SqMatrixJg<T>, T>(*this);
}

template <typename T>
T SqMatrixJg<T>::det_gauss(void) const {
    return operations::det_gauss<SqMatrixJg<T>, T>(*this);
}

template <typename T>
T SqMatrixJg<T>::det_bareiss(void) const {
    return operations::det_bareiss<SqMatrixJg<T>, T>(*this);
}

template <typename T>
T SqMatrixJg<T>::det_lu(void) const {
    return operations::det_lu<SqMatrixJg<T>, T>(*this);
}
    
template <typename T>
inline void SqMatrixJg<T>::init_rows() {
    for (size_t i = 0; i < n; i++)
        data[i] = buffers::VLA<T>::create(n);
}

}
