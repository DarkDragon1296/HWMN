#pragma once
#include <cstddef>
#include <initializer_list>

namespace buffers {

/// T must have a non-throwing destructor. A throwing destructor during
/// array cleanup cannot be recovered from and may terminate the program.
template <typename T>
class VLA final {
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
    VLA(size_t n_, std::initializer_list<T> values); 

    /// Allocates n_ T's and copies up to n_ elements 
    /// from the range (the range may use input iterators). 
    /// Value-initializes any remaining elements.
    template <typename It>
    VLA(size_t n_, It begin, It end);

    /// Allocates exactly values.size() T's and copies them over
    VLA(std::initializer_list<T> values);

    /// Allocates n_ values and default inits them with selected value
    static VLA create(size_t n_, T value = T{});

    public: // Rule of Five
    VLA(const VLA &rhs);
    VLA(VLA &&rhs) noexcept;    
    VLA &operator=(const VLA &rhs);
    VLA &operator=(VLA &&rhs) noexcept; 
    ~VLA() noexcept;

    public: // Selectors
    /// Asserts that i is in bounds in debug builds; otherwise unchecked.
    T &operator[](size_t i) & noexcept;
    const T &operator[](size_t i) const & noexcept;
    size_t size() const noexcept;

    public: // Iterators
    using iterator       = T *;
    using const_iterator = const T *;

    iterator       begin()        noexcept;
    iterator       end()          noexcept; 
    const_iterator begin()  const noexcept; 
    const_iterator end()    const noexcept; 
    const_iterator cbegin() const noexcept; 
    const_iterator cend()   const noexcept; 

    private:
    void release() noexcept;
    void swap(VLA &other) noexcept;
};

}

#include "detail/VLA.tpp"
