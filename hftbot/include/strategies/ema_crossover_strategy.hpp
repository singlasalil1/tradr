#pragma once

#include <memory>
#include <spdlog/spdlog.h>
#include "indicators/indicators.hpp"

namespace hftbot {

/**
 * @brief EMA Crossover Strategy
 * 
 * Implements a simple EMA crossover strategy that generates signals when
 * a fast EMA crosses above (buy) or below (sell) a slow EMA.
 */
class EmaCrossoverStrategy {
public:
    using Ptr = std::shared_ptr<EmaCrossoverStrategy>;
    
    /**
     * @brief Construct a new Ema Crossover Strategy
     * 
     * @param fast_period Period for the fast EMA
     * @param slow_period Period for the slow EMA
     */
    EmaCrossoverStrategy(int fast_period, int slow_period);
    
    /**
     * @brief Process a new price tick
     * 
     * @param price The latest price
     * @param timestamp Timestamp of the price update
     * @return int 1 for buy signal, -1 for sell signal, 0 for no signal
     */
    int on_tick(Price price, Timestamp timestamp);
    
    /**
     * @brief Check if the strategy is ready (both EMAs have enough data)
     */
    bool is_ready() const;
    
    /**
     * @brief Reset the strategy (clear all indicators)
     */
    void reset();

private:
    const int fast_period_;
    const int slow_period_;
    
    EMA fast_ema_;
    EMA slow_ema_;
    
    double last_fast_ = 0.0;
    double last_slow_ = 0.0;
    
    std::shared_ptr<spdlog::logger> logger_;
};

} // namespace hftbot
