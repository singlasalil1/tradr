# Find required packages
find_package(CURL REQUIRED)
find_package(nlohmann_json 3.7.3 REQUIRED)
find_package(OpenSSL REQUIRED)
find_package(Boost REQUIRED COMPONENTS system thread random)
find_package(Threads REQUIRED)

# Add WebSocket++ include directory
set(WEBSOCKETPP_INCLUDE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/../../third_party/websocketpp)

# Add OpenSSL and Boost libraries
target_link_libraries(hft_broker
    PRIVATE
    OpenSSL::SSL
    OpenSSL::Crypto
    Boost::system
    Boost::thread
    Threads::Threads
)

# Add the broker library
add_library(hft_broker
    broker_interface.cpp
    kite_broker.cpp
    websocket_client.cpp
)

# Link dependencies
target_link_libraries(hft_broker
    PRIVATE
    CURL::libcurl
    nlohmann_json::nlohmann_json
)

# Include directories
target_include_directories(hft_broker
    PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/../../include
    ${CURL_INCLUDE_DIRS}
)

# Set C++ standard and properties
target_compile_features(hft_broker PRIVATE cxx_std_17)
target_compile_definitions(hft_broker PRIVATE ASIO_STANDALONE _WEBSOCKETPP_CPP11_STL_ _WEBSOCKETPP_CPP11_FUNCTIONAL_)

# Set include directories
target_include_directories(hft_broker
    PRIVATE
    ${WEBSOCKETPP_INCLUDE_DIR}
    ${Boost_INCLUDE_DIRS}
)

# Install the library
install(TARGETS hft_broker
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
    RUNTIME DESTINATION bin
)

# Install headers
install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/../../include/broker/
    DESTINATION include/broker
    FILES_MATCHING PATTERN "*.hpp"
)
