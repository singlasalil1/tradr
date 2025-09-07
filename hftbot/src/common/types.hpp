#pragma once

#include <cstdint>
#include <string>
#include <chrono>
#include <memory>

namespace hftbot {

using Timestamp = std::chrono::system_clock::time_point;
using Price = double;
using Quantity = uint64_t;
using OrderId = uint64_t;
using Symbol = std::string;

// Market data types
struct Tick {
    Timestamp timestamp;
    Symbol symbol;
    Price last_price;
    Quantity last_quantity;
    Price bid_price;
    Quantity bid_quantity;
    Price ask_price;
    Quantity ask_quantity;
};

// Order types
enum class OrderSide { BUY, SELL };

enum class OrderType {
    MARKET,
    LIMIT,
    STOP_LOSS,
    STOP_LOSS_LIMIT,
    TAKE_PROFIT,
    TAKE_PROFIT_LIMIT
};

enum class OrderStatus {
    NEW,
    PARTIALLY_FILLED,
    FILLED,
    CANCELED,
    REJECTED,
    EXPIRED
};

struct Order {
    OrderId order_id;
    Symbol symbol;
    OrderSide side;
    OrderType type;
    OrderStatus status;
    Price price;
    Quantity quantity;
    Quantity filled_quantity;
    Timestamp created_at;
    std::string client_order_id;
};

// Position information
struct Position {
    Symbol symbol;
    Quantity quantity;
    Price avg_price;
    Price current_price;
    double unrealized_pnl;
};

// Market depth
struct OrderBookLevel {
    Price price;
    Quantity quantity;
};

struct OrderBook {
    Symbol symbol;
    std::vector<OrderBookLevel> bids;
    std::vector<OrderBookLevel> asks;
    Timestamp timestamp;
};

// Strategy signals
enum class Signal {
    NONE,
    BUY,
    SELL,
    CLOSE_POSITION,
    HOLD
};

} // namespace hftbot
