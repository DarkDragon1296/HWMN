# ----------------------------
# How to use this build system:
# If you are inside of the root directory of this project:
#   cmake -B build
#   cmake --build build
# If you are already inside of a build directory:
#   cmake -S ..
#   cmake --build .
# ----------------------------
cmake_minimum_required(VERSION 3.13)

# The project itself 
# (sets a bunch of platform things under the hood,
#  hence why we call it first)
project(matrices LANGUAGES CXX)

# Build flags
# To switch to debug/release mode, add
# '-DCMAKE_BUILD_TYPE=Release/Debug' to your cmake command
# This sets the build type to Debug if it hasn't been set
set(default_build_tests OFF)
set(default_python_tests OFF)
if ("${CMAKE_BUILD_TYPE}" STREQUAL "")
  set(CMAKE_BUILD_TYPE Debug)
  set(default_build_tests ON)
  set(default_python_tests ON)
endif()

option(BUILD_TESTS "Build and register C++ tests" ${default_build_tests})
option(ENABLE_PYTHON_TESTS "Register Python script tests with CTest" ${default_python_tests})

set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
set(CMAKE_CXX_FLAGS 
    "-Wall -Wextra -Weffc++                                    \
	 -Waggressive-loop-optimizations                           \
	 -Wmissing-declarations -Wcast-align                       \
	 -Wcast-qual -Wchar-subscripts                             \
	 -Wconversion -Wctor-dtor-privacy -Wempty-body             \
	 -Wfloat-equal -Wformat-nonliteral -Wformat-security       \
	 -Wformat-signedness -Wformat=2 -Winline -Wlogical-op      \
	 -Wnon-virtual-dtor -Wopenmp-simd -Woverloaded-virtual     \
	 -Wpacked -Wpointer-arith -Winit-self -Wredundant-decls    \
	 -Wshadow -Wsign-conversion -Wsign-promo                   \
	 -Wstrict-null-sentinel -Wstrict-overflow=2                \
	 -Wsuggest-attribute=noreturn -Wsuggest-final-methods      \
	 -Wsuggest-final-types -Wsuggest-override -Wswitch-default \
	 -Wswitch-enum -Wsync-nand -Wundef -Wunreachable-code      \
	 -Wunused -Wuseless-cast -Wvariadic-macros                 \
	 -Wno-literal-suffix -Wno-missing-field-initializers       \
     -Wno-narrowing -Wno-old-style-cast -Wno-varargs           \
	 -fcheck-new -fsized-deallocation -fstrict-overflow        \
	 -Wstack-usage=8192 -pie -fPIE -Werror=vla")
set(CMAKE_CXX_FLAGS_DEBUG
    "-O0 -ggdb                                                     \
     -Wstack-protector -fstack-protector                           \
	 -fno-omit-frame-pointer                                       \
     -fsanitize=address,alignment,bool,bounds,enum                 \
     -fsanitize=float-cast-overflow,float-divide-by-zero,          \
     -fsanitize=integer-divide-by-zero,leak,nonnull-attribute,     \
     -fsanitize=null,object-size,return,returns-nonnull-attribute, \
     -fsanitize=shift,signed-integer-overflow,undefined,           \
     -fsanitize=unreachable,vla-bound,vptr")
set(CMAKE_CXX_FLAGS_RELEASE "-O3 -Wno-inline")

add_library(matrix_core STATIC
    src/io.cpp
    src/validation.cpp
)
target_include_directories(matrix_core PUBLIC "${PROJECT_SOURCE_DIR}/include")
target_compile_features(matrix_core PUBLIC cxx_std_20)

find_package(benchmark REQUIRED)

add_executable(matrices
    src/main.cpp
    src/benchmarks.cpp
)
target_link_libraries(matrices PRIVATE 
    matrix_core 
    benchmark::benchmark
)

if (BUILD_TESTS OR ENABLE_PYTHON_TESTS)
    enable_testing()
    add_subdirectory(tests)
endif()
