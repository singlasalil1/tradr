#pragma once

#include <string>
#include <vector>
#include <memory>
#include <map>

namespace hftbot {

// OHLCV data structure
struct HistoricalBar {
    std::string timestamp;
    double open;
    double high;
    double low;
    double close;
    int64_t volume;
};

// Abstract interface for historical data providers
class IHistoricalDataProvider {
public:
    virtual ~IHistoricalDataProvider() = default;

    /**
     * Fetch historical data for a symbol
     * @param symbol Stock symbol (e.g., "AAPL", "RELIANCE.NS")
     * @param start_date Start date in YYYY-MM-DD format
     * @param end_date End date in YYYY-MM-DD format
     * @param interval Interval (e.g., "1d" for daily, "1h" for hourly)
     * @return Vector of historical bars
     */
    virtual std::vector<HistoricalBar> fetch_data(
        const std::string& symbol,
        const std::string& start_date,
        const std::string& end_date,
        const std::string& interval = "1d"
    ) = 0;

    /**
     * Get provider name
     */
    virtual std::string get_name() const = 0;

    /**
     * Check if provider is available (has API key, etc.)
     */
    virtual bool is_available() const = 0;
};

// Provider type enum
enum class DataProviderType {
    MOCK,
    ALPHA_VANTAGE,
    YFINANCE,
    POLYGON,
    KITE
};

// Factory for creating data providers
class HistoricalDataProviderFactory {
public:
    /**
     * Create a data provider of specified type
     * @param type Provider type
     * @param config Configuration parameters (e.g., API keys)
     * @return Unique pointer to provider instance
     */
    static std::unique_ptr<IHistoricalDataProvider> create(
        DataProviderType type,
        const std::map<std::string, std::string>& config = {}
    );

    /**
     * Create provider from string name
     */
    static std::unique_ptr<IHistoricalDataProvider> create_from_string(
        const std::string& provider_name,
        const std::map<std::string, std::string>& config = {}
    );
};

} // namespace hftbot
