#pragma once
#include <concepts>
#include <cstddef>
#include <initializer_list>
#include <iterator>
#include <type_traits>

namespace buffers {

template <typename T>
concept VLAStorageElement = std::default_initializable<T> && 
                            std::is_nothrow_destructible_v<T>;

template <typename T>
concept VLARepeatedAssignable = requires(T &destination, const T &source) {
    destination = source;
};

template <typename T>
concept VLAValueAssignable = requires(T &destination) {
    destination = T{};
};

template <typename T, typename It>
concept VLAInputAssignable =
    std::input_iterator<It> &&
    requires(T &destination, It &source) {
        destination = *source;
        destination = T{};
    };

template <VLAStorageElement T>
class VLA final {
    static_assert(VLAStorageElement<T>,
                  "VLA<T> requires a default-initializable type with a "
                  "non-throwing destructor");

    private:
    T *data  = nullptr;
    size_t n = 0;

    public: // Construstors
    VLA() noexcept = default;

    /// Allocates n_ T's and copies up to n_ values.
    /// Value-initializes any remaining elements.
    /// In order to not fall into VLA(std::initializer_list<T>) constructor,
    ///     make sure that either T isnt compatible with size_t, 
    ///     or that you use the regular init (), not uniform init {}
    VLA(size_t n_, std::initializer_list<T> values)
        requires VLARepeatedAssignable<T> && VLAValueAssignable<T>;

    /// Allocates n_ T's and copies up to n_ elements 
    /// from the range (the range may use input iterators). 
    /// Value-initializes any remaining elements.
    template <std::input_iterator It>
        requires VLAInputAssignable<T, It>
    VLA(size_t n_, It begin, It end);

    /// Allocates exactly values.size() T's and copies them over
    VLA(std::initializer_list<T> values)
        requires VLARepeatedAssignable<T> && VLAValueAssignable<T>;

    /// Allocates n_ values and default inits them with selected value
    static VLA create(size_t n_, T value = T{})
        requires VLARepeatedAssignable<T>;

    public: // Rule of Five
    VLA(const VLA &rhs)
        requires VLARepeatedAssignable<T>;
    VLA(VLA &&rhs) noexcept;    
    VLA &operator=(const VLA &rhs)
        requires VLARepeatedAssignable<T>;
    VLA &operator=(VLA &&rhs) noexcept; 
    ~VLA() noexcept;

    public: // Selectors
    /// Asserts that i is in bounds in debug builds; otherwise unchecked.
    T &operator[](size_t i) & noexcept;
    const T &operator[](size_t i) const & noexcept;
    T &operator[](size_t i) && = delete;
    const T &operator[](size_t i) const && = delete;
    /// Throws std::out_of_range if out of bounds
    T &at(size_t i) &;
    const T &at(size_t i) const &;
    T &at(size_t i) && = delete;
    const T &at(size_t i) const && = delete;
    size_t size() const noexcept;

    public: // Iterators
    using iterator       = T *;
    using const_iterator = const T *;

    iterator       begin() & noexcept;
    iterator       end() & noexcept;
    const_iterator begin() const & noexcept;
    const_iterator end() const & noexcept;
    const_iterator cbegin() const & noexcept;
    const_iterator cend() const & noexcept;
    iterator       begin() && = delete;
    iterator       end() && = delete;
    const_iterator begin() const && = delete;
    const_iterator end() const && = delete;
    const_iterator cbegin() const && = delete;
    const_iterator cend() const && = delete;

    private:
    void release() noexcept;
    void swap(VLA &other) noexcept;
};

}

#include "detail/VLA.tpp"
