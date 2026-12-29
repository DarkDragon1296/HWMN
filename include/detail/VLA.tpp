#pragma once
#include "VLA.hpp"
#include <algorithm>
#include <cassert>
#include <memory>
#include <stdexcept>

namespace buffers {

template <VLAStorageElement T>
VLA<T>::VLA(size_t n_, std::initializer_list<T> values) 
    requires VLARepeatedAssignable<T> && VLAValueAssignable<T>
    : VLA(n_, values.begin(), values.end()) {}

template <VLAStorageElement T>
VLA<T>::VLA(std::initializer_list<T> values) 
    requires VLARepeatedAssignable<T> && VLAValueAssignable<T>
    : VLA(values.size(), values.begin(), values.end()) {}

template <VLAStorageElement T>
template <std::input_iterator It>
    requires VLAInputAssignable<T, It>
VLA<T>::VLA(size_t n_, It begin, It end) 
    : data{nullptr}, 
      n{n_} 
{
    std::unique_ptr<T[]> allocation(n_ ? new T[n_] : nullptr);
    size_t i = 0;
    for (; i < n_ && begin != end; ++i, ++begin)
        allocation[i] = *begin;
    for (; i < n_; ++i)
        allocation[i] = T{};
    data = allocation.release();
}

template <VLAStorageElement T>
VLA<T> VLA<T>::create(size_t n_, T value)
    requires VLARepeatedAssignable<T>
{
    VLA vla;
    if (!n_)
        return vla;

    vla.data = new T[n_];
    vla.n = n_;
    std::fill(vla.begin(), vla.end(), value);

    return vla;
}

template <VLAStorageElement T>
VLA<T>::VLA(const VLA &rhs) 
    requires VLARepeatedAssignable<T>
    : data{nullptr},
      n{rhs.n}
{
    std::unique_ptr<T[]> allocation(rhs.n ? new T[rhs.n] : nullptr);
    if (rhs.n) {
        std::copy(rhs.data, rhs.data + rhs.n, allocation.get());
        data = allocation.release();
    }
}

template <VLAStorageElement T>
VLA<T>::VLA(VLA &&rhs) noexcept 
    : data{rhs.data},
      n{rhs.n}
{
    rhs.data = nullptr;
    rhs.n    = 0;
}

template <VLAStorageElement T>
VLA<T> &VLA<T>::operator=(const VLA &rhs)
    requires VLARepeatedAssignable<T>
{
    if (this == &rhs)
        return *this;

    VLA copy(rhs);
    swap(copy);
    return *this;
}

template <VLAStorageElement T>
VLA<T> &VLA<T>::operator=(VLA &&rhs) noexcept {
    if (this == &rhs)
        return *this;

    release();
    data = rhs.data;
    rhs.data = nullptr;
    n = rhs.n;
    rhs.n = 0;

    return *this;
}

template <VLAStorageElement T>
VLA<T>::~VLA() noexcept {
    release();
}

template <VLAStorageElement T>
T &VLA<T>::operator[](size_t i) & noexcept { 
    assert(i < n);
    return data[i]; 
}

template <VLAStorageElement T>
const T &VLA<T>::operator[](size_t i) const & noexcept { 
    assert(i < n);
    return data[i];
}

template <VLAStorageElement T>
T &VLA<T>::at(size_t i) & {
    if (i >= n)
        throw std::out_of_range("VLA index out of range");
    return data[i];
}

template <VLAStorageElement T>
const T &VLA<T>::at(size_t i) const & {
    if (i >= n)
        throw std::out_of_range("VLA index out of range");
    return data[i];
}

template <VLAStorageElement T>
size_t VLA<T>::size() const noexcept { 
    return n; 
}

template <VLAStorageElement T>
typename VLA<T>::iterator VLA<T>::begin() & noexcept {
    return data; 
}
template <VLAStorageElement T>
typename VLA<T>::iterator VLA<T>::end() & noexcept {
    return data ? data + n : nullptr; 
}
template <VLAStorageElement T>
typename VLA<T>::const_iterator VLA<T>::begin() const & noexcept {
    return data;
}
template <VLAStorageElement T>
typename VLA<T>::const_iterator VLA<T>::end() const & noexcept {
    return data ? data + n : nullptr;
}
template <VLAStorageElement T>
typename VLA<T>::const_iterator VLA<T>::cbegin() const & noexcept {
    return data; 
}
template <VLAStorageElement T>
typename VLA<T>::const_iterator VLA<T>::cend() const & noexcept {
    return data ? data + n : nullptr;
}

template <VLAStorageElement T>
void VLA<T>::release() noexcept {
    delete[] data;
}

template <VLAStorageElement T>
void VLA<T>::swap(VLA &other) noexcept {
    std::swap(data, other.data);
    std::swap(n, other.n);
}

}
