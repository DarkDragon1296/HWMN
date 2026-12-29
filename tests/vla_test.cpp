#include "VLA.hpp"
#include <gtest/gtest.h>

#include <array>
#include <concepts>
#include <iterator>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <type_traits>
#include <utility>

using namespace buffers;

#define EXPECT_VLA(actual, ...) \
    expect_vla(actual, __VA_ARGS__, __FILE__, __LINE__)

namespace {

template <typename T>
void expect_vla(const VLA<T> &actual,
                std::initializer_list<T> expected,
                const char *file, int line) {
    if (actual.size() != expected.size()) {
        ADD_FAILURE_AT(file, line)
            << "size mismatch: actual " << actual.size()
            << ", expected " << expected.size();
        return;
    }

    auto value = expected.begin();
    for (size_t i = 0; i < actual.size(); ++i, ++value)
        EXPECT_EQ(actual[i], *value)
            << "at index " << i << ", called from " << file << ":" << line;
}

struct DefaultInitializable {
    int value = 5;
    bool operator==(const DefaultInitializable &) const = default;
};

struct ThrowingAssignment {
    static inline size_t live_objects = 0;
    static inline int assignments_before_throw = -1;

    int value = 0;

    ThrowingAssignment() noexcept { ++live_objects; }
    explicit ThrowingAssignment(int value_) noexcept : value{value_} {
        ++live_objects;
    }
    ThrowingAssignment(const ThrowingAssignment &rhs) noexcept
        : value{rhs.value} {
        ++live_objects;
    }
    ~ThrowingAssignment() noexcept { --live_objects; }

    ThrowingAssignment &operator=(const ThrowingAssignment &rhs) {
        if (assignments_before_throw == 0)
            throw std::runtime_error("requested assignment failure");
        if (assignments_before_throw > 0)
            --assignments_before_throw;
        value = rhs.value;
        return *this;
    }
};

static_assert(VLAStorageElement<int>);
static_assert(VLAStorageElement<std::unique_ptr<int>>);
static_assert(!VLARepeatedAssignable<std::unique_ptr<int>>);
static_assert(!std::copy_constructible<VLA<std::unique_ptr<int>>>);
static_assert(!std::is_copy_assignable_v<VLA<std::unique_ptr<int>>>);

} // namespace

TEST(VLATest, DefaultAndZeroSizedConstruction) {
    {
        VLA<int> empty;
        EXPECT_EQ(empty.size(), 0U);
        EXPECT_EQ(empty.begin(), nullptr);
        EXPECT_EQ(empty.end(), nullptr);
    }

    {
        VLA<int> sized_empty(0, {1, 2, 3});
        EXPECT_EQ(sized_empty.size(), 0U);
        EXPECT_EQ(sized_empty.begin(), sized_empty.end());
    }
}

TEST(VLATest, InitializerListConstruction) {
    {
        VLA<int> exact{1, 2, 3};
        EXPECT_VLA(exact, {1, 2, 3});
    }

    {
        VLA<int> partial(4, {7, 8});
        EXPECT_VLA(partial, {7, 8, 0, 0});
    }

    {
        VLA<int> excess(2, {4, 5, 6});
        EXPECT_VLA(excess, {4, 5});
    }

    {
        VLA<DefaultInitializable> partial(3, {DefaultInitializable{9}});
        EXPECT_VLA(partial, {DefaultInitializable{9},
                             DefaultInitializable{},
                             DefaultInitializable{}});
    }
}

TEST(VLATest, InputIteratorRangeConstruction) {
    {
        std::initializer_list<int> values{1, 2, 3, 4, 5};
        VLA<int> truncated(3, values.begin(), values.end());
        EXPECT_VLA(truncated, {1, 2, 3});
    }

    {
        std::istringstream input{"10 20"};
        VLA<int> padded(4,
                        std::istream_iterator<int>{input},
                        std::istream_iterator<int>{});
        EXPECT_VLA(padded, {10, 20, 0, 0});
    }

    {
        std::initializer_list<int> values{5, 6, 7};
        VLA<int> exact(values);
        EXPECT_VLA(exact, values);
    }
}

TEST(VLATest, FactoryFillsAllElementsAndHandlesZeroSize) {
    {
        VLA<int> filled = VLA<int>::create(3, 11);
        EXPECT_VLA(filled, {11, 11, 11});
    }

    {
        VLA<int> default_filled = VLA<int>::create(4);
        EXPECT_VLA(default_filled, {0, 0, 0, 0});
    }

    {
        VLA<int> empty = VLA<int>::create(0, 11);
        EXPECT_EQ(empty.size(), 0U);
        EXPECT_EQ(empty.begin(), empty.end());
    }
}

TEST(VLATest, MutableAndConstIteration) {
    VLA<int> values{1, 2, 3, 4};
    EXPECT_EQ(std::distance(values.begin(), values.end()), 4);

    int expected = 1;
    for (int &value : values)
        EXPECT_EQ(value, expected++);

    values[1] = 9;
    EXPECT_EQ(values[1], 9);

    const VLA<int> &constant = values;
    EXPECT_EQ(constant.begin(), constant.cbegin());
    EXPECT_EQ(constant.end(), constant.cend());
    EXPECT_EQ(*constant.begin(), 1);
    EXPECT_EQ(constant[1], 9);
}

TEST(VLATest, CheckedAccessThrowsOutOfRange) {
    VLA<int> values{1, 2, 3};
    EXPECT_EQ(values.at(0), 1);
    values.at(1) = 9;
    EXPECT_EQ(values[1], 9);

    const VLA<int> &constant = values;
    EXPECT_EQ(constant.at(1), 9);
    EXPECT_THROW(values.at(values.size()), std::out_of_range);
    EXPECT_THROW(constant.at(values.size()), std::out_of_range);

    VLA<int> empty;
    EXPECT_THROW(empty.at(0), std::out_of_range);
}

TEST(VLATest, CopyConstructionIsIndependent) {
    VLA<int> source{1, 2, 3};
    VLA<int> copy(source);

    EXPECT_VLA(copy, {1, 2, 3});
    copy[0] = 9;
    EXPECT_EQ(source[0], 1);
    EXPECT_EQ(copy[0], 9);
}

TEST(VLATest, CopyAssignmentHandlesDifferentAndEmptySizes) {
    {
        VLA<int> source{1, 2, 3};
        VLA<int> destination{7, 8};

        destination = source;
        EXPECT_VLA(destination, {1, 2, 3});
        EXPECT_VLA(source, {1, 2, 3});
    }

    {
        VLA<int> source;
        VLA<int> destination{7, 8};

        destination = source;
        EXPECT_EQ(destination.size(), 0U);
        EXPECT_EQ(destination.begin(), destination.end());
    }

    {
        VLA<int> source{1, 2};
        VLA<int> destination;

        destination = source;
        EXPECT_VLA(destination, {1, 2});
    }
}

TEST(VLATest, CopyAssignmentWithSameSize) {
    VLA<int> source{1, 2, 3};
    VLA<int> destination{7, 8, 9};

    destination = source;
    EXPECT_VLA(destination, {1, 2, 3});
}

TEST(VLATest, SelfCopyAssignmentPreservesContents) {
    VLA<int> values{1, 2, 3};
    values = values;
    EXPECT_VLA(values, {1, 2, 3});
}

TEST(VLATest, MoveConstructionAndAssignmentLeaveSourcesEmpty) {
    {
        VLA<int> source{1, 2, 3};
        VLA<int> moved(std::move(source));

        EXPECT_VLA(moved, {1, 2, 3});
        EXPECT_EQ(source.size(), 0U);
        EXPECT_EQ(source.begin(), source.end());
    }

    {
        VLA<int> source{4, 5};
        VLA<int> destination{8, 9, 10};

        destination = std::move(source);
        EXPECT_VLA(destination, {4, 5});
        EXPECT_EQ(source.size(), 0U);
        EXPECT_EQ(source.begin(), source.end());
    }
}

TEST(VLATest, MoveOnlyElementsWorkWhenCopyOperationsAreNotUsed) {
    std::array<std::unique_ptr<int>, 2> source{
        std::make_unique<int>(3),
        std::make_unique<int>(8),
    };

    VLA<std::unique_ptr<int>> values(
        source.size(),
        std::make_move_iterator(source.begin()),
        std::make_move_iterator(source.end()));

    ASSERT_NE(values[0], nullptr);
    ASSERT_NE(values[1], nullptr);
    EXPECT_EQ(*values[0], 3);
    EXPECT_EQ(*values[1], 8);
    EXPECT_EQ(source[0], nullptr);
    EXPECT_EQ(source[1], nullptr);

    VLA<std::unique_ptr<int>> moved(std::move(values));
    EXPECT_EQ(values.size(), 0U);
    ASSERT_NE(moved[0], nullptr);
    ASSERT_NE(moved[1], nullptr);
    EXPECT_EQ(*moved[0], 3);
    EXPECT_EQ(*moved[1], 8);
}

TEST(VLATest, ThrowingRangeConstructionDoesNotLeakElements) {
    const std::initializer_list<ThrowingAssignment> values {
        ThrowingAssignment{1}, 
        ThrowingAssignment{2},
    };
    const size_t live_before = ThrowingAssignment::live_objects;
    ThrowingAssignment::assignments_before_throw = 1;

    EXPECT_THROW(
        ([&] {
            VLA<ThrowingAssignment> failed(2, values.begin(), values.end());
            (void)failed;
        }()),
        std::runtime_error);

    ThrowingAssignment::assignments_before_throw = -1;
    EXPECT_EQ(ThrowingAssignment::live_objects, live_before);
}

TEST(VLATest, ThrowingFactoryFillDoesNotLeakElements) {
    const size_t live_before = ThrowingAssignment::live_objects;
    ThrowingAssignment::assignments_before_throw = 1;

    EXPECT_THROW(
        VLA<ThrowingAssignment>::create(2, ThrowingAssignment{3}),
        std::runtime_error);

    ThrowingAssignment::assignments_before_throw = -1;
    EXPECT_EQ(ThrowingAssignment::live_objects, live_before);
}

TEST(VLATest, ThrowingCopyConstructionDoesNotLeakElements) {
    VLA<ThrowingAssignment> source {
        ThrowingAssignment{1}, 
        ThrowingAssignment{2},
    };
    const size_t live_before = ThrowingAssignment::live_objects;
    ThrowingAssignment::assignments_before_throw = 1;

    EXPECT_THROW(
        ([&] {
            VLA<ThrowingAssignment> failed(source);
            (void)failed;
        }()),
        std::runtime_error);

    ThrowingAssignment::assignments_before_throw = -1;
    EXPECT_EQ(ThrowingAssignment::live_objects, live_before);
}

TEST(VLATest, ThrowingCopyAssignmentPreservesDestinationAndDoesNotLeak) {
    {
        VLA<ThrowingAssignment> source {
            ThrowingAssignment{1}, 
            ThrowingAssignment{2},
        };
        VLA<ThrowingAssignment> destination {
            ThrowingAssignment{7}, 
            ThrowingAssignment{8},
        };
        const size_t live_before = ThrowingAssignment::live_objects;

        ThrowingAssignment::assignments_before_throw = 1;
        EXPECT_THROW(destination = source, std::runtime_error);
        ThrowingAssignment::assignments_before_throw = -1;

        EXPECT_EQ(destination[0].value, 7);
        EXPECT_EQ(destination[1].value, 8);
        EXPECT_EQ(source[0].value, 1);
        EXPECT_EQ(source[1].value, 2);
        EXPECT_EQ(ThrowingAssignment::live_objects, live_before);
    }

    EXPECT_EQ(ThrowingAssignment::live_objects, 0U);
}
