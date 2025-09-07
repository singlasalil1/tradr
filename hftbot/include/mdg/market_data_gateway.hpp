#pragma once

#include <memory>
#include <string>
#include <vector>
#include <functional>
#include <map>
#include "common/types.hpp"

namespace hftbot {

class MarketDataGateway {
public:
    using TickCallback = std::function<void(const Tick&)>;
    using OrderBookCallback = std::function<void(const OrderBook&)>;

    MarketDataGateway();
    virtual ~MarketDataGateway() = default;

    // Connect to the market data source
    virtual bool connect() = 0;
    virtual void disconnect() = 0;

    // Subscribe to market data
    virtual void subscribe_to_ticks(const std::vector<Symbol>& symbols) = 0;
    virtual void subscribe_to_order_book(const std::vector<Symbol>& symbols) = 0;

    // Register callbacks
    void register_tick_callback(TickCallback callback);
    void register_order_book_callback(OrderBookCallback callback);

    // Utility functions
    virtual std::vector<Symbol> get_available_symbols() const = 0;
    virtual bool is_connected() const = 0;

protected:
    void on_tick_received(const Tick& tick);
    void on_order_book_updated(const OrderBook& order_book);

private:
    std::vector<TickCallback> tick_callbacks_;
    std::vector<OrderBookCallback> order_book_callbacks_;
};

// Factory function for creating market data gateways
std::unique_ptr<MarketDataGateway> create_market_data_gateway(const std::string& config_file);

} // namespace hftbot
