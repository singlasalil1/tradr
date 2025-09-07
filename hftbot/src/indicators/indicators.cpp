#include "indicators/indicators.hpp"
#include <cmath>
#include <numeric>
#include <stdexcept>
#include <spdlog/spdlog.h>

namespace hftbot {

// SMA Implementation
void SMA::update(Price price, Timestamp timestamp) {
    prices_.push_back(price);
    sum_ += price;
    
    if (prices_.size() > period_) {
        sum_ -= prices_.front();
        prices_.pop_front();
    }
    
    last_update_ = timestamp;
}

double SMA::value() const {
    if (prices_.empty()) return 0.0;
    return sum_ / prices_.size();
}

// EMA Implementation
void EMA::update(Price price, Timestamp timestamp) {
    if (first_update_) {
        current_ema_ = price;
        multiplier_ = 2.0 / (period_ + 1);
        first_update_ = false;
    } else {
        current_ema_ = (price - current_ema_) * multiplier_ + current_ema_;
    }
    
    last_update_ = timestamp;
}

// RSI Implementation
void RSI::update(Price price, Timestamp timestamp) {
    if (first_update_) {
        prev_price_ = price;
        first_update_ = false;
        last_update_ = timestamp;
        return;
    }
    
    double change = price - prev_price_;
    double gain = (change > 0) ? change : 0.0;
    double loss = (change < 0) ? -change : 0.0;
    
    gains_.push_back(gain);
    losses_.push_back(loss);
    
    if (gains_.size() > period_) {
        gains_.pop_front();
        losses_.pop_front();
    }
    
    if (gains_.size() >= period_) {
        if (avg_gain_ == 0.0 && avg_loss_ == 0.0) {
            // First calculation
            avg_gain_ = std::accumulate(gains_.begin(), gains_.end(), 0.0) / period_;
            avg_loss_ = std::accumulate(losses_.begin(), losses_.end(), 0.0) / period_;
        } else {
            // Subsequent calculations using Wilder's smoothing
            avg_gain_ = (avg_gain_ * (period_ - 1) + gain) / period_;
            avg_loss_ = (avg_loss_ * (period_ - 1) + loss) / period_;
        }
        
        if (avg_loss_ < 1e-10) {
            current_rsi_ = 100.0; // Avoid division by zero
        } else {
            double rs = avg_gain_ / avg_loss_;
            current_rsi_ = 100.0 - (100.0 / (1.0 + rs));
        }
    }
    
    prev_price_ = price;
    last_update_ = timestamp;
}

void RSI::reset() {
    gains_.clear();
    losses_.clear();
    avg_gain_ = 0.0;
    avg_loss_ = 0.0;
    current_rsi_ = 50.0;
    first_update_ = true;
}

// IndicatorFactory Implementation
IndicatorFactory& IndicatorFactory::instance() {
    static IndicatorFactory instance;
    return instance;
}

void IndicatorFactory::register_creator(const std::string& name, IndicatorCreator creator) {
    creators_[name] = std::move(creator);
}

Indicator::Ptr IndicatorFactory::create(const std::string& name, 
                                      const std::map<std::string, double>& params) {
    // In a real implementation, this would parse the parameters and create the appropriate indicator
    // For now, we'll just support a few basic indicators
    
    if (name.find("SMA") == 0) {
        auto it = params.find("period");
        if (it == params.end()) {
            throw std::invalid_argument("SMA requires 'period' parameter");
        }
        return std::make_shared<SMA>(static_cast<int>(it->second));
    }
    else if (name.find("EMA") == 0) {
        auto it = params.find("period");
        if (it == params.end()) {
            throw std::invalid_argument("EMA requires 'period' parameter");
        }
        return std::make_shared<EMA>(static_cast<int>(it->second));
    }
    else if (name.find("RSI") == 0) {
        auto it = params.find("period");
        if (it == params.end()) {
            throw std::invalid_argument("RSI requires 'period' parameter");
        }
        return std::make_shared<RSI>(static_cast<int>(it->second));
    }
    
    throw std::invalid_argument("Unknown indicator: " + name);
}

Indicator::Ptr IndicatorFactory::from_config(const std::string& config) {
    // In a real implementation, this would parse a configuration string
    // and create the appropriate indicator
    throw std::runtime_error("Not implemented: from_config");
}

// Register built-in indicators
namespace {
    struct IndicatorRegistrar {
        IndicatorRegistrar() {
            auto& factory = IndicatorFactory::instance();
            
            factory.register_creator("SMA", []() { 
                return std::make_shared<SMA>(14); // Default 14-period SMA
            });
            
            factory.register_creator("EMA", []() { 
                return std::make_shared<EMA>(14); // Default 14-period EMA
            });
            
            factory.register_creator("RSI", []() { 
                return std::make_shared<RSI>(14); // Default 14-period RSI
            });
        }
    };
    
    // This will register the indicators when the library is loaded
    static IndicatorRegistrar registrar;
}

} // namespace hftbot
