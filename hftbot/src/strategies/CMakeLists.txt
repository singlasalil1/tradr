# Add the strategies library
add_library(hft_strategies
    ema_crossover_strategy.cpp
)

# Link dependencies
target_link_libraries(hft_strategies
    PRIVATE
    hft_indicators
    spdlog::spdlog
)

# Include directories
target_include_directories(hft_strategies
    PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/../../include
    PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}
)

# Set C++ standard
target_compile_features(hft_strategies PRIVATE cxx_std_17)

# Install the library
install(TARGETS hft_strategies
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
    RUNTIME DESTINATION bin
)

# Install headers
install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/../../include/strategies/
    DESTINATION include/strategies
    FILES_MATCHING PATTERN "*.hpp"
)
