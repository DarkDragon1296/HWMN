#include "validation.hpp"
#include <gtest/gtest.h>
#include <limits>
#include <sstream>

TEST(ValidationTest, UsesAbsoluteAndRelativeTolerances) {
    EXPECT_TRUE(validation::matches(1e-13, 0));
    EXPECT_FALSE(validation::matches(1e-8, 0));
    EXPECT_TRUE(validation::matches(-1e10 + 1, -1e10));
    EXPECT_FALSE(validation::matches(-1e10 + 100, -1e10));
}

TEST(ValidationTest, RejectsNonFiniteValues) {
    constexpr double infinity = std::numeric_limits<double>::infinity();
    EXPECT_FALSE(validation::matches(infinity, 1));
    EXPECT_FALSE(validation::matches(1, infinity));
    EXPECT_FALSE(validation::matches(std::numeric_limits<double>::quiet_NaN(), 0));
}

TEST(ValidationTest, ChecksBothRepresentationsAgainstReferences) {
    std::istringstream source{"1 2 2 dense -2 1 2 3 4 -1 0 1 1 0"};
    auto input = io::read_input(source);
    ASSERT_TRUE(input);
    std::ostringstream errors;
    for (const auto &algorithm : validation::ALGORITHMS) {
        EXPECT_EQ(validation::validate((*input)[0], 1, algorithm, errors),
                  validation::Result::Passed) << algorithm.name;
    }
    EXPECT_TRUE(errors.str().empty());
}

TEST(ValidationTest, RejectsPairAndReportsEachFailingMatrix) {
    std::istringstream source{"1 1 2 triangular 1 1 2 2"};
    auto input = io::read_input(source);
    ASSERT_TRUE(input);
    auto &batch = (*input)[0];
    batch.bfs[0][0][0] = 3;
    batch.jgs[1][0][0] = 4;
    for (const auto &algorithm : validation::ALGORITHMS) {
        std::ostringstream errors;
        EXPECT_EQ(validation::validate(batch, 1, algorithm, errors),
                  validation::Result::Failed);
        const auto report = errors.str();
        EXPECT_NE(report.find("(triangular, n=1)"), std::string::npos);
        EXPECT_NE(report.find("matrix 1"), std::string::npos);
        EXPECT_NE(report.find("matrix 2"), std::string::npos);
        EXPECT_NE(report.find("/Bf: expected 1, got 3"), std::string::npos);
        EXPECT_NE(report.find("/Jg: expected 2, got 4"), std::string::npos);
    }
}

TEST(ValidationTest, SkipsOversizedBatchesBeforeCalculation) {
    for (const auto &algorithm : validation::ALGORITHMS) {
        io::MatrixBatch batch;
        batch.matrix_size = algorithm.max_size + 1;
        std::ostringstream errors;
        EXPECT_EQ(validation::validate(batch, 1, algorithm, errors),
                  validation::Result::Skipped);
        EXPECT_TRUE(errors.str().empty());
    }
}
