#pragma once

#include "VLA.hpp"
#include <ostream>
#include <optional>
#include <type_traits>

namespace mat {

template <typename T>
class SqMatrixJg final {
    private:
    size_t n = 0;
    buffers::VLA<T> data = {};
    buffers::VLA<size_t> row_offsets = {};

    public:
    SqMatrixJg() = default;
    explicit SqMatrixJg(size_t n_);
    SqMatrixJg(size_t n_, std::initializer_list<T> values);
    template <typename It>
    SqMatrixJg(size_t n_, It begin, It end);
    static SqMatrixJg create_scalar(size_t n_, T value);
    static SqMatrixJg create_eye(size_t n_, T identity_value);
    
    template <bool Constness>
    class ProxyRow {
        using It = std::conditional_t<Constness, 
                                      typename buffers::VLA<T>::const_iterator,
                                      typename buffers::VLA<T>::iterator>;
        It row_data;
        public:
        ProxyRow(It row_);
        decltype(auto) operator[](size_t col) const;
    };

    ProxyRow<false> operator[](size_t row);
    ProxyRow<true>  operator[](size_t row) const;

    size_t size() const; 

    void dump(std::ostream& sink) const;

    void operator+=(const SqMatrixJg &mat);
    void operator-=(const SqMatrixJg &mat);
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

    std::optional<SqMatrixJg> submatrix(size_t sub_n, 
                                        size_t row, size_t col) const;
    // Even though the term 'minor' means a determinant 
    // of a certain kind of matrix constructed from the current one,
    // this function returns the minor's matrix itself, not it's determinant. 
    // If you want to, you
    // can call a determinant member function on it
    std::optional<SqMatrixJg> minor(size_t row, size_t col) const;
    SqMatrixJg mul(const SqMatrixJg &mat) const;
    SqMatrixJg transpose(void) const;
    SqMatrixJg neg(void) const;
    T tr(void) const;

    T det_recursion(void) const;
    T det_bareiss  (void) const;
    T det_lu       (void) const;
    T det_dodgson  (void) const;
    // Gauss algorithm uses division, 
    // so it is adviced not to use it with integer types
    T det_gauss    (void) const;

    private:
    inline void init_row_offsets();
};

template <typename T>
SqMatrixJg<T> operator+(const SqMatrixJg<T> lhs, const SqMatrixJg<T> &rhs);

template <typename T>
SqMatrixJg<T> operator-(const SqMatrixJg<T> lhs, const SqMatrixJg<T> &rhs);

template <typename T>
SqMatrixJg<T> operator-(const SqMatrixJg<T> lhs);

template <typename T>
SqMatrixJg<T> operator*(SqMatrixJg<T> lhs, 
                        const std::type_identity_t<T> &rhs);

template <typename T>
SqMatrixJg<T> operator*(const std::type_identity_t<T> &lhs, 
                        SqMatrixJg<T> rhs);

template <typename T>
SqMatrixJg<T> operator/(SqMatrixJg<T> lhs, 
                        const std::type_identity_t<T> &rhs);

}

#include "detail/SqMatrixJg.tpp"
