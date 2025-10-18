#include "data/mock_data_provider.hpp"
#include <ctime>
#include <sstream>
#include <iomanip>

namespace hftbot {

std::vector<HistoricalBar> MockDataProvider::fetch_data(
    const std::string& symbol,
    const std::string& start_date,
    const std::string& end_date,
    const std::string& interval
) {
    std::vector<HistoricalBar> data;

    // Generate approximately 1 year of daily data (252 trading days)
    int num_bars = 252;
    if (interval == "1h" || interval == "60min") {
        num_bars = 252 * 6; // ~6 hours per day
    } else if (interval == "5min") {
        num_bars = 252 * 78; // ~78 5-min bars per day
    }

    double base_price = 100.0;
    std::uniform_real_distribution<double> change_dist(-2.0, 2.0);
    std::uniform_int_distribution<int> volume_dist(100000, 500000);

    for (int i = 0; i < num_bars; ++i) {
        HistoricalBar bar;

        // Simple timestamp generation
        bar.timestamp = start_date + "T" + std::to_string(i * 10000);

        // Random walk with some volatility
        double change = change_dist(rng_);
        base_price += change;

        // Keep price positive and reasonable
        if (base_price < 10.0) base_price = 10.0;
        if (base_price > 1000.0) base_price = 1000.0;

        bar.open = base_price;
        bar.high = base_price + std::abs(change) * 0.8;
        bar.low = base_price - std::abs(change) * 0.8;
        bar.close = base_price + change_dist(rng_) * 0.3;
        bar.volume = volume_dist(rng_);

        data.push_back(bar);
    }

    return data;
}

} // namespace hftbot
