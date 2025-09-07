#include "strategies/base_strategy.hpp"
#include "indicators/indicators.hpp"
#include <spdlog/spdlog.h>
#include <spdlog/sinks/stdout_color_sinks.h>
#include <chrono>

namespace hftbot {

BaseStrategy::BaseStrategy(const std::shared_ptr<StrategyConfig>& config)
    : config_(config) {
    logger_ = spdlog::get("BaseStrategy");
    if (!logger_) {
        logger_ = spdlog::stdout_color_mt("BaseStrategy");
    }
}

void BaseStrategy::initialize() {
    if (!config_) {
        throw std::runtime_error("Strategy configuration not provided");
    }
    
    logger_->info("Initializing strategy: {}", config_->name);
    initialize_indicators();
}

void BaseStrategy::on_tick(const std::string& symbol, double price, uint64_t timestamp) {
    auto& data = symbol_data_[symbol];
    data.last_price = price;
    update_indicators(symbol, price, timestamp);
}

bool BaseStrategy::is_ready() const {
    for (const auto& [symbol, data] : symbol_data_) {
        for (const auto& [id, indicator] : data.indicators) {
            if (!indicator->is_ready()) {
                return false;
            }
        }
    }
    return true;
}

int BaseStrategy::get_signal(const std::string& symbol) const {
    auto it = symbol_data_.find(symbol);
    if (it == symbol_data_.end()) {
        return 0;  // No position if symbol not found
    }
    
    const auto& data = it->second;
    
    // Check exit conditions first
    if (data.position != 0 && check_exit_conditions(symbol)) {
        return -data.position;  // Signal to close position
    }
    
    // Check entry conditions if flat
    if (data.position == 0 && check_entry_conditions(symbol)) {
        // For simplicity, we'll just return a buy signal here
        // In a real implementation, you'd check long/short conditions
        return 1;
    }
    
    return 0;  // No signal
}

int BaseStrategy::get_quantity(const std::string& symbol) const {
    // Find the instrument config
    for (const auto& inst : config_->instruments) {
        if (inst.symbol == symbol) {
            return inst.quantity > 0 ? inst.quantity : config_->settings.default_quantity;
        }
    }
    return config_->settings.default_quantity;
}

void BaseStrategy::reset() {
    for (auto& [symbol, data] : symbol_data_) {
        for (auto& [id, indicator] : data.indicators) {
            indicator->reset();
        }
        data.last_price = 0.0;
    }
}

void BaseStrategy::initialize_indicators() {
    IndicatorFactory& factory = IndicatorFactory::instance();
    
    for (const auto& inst : config_->instruments) {
        auto& data = symbol_data_[inst.symbol];
        
        // Initialize indicators for this symbol
        for (const auto& [id, ind_config] : config_->indicators) {
            try {
                auto indicator = factory.create(ind_config.type, ind_config.numeric_params);
                if (indicator) {
                    data.indicators[id] = std::move(indicator);
                    logger_->debug("Initialized indicator {} for {}", id, inst.symbol);
                }
            } catch (const std::exception& e) {
                logger_->error("Failed to initialize indicator {}: {}", id, e.what());
            }
        }
    }
}

void BaseStrategy::update_indicators(const std::string& symbol, double price, uint64_t timestamp) {
    auto it = symbol_data_.find(symbol);
    if (it == symbol_data_.end()) {
        return;
    }
    
    auto& data = it->second;
    
    // Update all indicators for this symbol
    auto timepoint = std::chrono::system_clock::time_point{std::chrono::milliseconds{timestamp}};
    for (auto& [id, indicator] : data.indicators) {
        indicator->update(price, timepoint);
    }
}

bool BaseStrategy::check_entry_conditions(const std::string& symbol) const {
    auto it = symbol_data_.find(symbol);
    if (it == symbol_data_.end()) {
        return false;
    }
    
    // Collect indicator values
    std::map<std::string, double> indicator_values;
    for (const auto& [id, indicator] : it->second.indicators) {
        if (indicator->is_ready()) {
            indicator_values[id] = indicator->value();
        }
    }
    
    // Check entry rule
    return config_->entry_rule.evaluate(indicator_values);
}

bool BaseStrategy::check_exit_conditions(const std::string& symbol) const {
    auto it = symbol_data_.find(symbol);
    if (it == symbol_data_.end()) {
        return false;
    }
    
    // Collect indicator values
    std::map<std::string, double> indicator_values;
    for (const auto& [id, indicator] : it->second.indicators) {
        if (indicator->is_ready()) {
            indicator_values[id] = indicator->value();
        }
    }
    
    // Check exit rule
    return config_->exit_rule.evaluate(indicator_values);
}

// Factory function
std::shared_ptr<BaseStrategy> create_strategy(const std::shared_ptr<StrategyConfig>& config) {
    // For now, we only have one strategy type
    // In the future, this could create different strategy types based on config
    auto strategy = std::make_shared<BaseStrategy>(config);
    strategy->initialize();
    return strategy;
}

} // namespace hftbot
