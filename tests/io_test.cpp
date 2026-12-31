#include "io.hpp"
#include <gtest/gtest.h>
#include <sstream>

TEST(InputTest, ReadsPairedMatricesAndReferencesAcrossBatches) {
    std::istringstream source{
        "2\n"
        "2 2 dense\n"
        "-2\n1 2\n3 4\n"
        "-1\n0 1\n1 0\n"
        "1 1 dense\n0.25\n2.5e-1"};
    auto input = io::read_input(source);
    ASSERT_TRUE(input);
    ASSERT_EQ(input->size(), 2U);

    const auto &first = (*input)[0];
    EXPECT_EQ(first.family, io::MatrixFamily::Dense);
    EXPECT_EQ(first.matrix_size, 2U);
    ASSERT_EQ(first.bfs.size(), 2U);
    ASSERT_EQ(first.jgs.size(), 2U);
    ASSERT_EQ(first.determinants.size(), 2U);
    EXPECT_EQ(first.determinants[0], -2);
    EXPECT_EQ(first.determinants[1], -1);
    EXPECT_EQ(first.bfs[0].at(1, 0), 3);
    EXPECT_EQ(first.jgs[0].at(0, 1), 2);
    EXPECT_EQ(first.bfs[1].at(0, 0), 0);
    EXPECT_EQ(first.jgs[1].at(1, 0), 1);

    const auto &second = (*input)[1];
    EXPECT_EQ(second.matrix_size, 1U);
    EXPECT_EQ(second.determinants.at(0), 0.25);
    EXPECT_EQ(second.bfs.at(0).at(0, 0), 0.25);
    EXPECT_EQ(second.jgs.at(0).at(0, 0), 0.25);
}

TEST(InputTest, PreservesFamilyNamesAcrossMixedBatches) {
    std::istringstream source{
        "6 1 1 dense 1 1  1 1 no_swap 1 1  1 1 max_swap 1 1 "
        "1 1 triangular 1 1  1 1 singular 0 0  1 1 sparse 1 1"};
    auto input = io::read_input(source);
    ASSERT_TRUE(input);
    ASSERT_EQ(input->size(), 6U);
    const char *names[] = {"dense", "no_swap", "max_swap", "triangular", "singular", "sparse"};
    for (size_t i = 0; i < input->size(); ++i)
        EXPECT_STREQ(io::family_name((*input)[i].family), names[i]);
}

TEST(InputTest, RejectsInvalidHeaders) {
    for (const char *text : {"", "-1", "0", "1 0 1 dense", "1 1 -1 dense",
                             "1 1 1 unknown", "1 4294967296 1 dense"}) {
        std::istringstream source{text};
        EXPECT_FALSE(io::read_input(source)) << text;
    }
}

TEST(InputTest, RejectsInvalidOrIncompleteData) {
    for (const char *text : {"1 1 1 dense nan 1", "1 1 1 dense 1 inf",
                             "1 2 1 dense 1 1 0 0", "1 1 1 dense 1 1 extra",
                             "2 1 1 dense 1 1"}) {
        std::istringstream source{text};
        EXPECT_FALSE(io::read_input(source)) << text;
    }
}
