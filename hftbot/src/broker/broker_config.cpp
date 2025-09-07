#include "broker/broker_config.hpp"
#include "broker/types.hpp"
#include <stdexcept>
#include <sstream>
#include <chrono>
#include <iomanip>

namespace hftbot {

BrokerConfig BrokerConfig::fromYaml(const YAML::Node& node) {
    BrokerConfig config;
    
    if (!node || !node.IsMap()) {
        throw std::invalid_argument("Invalid broker configuration node");
    }
    
    // Required fields
    config.broker_type = node["type"].as<std::string>();
    config.trading_mode = parseTradingMode(node["trading_mode"].as<std::string>());
    
    // Optional fields with defaults
    config.api_key = node["api_key"].as<std::string>("");
    config.access_token = node["access_token"].as<std::string>("");
    config.secret_key = node["secret_key"].as<std::string>("");
    config.user_id = node["user_id"].as<std::string>("");
    
    // Paper trading settings
    if (node["initial_capital"]) {
        config.initial_capital = node["initial_capital"].as<double>();
    }
    
    // Backtesting settings
    if (node["backtest_start_date"]) {
        config.backtest_start_date = node["backtest_start_date"].as<std::string>();
    }
    if (node["backtest_end_date"]) {
        config.backtest_end_date = node["backtest_end_date"].as<std::string>();
    }
    
    // Live trading settings
    if (node["enable_real_orders"]) {
        config.enable_real_orders = node["enable_real_orders"].as<bool>();
    }
    if (node["max_daily_loss"]) {
        config.max_daily_loss = node["max_daily_loss"].as<double>();
    }
    if (node["max_position_size"]) {
        config.max_position_size = node["max_position_size"].as<double>();
    }
    
    return config;
}

YAML::Node BrokerConfig::toYaml() const {
    YAML::Node node;
    
    node["type"] = broker_type;
    node["trading_mode"] = tradingModeString();
    node["api_key"] = api_key;
    node["access_token"] = access_token;
    node["secret_key"] = secret_key;
    node["user_id"] = user_id;
    
    node["initial_capital"] = initial_capital;
    node["backtest_start_date"] = backtest_start_date;
    node["backtest_end_date"] = backtest_end_date;
    
    node["enable_real_orders"] = enable_real_orders;
    node["max_daily_loss"] = max_daily_loss;
    node["max_position_size"] = max_position_size;
    
    return node;
}

// PaperBroker implementation
PaperBroker::PaperBroker(const BrokerConfig& config)
    : config_(config), initial_capital_(config.initial_capital), current_balance_(config.initial_capital) {
}

std::string PaperBroker::generate_order_id() {
    return "PAPER_" + std::to_string(next_order_id_++);
}

HistoricalData PaperBroker::get_historical_data(
    const std::string& instrument_token,
    const std::string& from_date,
    const std::string& to_date,
    const std::string& interval) {
    
    // For paper trading, we might return mock data or fetch from a free API
    // This is a placeholder implementation
    HistoricalData data;
    data.instrument_token = instrument_token;
    data.interval = interval;
    
    // Generate some mock OHLCV data
    auto now = std::chrono::system_clock::now();
    double base_price = 100.0;
    
    for (int i = 0; i < 100; ++i) {
        Candle candle;
        candle.timestamp = now - std::chrono::hours(100 - i);
        candle.open = base_price + (rand() % 10 - 5);
        candle.high = candle.open + (rand() % 5);
        candle.low = candle.open - (rand() % 5);
        candle.close = candle.low + (rand() % (int)(candle.high - candle.low + 1));
        candle.volume = 1000 + (rand() % 5000);
        data.candles.push_back(candle);
        base_price = candle.close;
    }
    
    return data;
}

OrderResponse PaperBroker::place_order(const OrderRequest& order) {
    OrderResponse response;
    response.order_id = generate_order_id();
    response.exchange_order_id = response.order_id;
    response.status = "COMPLETE"; // Assume immediate fill for paper trading
    response.status_message = "Order completed (Paper Trading)";
    
    auto now = std::chrono::system_clock::now();
    auto now_t = std::chrono::system_clock::to_time_t(now);
    std::stringstream ss;
    ss << std::put_time(std::gmtime(&now_t), "%Y-%m-%d %H:%M:%S");
    response.order_timestamp = ss.str();
    
    // For paper trading, assume the order is filled at the requested price
    response.average_price = order.price > 0 ? order.price : 100.0; // Use a default price if market order
    response.filled_quantity = order.quantity;
    response.pending_quantity = 0;
    
    // Update paper trading balance (simplified)
    double trade_value = response.average_price * response.filled_quantity;
    if (order.transaction_type == "SELL") {
        current_balance_ += trade_value;
    } else {
        current_balance_ -= trade_value;
    }
    
    orders_[response.order_id] = response;
    return response;
}

OrderResponse PaperBroker::modify_order(const std::string& order_id, const OrderRequest& modified_order) {
    auto it = orders_.find(order_id);
    if (it == orders_.end()) {
        throw std::runtime_error("Order not found: " + order_id);
    }
    
    // For simplicity, cancel old order and place new one
    OrderResponse response = it->second;
    response.status = "MODIFIED";
    response.status_message = "Order modified (Paper Trading)";
    
    orders_[order_id] = response;
    return response;
}

bool PaperBroker::cancel_order(const std::string& order_id) {
    auto it = orders_.find(order_id);
    if (it == orders_.end()) {
        return false;
    }
    
    it->second.status = "CANCELLED";
    it->second.status_message = "Order cancelled (Paper Trading)";
    return true;
}

// BacktestBroker implementation
BacktestBroker::BacktestBroker(const BrokerConfig& config)
    : config_(config), current_time_(std::chrono::system_clock::now()) {
}

std::string BacktestBroker::generate_order_id() {
    return "BACKTEST_" + std::to_string(next_order_id_++);
}

void BacktestBroker::set_current_price(const std::string& symbol, double price) {
    current_prices_[symbol] = price;
}

HistoricalData BacktestBroker::get_historical_data(
    const std::string& instrument_token,
    const std::string& from_date,
    const std::string& to_date,
    const std::string& interval) {
    
    // For backtesting, we would typically load actual historical data
    // This is a placeholder that returns the same mock data as paper trading
    HistoricalData data;
    data.instrument_token = instrument_token;
    data.interval = interval;
    
    // In a real implementation, you would parse from_date and to_date
    // and load actual historical data from a database or API
    
    return data;
}

OrderResponse BacktestBroker::place_order(const OrderRequest& order) {
    OrderResponse response;
    response.order_id = generate_order_id();
    response.exchange_order_id = response.order_id;
    
    // Get current price for the symbol
    auto price_it = current_prices_.find(order.trading_symbol);
    double current_price = price_it != current_prices_.end() ? price_it->second : 100.0;
    
    // For backtesting, assume immediate fill at current market price
    response.status = "COMPLETE";
    response.status_message = "Order completed (Backtesting)";
    
    auto now_t = std::chrono::system_clock::to_time_t(current_time_);
    std::stringstream ss;
    ss << std::put_time(std::gmtime(&now_t), "%Y-%m-%d %H:%M:%S");
    response.order_timestamp = ss.str();
    
    response.average_price = (order.order_type == OrderType::MARKET) ? current_price : order.price;
    response.filled_quantity = order.quantity;
    response.pending_quantity = 0;
    
    orders_[response.order_id] = response;
    return response;
}

OrderResponse BacktestBroker::modify_order(const std::string& order_id, const OrderRequest& modified_order) {
    auto it = orders_.find(order_id);
    if (it == orders_.end()) {
        throw std::runtime_error("Order not found: " + order_id);
    }
    
    OrderResponse response = it->second;
    response.status = "MODIFIED";
    response.status_message = "Order modified (Backtesting)";
    
    orders_[order_id] = response;
    return response;
}

bool BacktestBroker::cancel_order(const std::string& order_id) {
    auto it = orders_.find(order_id);
    if (it == orders_.end()) {
        return false;
    }
    
    it->second.status = "CANCELLED";
    it->second.status_message = "Order cancelled (Backtesting)";
    return true;
}

} // namespace hftbot