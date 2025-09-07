#pragma once

#include "broker_interface.hpp"
#include "websocket_client.hpp"
#include <string>
#include <memory>
#include <unordered_map>
#include <functional>
#include <curl/curl.h>

namespace hftbot {

/**
 * @brief Implementation of IBroker for Kite Connect API
 */
class KiteBroker : public IBroker {
public:
    /**
     * @brief Constructor
     * @param api_key Kite Connect API key
     * @param access_token Access token for authentication
     */
    KiteBroker(const std::string& api_key, const std::string& access_token);
    
    ~KiteBroker() override;

    // IBroker interface implementation
    HistoricalData get_historical_data(
        const std::string& instrument_token,
        const std::string& from_date,
        const std::string& to_date,
        const std::string& interval = "minute") override;

    OrderResponse place_order(const OrderRequest& order) override;
    OrderResponse modify_order(const std::string& order_id, const OrderRequest& modified_order) override;
    bool cancel_order(const std::string& order_id) override;

    /**
     * @brief Subscribe to real-time market data for the given instrument tokens
     * @param tokens List of instrument tokens to subscribe to
     * @param on_tick Callback function for tick data
     */
    void subscribe_realtime(
        const std::vector<uint32_t>& tokens,
        std::function<void(const std::string&)> on_tick);

    /**
     * @brief Unsubscribe from real-time market data
     * @param tokens List of instrument tokens to unsubscribe from
     */
    void unsubscribe_realtime(const std::vector<uint32_t>& tokens);

    /**
     * @brief Set the mode for real-time data (full, quote, ltp)
     * @param mode The mode to set
     */
    void set_realtime_mode(const std::string& mode);

    /**
     * @brief Check if WebSocket is connected
     * @return true if connected, false otherwise
     */
    bool is_realtime_connected() const;

private:
    /**
     * @brief Make an authenticated HTTP GET request to Kite Connect API
     */
    json http_get(const std::string& endpoint, const std::map<std::string, std::string>& params = {});
    
    /**
     * @brief Make an authenticated HTTP POST request to Kite Connect API
     */
    json http_post(const std::string& endpoint, const json& payload);
    
    /**
     * @brief Make an authenticated HTTP PUT request to Kite Connect API
     */
    json http_put(const std::string& endpoint, const json& payload);
    
    /**
     * @brief Make an authenticated HTTP DELETE request to Kite Connect API
     */
    bool http_delete(const std::string& endpoint, const json& payload = {});
    
    /**
     * @brief Initialize CURL with common options
     */
    CURL* init_curl(const std::string& url);
    
    /**
     * @brief Add authentication headers to CURL handle
     */
    void add_auth_headers(CURL* curl);
    
    const std::string api_key_;
    const std::string access_token_;
    const std::string base_url_ = "https://api.kite.trade";
    const std::string ws_url_ = "wss://ws.kite.trade/"  // Kite Connect WebSocket URL
    
    // CURL handle for reuse
    CURL* curl_ = nullptr;
    
    // WebSocket client for real-time data
    std::unique_ptr<WebSocketClientWrapper> ws_client_;
    std::mutex ws_mutex_;
    
    // Callbacks
    std::function<void(const std::string&)> tick_callback_;
    
    // WebSocket thread
    std::thread ws_thread_;
};

} // namespace hftbot
