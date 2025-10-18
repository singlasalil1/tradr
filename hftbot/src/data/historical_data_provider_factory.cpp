#include "data/historical_data_provider.hpp"
#include "data/mock_data_provider.hpp"
#include "data/alphavantage_provider.hpp"
#include <stdexcept>
#include <algorithm>

namespace hftbot {

std::unique_ptr<IHistoricalDataProvider> HistoricalDataProviderFactory::create(
    DataProviderType type,
    const std::map<std::string, std::string>& config
) {
    switch (type) {
        case DataProviderType::MOCK:
            return std::make_unique<MockDataProvider>();

        case DataProviderType::ALPHA_VANTAGE: {
            auto it = config.find("api_key");
            if (it == config.end()) {
                throw std::runtime_error("Alpha Vantage provider requires 'api_key' in config");
            }
            return std::make_unique<AlphaVantageProvider>(it->second);
        }

        case DataProviderType::YFINANCE:
            // TODO: Implement YFinance provider
            throw std::runtime_error("YFinance provider not yet implemented");

        case DataProviderType::POLYGON:
            // TODO: Implement Polygon provider
            throw std::runtime_error("Polygon provider not yet implemented");

        case DataProviderType::KITE:
            // TODO: Implement Kite provider
            throw std::runtime_error("Kite provider not yet implemented");

        default:
            throw std::runtime_error("Unknown data provider type");
    }
}

std::unique_ptr<IHistoricalDataProvider> HistoricalDataProviderFactory::create_from_string(
    const std::string& provider_name,
    const std::map<std::string, std::string>& config
) {
    std::string name_lower = provider_name;
    std::transform(name_lower.begin(), name_lower.end(), name_lower.begin(), ::tolower);

    if (name_lower == "mock") {
        return create(DataProviderType::MOCK, config);
    } else if (name_lower == "alphavantage" || name_lower == "alpha_vantage") {
        return create(DataProviderType::ALPHA_VANTAGE, config);
    } else if (name_lower == "yfinance") {
        return create(DataProviderType::YFINANCE, config);
    } else if (name_lower == "polygon") {
        return create(DataProviderType::POLYGON, config);
    } else if (name_lower == "kite") {
        return create(DataProviderType::KITE, config);
    } else {
        throw std::runtime_error("Unknown data provider: " + provider_name);
    }
}

} // namespace hftbot
