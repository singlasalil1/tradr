# Common module
add_library(hftbot_common
    common/types.hpp
    common/utils.cpp
)

target_include_directories(hftbot_common
    PUBLIC 
        ${CMAKE_CURRENT_SOURCE_DIR}/../include
        ${CMAKE_CURRENT_SOURCE_DIR}
)

# Market Data Gateway
add_library(hftbot_mdg
    mdg/market_data_gateway.hpp
    mdg/market_data_gateway.cpp
)

target_link_libraries(hftbot_mdg
    PRIVATE
        hftbot_common
        spdlog::spdlog
        yaml-cpp
)

# Indicators
add_library(hftbot_indicators
    indicators/indicators.hpp
    indicators/indicators.cpp
)

target_link_libraries(hftbot_indicators
    PRIVATE
        hftbot_common
        spdlog::spdlog
)

# Strategy VM
add_library(hftbot_strategy_vm
    strategy_vm/strategy_vm.hpp
    strategy_vm/strategy_vm.cpp
)

target_link_libraries(hftbot_strategy_vm
    PRIVATE
        hftbot_common
        hftbot_indicators
        yaml-cpp
)

# Order Management System
add_library(hftbot_oms
    oms/order_management_system.hpp
    oms/order_management_system.cpp
)

target_link_libraries(hftbot_oms
    PRIVATE
        hftbot_common
        spdlog::spdlog
)

# Risk Management
add_library(hftbot_risk
    risk/risk_manager.hpp
    risk/risk_manager.cpp
)

target_link_libraries(hftbot_risk
    PRIVATE
        hftbot_common
        hftbot_oms
        spdlog::spdlog
)

# Broker API
add_library(hftbot_broker
    broker/broker_api.hpp
    broker/broker_base.cpp
)

target_link_libraries(hftbot_broker
    PRIVATE
        hftbot_common
        hftbot_oms
        spdlog::spdlog
        Boost::system
        Boost::thread
)

# Include directories
target_include_directories(hftbot_common INTERFACE ${CMAKE_CURRENT_SOURCE_DIR}/../include)

# Set include directories for all targets
foreach(target 
    hftbot_mdg 
    hftbot_indicators 
    hftbot_strategy_vm 
    hftbot_oms 
    hftbot_risk 
    hftbot_broker
)
    target_include_directories(${target} 
        PRIVATE 
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_CURRENT_SOURCE_DIR}
    )
    if(TARGET hftbot_common)
        target_link_libraries(${target} PRIVATE hftbot_common)
    endif()
endforeach()
