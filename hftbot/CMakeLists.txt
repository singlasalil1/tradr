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
find_package(nlohmann_json CONFIG REQUIRED)
find_package(Threads REQUIRED)

# Include directories
include_directories(
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${CMAKE_CURRENT_SOURCE_DIR}/src
    ${Boost_INCLUDE_DIRS}
)

# Source files - choose which main to build
set(BUILD_WITH_BROKER ON CACHE BOOL "Build with broker integration")

if(BUILD_WITH_BROKER)
    # Full build with broker integration (excluding websocket for now)
    file(GLOB_RECURSE SOURCES
        src/main_broker_test.cpp
        src/broker/broker_interface.cpp
        src/broker/broker_config.cpp
        src/indicators/*.cpp
    )
    # Add yaml-cpp back for broker config
    find_package(yaml-cpp CONFIG REQUIRED)
    set(EXTRA_LIBS yaml-cpp::yaml-cpp nlohmann_json::nlohmann_json)
else()
    # Minimal build without broker
    file(GLOB_RECURSE SOURCES
        src/main.cpp
        src/indicators/*.cpp
    )
    set(EXTRA_LIBS "")
endif()

# Add executable
add_executable(hftbot ${SOURCES})

# Link libraries
target_link_libraries(hftbot
    PRIVATE
    Boost::headers
    spdlog::spdlog
    Threads::Threads
    ${EXTRA_LIBS}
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

# HTTP Server Build
add_executable(hftbot_server
    src/http_server.cpp
    src/broker/broker_interface.cpp
    src/broker/broker_config.cpp
    src/strategies/base_strategy.cpp
    src/strategies/strategy_config.cpp
    src/strategies/rule_nodes.cpp
    src/strategies/ema_crossover_strategy.cpp
    src/indicators/indicators.cpp
    src/data/mock_data_provider.cpp
    src/data/alphavantage_provider.cpp
    src/data/historical_data_provider_factory.cpp
)

target_link_libraries(hftbot_server
    PRIVATE
    Boost::headers
    spdlog::spdlog
    Threads::Threads
    yaml-cpp::yaml-cpp
    nlohmann_json::nlohmann_json
    curl
)

target_include_directories(hftbot_server
    PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(hftbot_server PRIVATE cxx_std_20)
set_target_properties(hftbot_server PROPERTIES
    CXX_STANDARD 20
    CXX_STANDARD_REQUIRED ON
    CXX_EXTENSIONS OFF
)

install(TARGETS hftbot_server DESTINATION bin)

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
