cmake_minimum_required(VERSION 3.15)
project(hftbot VERSION 0.1.0 LANGUAGES CXX)

# C++20 standard
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(WEBSOCKETPP_INCLUDE_DIR "/opt/homebrew/include/websocketpp")
set(Boost_USE_STATIC_LIBS OFF)
add_definitions(-DBOOST_ASIO_NO_DEPRECATED)

# Dependencies
find_package(Boost 1.89.0 REQUIRED)
find_package(spdlog CONFIG REQUIRED)
find_package(yaml-cpp CONFIG REQUIRED)
find_package(simdjson CONFIG REQUIRED)
find_package(OpenSSL REQUIRED)
find_package(Threads REQUIRED)
find_package(CURL REQUIRED)

# Include directories
include_directories(
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${CMAKE_CURRENT_SOURCE_DIR}/src
    ${Boost_INCLUDE_DIRS}
    ${CURL_INCLUDE_DIRS}
    ${WEBSOCKETPP_INCLUDE_DIR}
)

# Source files (minimal build for now)
file(GLOB_RECURSE SOURCES
    src/main.cpp
    src/indicators/*.cpp
)

# Add executable
add_executable(hftbot ${SOURCES})

# Link libraries
target_link_libraries(hftbot
    PRIVATE
    Boost::headers
    spdlog::spdlog
    Threads::Threads
)

# Set include directories
target_include_directories(hftbot
    PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

# Set properties
target_compile_features(hftbot PRIVATE cxx_std_20)
set_target_properties(hftbot PROPERTIES
    CXX_STANDARD 20
    CXX_STANDARD_REQUIRED ON
    CXX_EXTENSIONS OFF
)

# Install target
install(TARGETS hftbot DESTINATION bin)

# Testing
# enable_testing()
# add_subdirectory(tests)

# Package configuration
include(CMakePackageConfigHelpers)
write_basic_package_version_file(
    ${CMAKE_CURRENT_BINARY_DIR}/hftbot-config-version.cmake
    VERSION ${PROJECT_VERSION}
    COMPATIBILITY SameMajorVersion
)

install(
    FILES ${CMAKE_CURRENT_BINARY_DIR}/hftbot-config-version.cmake
    DESTINATION lib/cmake/hftbot
)
