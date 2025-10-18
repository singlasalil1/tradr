#pragma once

#include <vector>
#include <deque>
#include <memory>
#include <string>
#include <map>
#include <cstdint>
#include <chrono>

namespace hftbot {

// Type aliases for indicators
using Price = double;
using Timestamp = uint64_t;

// Base class for all indicators
class Indicator {
public:
    using Ptr = std::shared_ptr<Indicator>;
    
    Indicator(const std::string& name) : name_(name) {}
    virtual ~Indicator() = default;
    
    // Update indicator with new price data
    virtual void update(Price price, Timestamp timestamp) = 0;
    
    // Get current indicator value
    virtual double value() const = 0;
    
    // Check if indicator has enough data
    virtual bool is_ready() const = 0;
    
    // Reset indicator state
    virtual void reset() = 0;
    
    // Get indicator name
    const std::string& name() const { return name_; }
    
    // Get last update timestamp
    Timestamp last_update() const { return last_update_; }

protected:
    std::string name_;
    Timestamp last_update_;
};

// Moving Average (base class for all MA types)
class MovingAverage : public Indicator {
public:
    MovingAverage(const std::string& name, int period) 
        : Indicator(name), period_(period) {}
        
    bool is_ready() const override { return prices_.size() >= period_; }
    void reset() override { prices_.clear(); }
    
protected:
    int period_;
    std::deque<Price> prices_;
};

// Simple Moving Average (SMA)
class SMA : public MovingAverage {
public:
    SMA(int period) : MovingAverage("SMA" + std::to_string(period), period) {}
    
    void update(Price price, Timestamp timestamp) override;
    double value() const override;
    
private:
    double sum_ = 0.0;
};

// Exponential Moving Average (EMA)
class EMA : public MovingAverage {
public:
    EMA(int period) : MovingAverage("EMA" + std::to_string(period), period) {}
    
    void update(Price price, Timestamp timestamp) override;
    double value() const override { return current_ema_; }
    
private:
    double current_ema_ = 0.0;
    double multiplier_ = 0.0;
    bool first_update_ = true;
};

// Relative Strength Index (RSI)
class RSI : public Indicator {
public:
    RSI(int period) : Indicator("RSI" + std::to_string(period)), period_(period) {}
    
    void update(Price price, Timestamp timestamp) override;
    double value() const override { return current_rsi_; }
    bool is_ready() const override { return gains_.size() >= period_; }
    void reset() override;
    
private:
    int period_;
    double current_rsi_ = 50.0; // Default to neutral
    double prev_price_ = 0.0;
    bool first_update_ = true;
    std::deque<double> gains_;
    std::deque<double> losses_;
    double avg_gain_ = 0.0;
    double avg_loss_ = 0.0;
};

// Factory for creating indicators
class IndicatorFactory {
public:
    using IndicatorCreator = std::function<Indicator::Ptr()>;
    
    static IndicatorFactory& instance();
    
    // Register indicator creator function
    void register_creator(const std::string& name, IndicatorCreator creator);
    
    // Create indicator by name and parameters
    Indicator::Ptr create(const std::string& name, const std::map<std::string, double>& params);
    
    // Create indicator from configuration
    Indicator::Ptr from_config(const std::string& config);
    
private:
    std::map<std::string, IndicatorCreator> creators_;
};

} // namespace hftbot
