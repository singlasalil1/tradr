#include "mdg/market_data_gateway.hpp"
#include <spdlog/spdlog.h>

namespace hftbot {

MarketDataGateway::MarketDataGateway() {
    spdlog::info("MarketDataGateway initialized");
}

void MarketDataGateway::register_tick_callback(TickCallback callback) {
    tick_callbacks_.push_back(std::move(callback));
}

void MarketDataGateway::register_order_book_callback(OrderBookCallback callback) {
    order_book_callbacks_.push_back(std::move(callback));
}

void MarketDataGateway::on_tick_received(const Tick& tick) {
    for (const auto& callback : tick_callbacks_) {
        try {
            callback(tick);
        } catch (const std::exception& e) {
            spdlog::error("Error in tick callback: {}", e.what());
        }
    }
}

void MarketDataGateway::on_order_book_updated(const OrderBook& order_book) {
    for (const auto& callback : order_book_callbacks_) {
        try {
            callback(order_book);
        } catch (const std::exception& e) {
            spdlog::error("Error in order book callback: {}", e.what());
        }
    }
}

// Factory function implementation
std::unique_ptr<MarketDataGateway> create_market_data_gateway(const std::string& config_file) {
    // In a real implementation, this would parse the config file
    // and return the appropriate implementation (e.g., CSV, WebSocket, etc.)
    throw std::runtime_error("Not implemented: create_market_data_gateway");
}

} // namespace hftbot
