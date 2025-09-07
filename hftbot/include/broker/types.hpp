#pragma once

#include <string>
#include <vector>
#include <chrono>
#include <nlohmann/json.hpp>

namespace hftbot {

// Using alias for JSON
using json = nlohmann::json;

/**
 * @brief Structure representing OHLCV data point
 */
struct Candle {
    std::chrono::system_clock::time_point timestamp;
    double open;
    double high;
    double low;
    double close;
    double volume;
};

/**
 * @brief Structure containing historical market data
 */
struct HistoricalData {
    std::string instrument_token;
    std::string interval;
    std::vector<Candle> candles;
    
    // Convert to JSON
    json to_json() const;
    
    // Create from JSON
    static HistoricalData from_json(const json& j);
};

/**
 * @brief Enum for order types
 */
enum class OrderType {
    MARKET,
    LIMIT,
    SL,
    SL_MARKET
};

/**
 * @brief Enum for product types
 */
enum class ProductType {
    INTRADAY,
    DELIVERY,
    MARGIN
};

/**
 * @brief Enum for order validity
 */
enum class Validity {
    DAY,
    IOC,
    TTL
};

/**
 * @brief Structure for order request
 */
struct OrderRequest {
    std::string trading_symbol;
    std::string exchange;
    std::string transaction_type; // BUY or SELL
    int quantity;
    OrderType order_type;
    ProductType product;
    Validity validity = Validity::DAY;
    double price = 0.0;
    double trigger_price = 0.0;
    double stoploss = 0.0;
    double squareoff = 0.0;
    double trailing_stoploss = 0.0;
    std::string tag;
    
    // Convert to JSON for API request
    json to_json() const;
};

/**
 * @brief Structure for order response
 */
struct OrderResponse {
    std::string order_id;
    std::string exchange_order_id;
    std::string status;
    std::string status_message;
    std::string order_timestamp;
    double average_price;
    int filled_quantity;
    int pending_quantity;
    
    // Convert from JSON
    static OrderResponse from_json(const json& j);
};

} // namespace hftbot
