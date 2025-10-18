#pragma once

#include "data/historical_data_provider.hpp"
#include <random>

namespace hftbot {

/**
 * Mock data provider - generates random walk data for testing
 */
class MockDataProvider : public IHistoricalDataProvider {
public:
    MockDataProvider() = default;

    std::vector<HistoricalBar> fetch_data(
        const std::string& symbol,
        const std::string& start_date,
        const std::string& end_date,
        const std::string& interval = "1d"
    ) override;

    std::string get_name() const override { return "MockDataProvider"; }
    bool is_available() const override { return true; }

private:
    std::mt19937 rng_{std::random_device{}()};
};

} // namespace hftbot
