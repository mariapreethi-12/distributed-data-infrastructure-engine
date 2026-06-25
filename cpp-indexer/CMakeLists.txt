cmake_minimum_required(VERSION 3.16)
project(distributed_data_indexer LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(indexer_core
    src/Record.cpp
    src/RecordIndex.cpp
)
target_include_directories(indexer_core PUBLIC src)

add_executable(indexer src/main.cpp)
target_link_libraries(indexer PRIVATE indexer_core)

enable_testing()
add_executable(indexer_tests tests/RecordIndexTest.cpp)
target_link_libraries(indexer_tests PRIVATE indexer_core)
add_test(NAME indexer_tests COMMAND indexer_tests)

