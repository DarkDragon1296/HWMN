add_executable(test
    vla_test.cpp
    matrix_test.cpp
    io_test.cpp
    validation_test.cpp
)

target_link_libraries(test PRIVATE 
    matrix_core 
    gtest 
    gtest_main
)
