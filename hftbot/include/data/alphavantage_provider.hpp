#pragma once

#include "data/historical_data_provider.hpp"
#include <spdlog/spdlog.h>

namespace hftbot {

/**
 * Alpha Vantage data provider
 * Docs: https://www.alphavantage.co/documentation/
 */
class AlphaVantageProvider : public IHistoricalDataProvider {
public:
    explicit AlphaVantageProvider(const std::string& api_key);

    std::vector<HistoricalBar> fetch_data(
        const std::string& symbol,
        const std::string& start_date,
        const std::string& end_date,
        const std::string& interval = "1d"
    ) override;

    std::string get_name() const override { return "AlphaVantage"; }
    bool is_available() const override { return !api_key_.empty(); }

private:
    std::string api_key_;
    std::shared_ptr<spdlog::logger> logger_;

    /**
     * Parse Alpha Vantage API response
     */
    std::vector<HistoricalBar> parse_response(const std::string& response);

    /**
     * Fetch data from Alpha Vantage API
     */
    std::string fetch_from_api(const std::string& url);

    /**
     * Convert interval to Alpha Vantage format
     */
    std::string convert_interval(const std::string& interval);
};

} // namespace hftbot
