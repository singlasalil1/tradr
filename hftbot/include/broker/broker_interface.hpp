#pragma once

#include <string>
#include <vector>
#include <memory>
#include <map>
#include <functional>

namespace hftbot {

// Forward declarations
struct HistoricalData;
struct OrderRequest;
struct OrderResponse;
struct BrokerConfig;

/**
 * @brief Interface for broker operations
 */
class IBroker {
public:
    virtual ~IBroker() = default;

    /**
     * @brief Get historical data for a given instrument and time range
     * @param instrument_token The instrument identifier
     * @param from_date Start date in format YYYY-MM-DD
     * @param to_date End date in format YYYY-MM-DD
     * @param interval Data interval (minute, day, etc.)
     * @return HistoricalData containing OHLCV data
     */
    virtual HistoricalData get_historical_data(
        const std::string& instrument_token,
        const std::string& from_date,
        const std::string& to_date,
        const std::string& interval = "minute") = 0;

    /**
     * @brief Place a new order
     * @param order Details of the order to place
     * @return OrderResponse with order details and status
     */
    virtual OrderResponse place_order(const OrderRequest& order) = 0;

    /**
     * @brief Modify an existing order
     * @param order_id The ID of the order to modify
     * @param modified_order New order details
     * @return OrderResponse with updated order details
     */
    virtual OrderResponse modify_order(
        const std::string& order_id,
        const OrderRequest& modified_order) = 0;

    /**
     * @brief Cancel an existing order
     * @param order_id The ID of the order to cancel
     * @return true if cancellation was successful, false otherwise
     */
    virtual bool cancel_order(const std::string& order_id) = 0;
};

/**
 * @brief Factory class for creating broker instances
 */
class BrokerFactory {
public:
    /**
     * @brief Create a broker instance from configuration
     * @param config Broker configuration
     * @return Shared pointer to IBroker instance
     */
    static std::shared_ptr<IBroker> create_broker(const BrokerConfig& config);
    
    /**
     * @brief Create a broker instance of the specified type (legacy method)
     * @param broker_type Type of broker (e.g., "kite")
     * @param api_key API key for authentication
     * @param access_token Access token for authentication
     * @return Shared pointer to IBroker instance
     */
    static std::shared_ptr<IBroker> create_broker(
        const std::string& broker_type,
        const std::string& api_key,
        const std::string& access_token);

    /**
     * @brief Register a broker type with its creation function
     * @param broker_type Type name of the broker
     * @param creator Function that creates a broker instance from config
     * @return true if registration was successful
     */
    static bool register_broker(
        const std::string& broker_type,
        std::function<std::shared_ptr<IBroker>(const BrokerConfig&)> creator);

private:
    // Map of broker types to their creation functions
    static std::map<std::string, std::function<std::shared_ptr<IBroker>(const BrokerConfig&)>> creators_;
    
    // Legacy creators for backward compatibility
    static std::map<std::string, std::function<std::shared_ptr<IBroker>(const std::string&, const std::string&)>> legacy_creators_;
};

} // namespace hftbot
