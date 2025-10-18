#include "data/alphavantage_provider.hpp"
#include <nlohmann/json.hpp>
#include <curl/curl.h>
#include <spdlog/sinks/stdout_color_sinks.h>
#include <sstream>
#include <stdexcept>
#include <algorithm>

using json = nlohmann::json;

namespace hftbot {

// Callback for curl to write response data
static size_t WriteCallback(void* contents, size_t size, size_t nmemb, void* userp) {
    ((std::string*)userp)->append((char*)contents, size * nmemb);
    return size * nmemb;
}

AlphaVantageProvider::AlphaVantageProvider(const std::string& api_key)
    : api_key_(api_key) {
    logger_ = spdlog::get("AlphaVantage");
    if (!logger_) {
        logger_ = spdlog::stdout_color_mt("AlphaVantage");
    }

    if (api_key_.empty()) {
        logger_->warn("No API key provided for Alpha Vantage");
    }
}

std::string AlphaVantageProvider::convert_interval(const std::string& interval) {
    // Map common interval formats to Alpha Vantage format
    if (interval == "1d" || interval == "daily") return "TIME_SERIES_DAILY";
    if (interval == "1h" || interval == "60min") return "TIME_SERIES_INTRADAY";
    if (interval == "5min") return "TIME_SERIES_INTRADAY";
    return "TIME_SERIES_DAILY";
}

std::string AlphaVantageProvider::fetch_from_api(const std::string& url) {
    CURL* curl;
    CURLcode res;
    std::string response;

    curl = curl_easy_init();
    if (!curl) {
        throw std::runtime_error("Failed to initialize CURL");
    }

    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, WriteCallback);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 30L);
    curl_easy_setopt(curl, CURLOPT_FOLLOWLOCATION, 1L);

    res = curl_easy_perform(curl);

    if (res != CURLE_OK) {
        curl_easy_cleanup(curl);
        throw std::runtime_error(std::string("CURL error: ") + curl_easy_strerror(res));
    }

    long http_code = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &http_code);
    curl_easy_cleanup(curl);

    if (http_code != 200) {
        throw std::runtime_error("HTTP error: " + std::to_string(http_code));
    }

    return response;
}

std::vector<HistoricalBar> AlphaVantageProvider::parse_response(const std::string& response) {
    std::vector<HistoricalBar> bars;

    try {
        auto json_data = json::parse(response);

        // Check for error message
        if (json_data.contains("Error Message")) {
            throw std::runtime_error("API Error: " + json_data["Error Message"].get<std::string>());
        }

        if (json_data.contains("Note")) {
            throw std::runtime_error("API Limit: " + json_data["Note"].get<std::string>());
        }

        // Parse time series data
        std::string time_series_key;
        if (json_data.contains("Time Series (Daily)")) {
            time_series_key = "Time Series (Daily)";
        } else if (json_data.contains("Time Series (5min)")) {
            time_series_key = "Time Series (5min)";
        } else if (json_data.contains("Time Series (60min)")) {
            time_series_key = "Time Series (60min)";
        } else {
            throw std::runtime_error("Unknown time series format in API response");
        }

        auto& time_series = json_data[time_series_key];

        // Convert JSON object to vector and sort by date
        for (auto it = time_series.begin(); it != time_series.end(); ++it) {
            HistoricalBar bar;
            bar.timestamp = it.key();

            auto& values = it.value();
            bar.open = std::stod(values["1. open"].get<std::string>());
            bar.high = std::stod(values["2. high"].get<std::string>());
            bar.low = std::stod(values["3. low"].get<std::string>());
            bar.close = std::stod(values["4. close"].get<std::string>());
            bar.volume = std::stoll(values["5. volume"].get<std::string>());

            bars.push_back(bar);
        }

        // Sort by timestamp (oldest first)
        std::sort(bars.begin(), bars.end(), [](const HistoricalBar& a, const HistoricalBar& b) {
            return a.timestamp < b.timestamp;
        });

        logger_->info("Parsed {} bars from Alpha Vantage", bars.size());

    } catch (const json::exception& e) {
        throw std::runtime_error(std::string("JSON parsing error: ") + e.what());
    }

    return bars;
}

std::vector<HistoricalBar> AlphaVantageProvider::fetch_data(
    const std::string& symbol,
    const std::string& start_date,
    const std::string& end_date,
    const std::string& interval
) {
    if (!is_available()) {
        throw std::runtime_error("Alpha Vantage provider not available - API key missing");
    }

    logger_->info("Fetching data for {} from {} to {}", symbol, start_date, end_date);

    // Build API URL
    std::string function = convert_interval(interval);
    std::ostringstream url;
    url << "https://www.alphavantage.co/query?"
        << "function=" << function
        << "&symbol=" << symbol
        << "&apikey=" << api_key_;

    // Add outputsize=full to get more historical data
    if (function == "TIME_SERIES_DAILY") {
        url << "&outputsize=full";
    } else if (function == "TIME_SERIES_INTRADAY") {
        // For intraday, specify interval
        if (interval == "1h" || interval == "60min") {
            url << "&interval=60min";
        } else {
            url << "&interval=5min";
        }
        url << "&outputsize=full";
    }

    logger_->debug("API URL: {}", url.str());

    // Fetch data from API
    std::string response = fetch_from_api(url.str());

    // Parse response
    auto all_bars = parse_response(response);

    // Filter by date range
    std::vector<HistoricalBar> filtered_bars;
    for (const auto& bar : all_bars) {
        if (bar.timestamp >= start_date && bar.timestamp <= end_date) {
            filtered_bars.push_back(bar);
        }
    }

    logger_->info("Filtered to {} bars in date range", filtered_bars.size());

    if (filtered_bars.empty()) {
        logger_->warn("No data found for {} in date range {} to {}", symbol, start_date, end_date);
    }

    return filtered_bars;
}

} // namespace hftbot
