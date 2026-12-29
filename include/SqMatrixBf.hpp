#pragma once

#include "VLA.hpp"
#include <ostream>
#include <optional>
#include <type_traits>

namespace mat {

template <typename T>
class SqMatrixBf final {
    private:
    size_t n = 0;
    buffers::VLA<T> data = {};

    public:
    SqMatrixBf() noexcept = default;
    explicit SqMatrixBf(size_t n_);
    SqMatrixBf(size_t n_, std::initializer_list<T> values);
    template <typename It>
    SqMatrixBf(size_t n_, It begin, It end);
    static SqMatrixBf create_scalar(size_t n_, T value);
    static SqMatrixBf create_eye(size_t n_, T identity_value);

    template <bool Constness>
    class ProxyRow {
        using It = std::conditional_t<Constness, 
                                      typename buffers::VLA<T>::const_iterator,
                                      typename buffers::VLA<T>::iterator>;
        It row_data;
        public:
        ProxyRow(It row_) noexcept;
        decltype(auto) operator[](size_t col) const noexcept;
    };

    ProxyRow<false> operator[](size_t row) & noexcept;
    ProxyRow<true>  operator[](size_t row) const & noexcept;
    ProxyRow<false> operator[](size_t row) && = delete;
    ProxyRow<true>  operator[](size_t row) const && = delete;
    T& at(size_t row, size_t col) &;
    const T& at(size_t row, size_t col) const &;
    T& at(size_t row, size_t col) && = delete;
    const T& at(size_t row, size_t col) const && = delete;

    size_t size() const noexcept;

    void dump(std::ostream& sink) const;

    /* TODO: check SqMatrixBf &method() &; */

    void operator+=(const SqMatrixBf &mat);
    void operator-=(const SqMatrixBf &mat);
    void operator*=(const T &value);
    void operator/=(const T &value);

    void swap_rows(size_t i, size_t j);
    void swap_cols(size_t i, size_t j);

    void add_row(size_t i, size_t j, T coeff);
    void add_col(size_t i, size_t j, T coeff);
    void sub_row(size_t i, size_t j, T coeff);
    void sub_col(size_t i, size_t j, T coeff);

    void mul_row(size_t row, T value);
    void mul_col(size_t col, T value);
    void div_row(size_t row, T value);
    void div_col(size_t col, T value);

    size_t max_row_elem_index(size_t row, size_t start) const;
    size_t max_col_elem_index(size_t col, size_t start) const;

    std::optional<SqMatrixBf> submatrix(size_t sub_n, 
                                        size_t row, size_t col) const;
    // Even though the term 'minor' means a determinant 
    // of a certain kind of matrix constructed from the current one,
    // this function returns the minor's matrix itself, not it's determinant. 
    // If you want to, you
    // can call a determinant member function on it
    std::optional<SqMatrixBf> minor(size_t row, size_t col) const;
    SqMatrixBf mul(const SqMatrixBf &mat) const;
    SqMatrixBf transpose(void) const;
    SqMatrixBf neg(void) const;
    T tr(void) const;

    T det_recursion(void) const;
    T det_bareiss  (void) const;
    // Gauss and LU algorithms use division, so avoid integer types
    T det_lu       (void) const;
    T det_gauss    (void) const;
};

template <typename T>
SqMatrixBf<T> operator+(const SqMatrixBf<T> lhs, const SqMatrixBf<T> &rhs);

template <typename T>
SqMatrixBf<T> operator-(const SqMatrixBf<T> lhs, const SqMatrixBf<T> &rhs);

template <typename T>
SqMatrixBf<T> operator-(const SqMatrixBf<T> lhs);

template <typename T>
SqMatrixBf<T> operator*(SqMatrixBf<T> lhs, 
                        const std::type_identity_t<T> &rhs);

template <typename T>
SqMatrixBf<T> operator*(const std::type_identity_t<T> &lhs, 
                        SqMatrixBf<T> rhs);

template <typename T>
SqMatrixBf<T> operator/(SqMatrixBf<T> lhs, 
                        const std::type_identity_t<T> &rhs);

}
#include "detail/SqMatrixBf.tpp"
