#pragma once

#include <string>
#include <memory>
#include <map>
#include <yaml-cpp/yaml.h>
#include "broker_interface.hpp"
#include "types.hpp"

namespace hftbot {

/**
 * @brief Trading mode enumeration
 */
enum class TradingMode {
    PAPER,      // Paper trading (simulated)
    BACKTEST,   // Historical backtesting
    LIVE        // Live trading with real money
};

/**
 * @brief Broker configuration structure
 */
struct BrokerConfig {
    std::string broker_type;        // "kite", "paper", etc.
    std::string api_key;
    std::string access_token;
    std::string secret_key;         // For some brokers
    std::string user_id;            // For some brokers
    TradingMode trading_mode;
    
    // Paper trading specific settings
    double initial_capital = 100000.0;  // Starting capital for paper trading
    
    // Backtesting specific settings
    std::string backtest_start_date;
    std::string backtest_end_date;
    
    // Live trading specific settings
    bool enable_real_orders = false;    // Safety flag for live trading
    double max_daily_loss = 5000.0;     // Maximum daily loss limit
    double max_position_size = 10000.0; // Maximum position size
    
    static BrokerConfig fromYaml(const YAML::Node& node);
    YAML::Node toYaml() const;
    
    // Helper methods
    bool isLiveTrading() const { return trading_mode == TradingMode::LIVE; }
    bool isPaperTrading() const { return trading_mode == TradingMode::PAPER; }
    bool isBacktesting() const { return trading_mode == TradingMode::BACKTEST; }
    
    std::string tradingModeString() const {
        switch (trading_mode) {
            case TradingMode::PAPER: return "paper";
            case TradingMode::BACKTEST: return "backtest";
            case TradingMode::LIVE: return "live";
            default: return "unknown";
        }
    }
    
    static TradingMode parseTradingMode(const std::string& mode_str) {
        if (mode_str == "paper") return TradingMode::PAPER;
        if (mode_str == "backtest") return TradingMode::BACKTEST;
        if (mode_str == "live") return TradingMode::LIVE;
        throw std::invalid_argument("Invalid trading mode: " + mode_str);
    }
};

/**
 * @brief Paper trading broker implementation
 */
class PaperBroker : public IBroker {
public:
    PaperBroker(const BrokerConfig& config);
    ~PaperBroker() override = default;

    // IBroker interface implementation
    HistoricalData get_historical_data(
        const std::string& instrument_token,
        const std::string& from_date,
        const std::string& to_date,
        const std::string& interval = "minute") override;

    OrderResponse place_order(const OrderRequest& order) override;
    OrderResponse modify_order(const std::string& order_id, const OrderRequest& modified_order) override;
    bool cancel_order(const std::string& order_id) override;
    
    // Paper trading specific methods
    double get_current_balance() const { return current_balance_; }
    double get_initial_capital() const { return initial_capital_; }
    double get_pnl() const { return current_balance_ - initial_capital_; }
    
private:
    BrokerConfig config_;
    double initial_capital_;
    double current_balance_;
    std::map<std::string, OrderResponse> orders_;
    uint64_t next_order_id_ = 1;
    
    std::string generate_order_id();
};

/**
 * @brief Backtesting broker implementation
 */
class BacktestBroker : public IBroker {
public:
    BacktestBroker(const BrokerConfig& config);
    ~BacktestBroker() override = default;

    // IBroker interface implementation
    HistoricalData get_historical_data(
        const std::string& instrument_token,
        const std::string& from_date,
        const std::string& to_date,
        const std::string& interval = "minute") override;

    OrderResponse place_order(const OrderRequest& order) override;
    OrderResponse modify_order(const std::string& order_id, const OrderRequest& modified_order) override;
    bool cancel_order(const std::string& order_id) override;
    
    // Backtesting specific methods
    void set_current_time(const std::chrono::system_clock::time_point& time) { current_time_ = time; }
    void set_current_price(const std::string& symbol, double price);
    
private:
    BrokerConfig config_;
    std::chrono::system_clock::time_point current_time_;
    std::map<std::string, double> current_prices_;
    std::map<std::string, OrderResponse> orders_;
    uint64_t next_order_id_ = 1;
    
    std::string generate_order_id();
};

} // namespace hftbot