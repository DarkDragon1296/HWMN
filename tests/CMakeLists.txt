if (BUILD_TESTS)
    add_executable(matrix_tests
        vla_test.cpp
        matrix_test.cpp
        io_test.cpp
        validation_test.cpp
    )

    # CTest reserves the target name "test". Keep the existing executable path.
    set_target_properties(matrix_tests PROPERTIES OUTPUT_NAME test)
    target_link_libraries(matrix_tests PRIVATE matrix_core gtest gtest_main)

    include(GoogleTest)
    gtest_discover_tests(matrix_tests PROPERTIES LABELS cpp)
endif()

if (ENABLE_PYTHON_TESTS)
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    add_test(
        NAME python_tests
        COMMAND Python3::Interpreter -m unittest discover -s tests -p "test_*.py" -v
        WORKING_DIRECTORY "${PROJECT_SOURCE_DIR}"
    )
    set_tests_properties(python_tests PROPERTIES LABELS python)
endif()
