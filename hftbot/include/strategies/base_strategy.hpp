#pragma once

#include "strategies/strategy_config.hpp"
#include "indicators/indicators.hpp"
#include <memory>
#include <map>
#include <string>
#include <spdlog/spdlog.h>

namespace hftbot {

class BaseStrategy {
public:
    using Ptr = std::shared_ptr<BaseStrategy>;
    
    BaseStrategy(const std::shared_ptr<StrategyConfig>& config);
    virtual ~BaseStrategy() = default;
    
    // Initialize the strategy with configuration
    virtual void initialize();
    
    // Process a new market data update
    virtual void on_tick(const std::string& symbol, double price, uint64_t timestamp);
    
    // Check if the strategy is ready (all indicators have enough data)
    virtual bool is_ready() const;
    
    // Get the current signal for a symbol (-1 = sell, 0 = hold, 1 = buy)
    virtual int get_signal(const std::string& symbol) const;
    
    // Get the configured quantity for a symbol
    virtual int get_quantity(const std::string& symbol) const;
    
    // Reset the strategy state
    virtual void reset();
    
protected:
    // Indicator management
    virtual void initialize_indicators();
    virtual void update_indicators(const std::string& symbol, double price, uint64_t timestamp);
    
    // Signal generation
    virtual bool check_entry_conditions(const std::string& symbol) const;
    virtual bool check_exit_conditions(const std::string& symbol) const;
    
    // Configuration
    std::shared_ptr<StrategyConfig> config_;
    
    // Per-symbol data
    struct SymbolData {
        std::map<std::string, std::shared_ptr<Indicator>> indicators;
        double last_price = 0.0;
        int position = 0;  // -1 = short, 0 = flat, 1 = long
    };
    
    std::map<std::string, SymbolData> symbol_data_;
    
    // Logger
    std::shared_ptr<spdlog::logger> logger_;
};

// Factory function to create strategies from config
std::shared_ptr<BaseStrategy> create_strategy(const std::shared_ptr<StrategyConfig>& config);

} // namespace hftbot
