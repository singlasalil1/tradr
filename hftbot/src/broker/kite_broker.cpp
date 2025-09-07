#include "broker/kite_broker.hpp"
#include "broker/types.hpp"
#include <sstream>
#include <iomanip>
#include <stdexcept>
#include <iostream>
#include <nlohmann/json.hpp>

// Curl write callback function
static size_t write_callback(void* contents, size_t size, size_t nmemb, std::string* s) {
    size_t new_length = size * nmemb;
    try {
        s->append((char*)contents, new_length);
        return new_length;
    } catch (std::bad_alloc& e) {
        return 0;
    }
}

namespace hftbot {

KiteBroker::KiteBroker(const std::string& api_key, const std::string& access_token)
    : api_key_(api_key), access_token_(access_token) {
    curl_global_init(CURL_GLOBAL_DEFAULT);
    // Initialize CURL handle for reuse
    curl_ = curl_easy_init();
    if (!curl_) {
        throw std::runtime_error("Failed to initialize CURL");
    }
    
    // Initialize WebSocket client
    ws_client_ = std::make_unique<WebSocketClientWrapper>();
    
    // Set up WebSocket callbacks
    ws_client_->set_on_connect_callback([this]() {
        std::cout << "WebSocket connected successfully" << std::endl;
    });
    
    ws_client_->set_on_close_callback([this]() {
        std::cout << "WebSocket connection closed" << std::endl;
    });
    
    ws_client_->set_on_error_callback([this](const std::string& error) {
        std::cerr << "WebSocket error: " << error << std::endl;
    });
    
    // Start WebSocket in a separate thread
    ws_thread_ = std::thread([this]() {
        // This will be used to start the WebSocket event loop
    });
}

KiteBroker::~KiteBroker() {
    // Clean up WebSocket
    if (ws_client_) {
        ws_client_->disconnect();
        if (ws_thread_.joinable()) {
            ws_thread_.join();
        }
    }
    
    // Clean up CURL
    if (curl_) {
        curl_easy_cleanup(curl_);
    }
    curl_global_cleanup();
}

HistoricalData KiteBroker::get_historical_data(
    const std::string& instrument_token,
    const std::string& from_date,
    const std::string& to_date,
    const std::string& interval) {
    
    std::string endpoint = "/instruments/historical/" + instrument_token + "/" + interval;
    std::map<std::string, std::string> params = {
        {"from", from_date}, {"to", to_date}, {"api_key", api_key_}
    };
    
    json response = http_get(endpoint, params);
    HistoricalData data;
    data.instrument_token = instrument_token;
    data.interval = interval;
    
    if (response.contains("data")) {
        for (const auto& candle_data : response["data"]) {
            // Parse candle data here
            Candle candle;
            // ... parse candle data
            data.candles.push_back(candle);
        }
    }
    
    return data;
}

// ... (other method implementations)

json KiteBroker::http_get(const std::string& endpoint, const std::map<std::string, std::string>& params) {
    std::string url = base_url_ + endpoint;
    CURL* curl = init_curl(url);
    
    // Add query parameters
    if (!params.empty()) {
        url += "?";
        for (const auto& [key, value] : params) {
            url += key + "=" + value + "&";
        }
        url.pop_back(); // Remove trailing '&'
    }
    
    std::string response_string;
    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, write_callback);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response_string);
    
    add_auth_headers(curl);
    
    CURLcode res = curl_easy_perform(curl);
    if (res != CURLE_OK) {
        std::string error = "HTTP GET failed: " + std::string(curl_easy_strerror(res));
        curl_easy_cleanup(curl);
        throw std::runtime_error(error);
    }
    
    long http_code = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &http_code);
    
    if (res != CURLE_OK) {
        std::string error = "HTTP GET failed: " + std::string(curl_easy_strerror(res));
        curl_easy_cleanup(curl);
        throw std::runtime_error(error);
    }
    
    curl_easy_cleanup(curl);
    
    if (http_code >= 400) {
        throw std::runtime_error("HTTP error " + std::to_string(http_code) + 
                               ": " + response_string);
    }
    
    try {
        return json::parse(response_string);
    } catch (const std::exception& e) {
        throw std::runtime_error("Failed to parse JSON response: " + 
                               std::string(e.what()) + 
                               "\nResponse: " + response_string);
    }
}

CURL* KiteBroker::init_curl(const std::string& url) {
    CURL* curl = curl_easy_init();
    if (!curl) throw std::runtime_error("Failed to initialize CURL");
    
    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_SSL_VERIFYPEER, 1L);
    curl_easy_setopt(curl, CURLOPT_SSL_VERIFYHOST, 2L);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 30L);
    
    return curl;
}

void KiteBroker::add_auth_headers(CURL* curl) {
    struct curl_slist* headers = NULL;
    headers = curl_slist_append(headers, ("Authorization: token " + api_key_ + ":" + access_token_).c_str());
    headers = curl_slist_append(headers, "X-Kite-Version: 3");
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);
}

void KiteBroker::subscribe_realtime(
    const std::vector<uint32_t>& tokens,
    std::function<void(const std::string&)> on_tick) {
    
    std::lock_guard<std::mutex> lock(ws_mutex_);
    
    if (!ws_client_) {
        throw std::runtime_error("WebSocket client is not initialized");
    }
    
    // Store the callback
    tick_callback_ = on_tick;
    
    // Set the tick callback
    ws_client_->set_on_tick_callback([this](const std::string& data) {
        if (tick_callback_) {
            try {
                tick_callback_(data);
            } catch (const std::exception& e) {
                std::cerr << "Error in tick callback: " << e.what() << std::endl;
            }
        }
    });
    
    // Connect if not already connected
    if (!ws_client_->is_connected()) {
        ws_client_->connect(ws_url_, api_key_, access_token_, tokens);
    } else {
        // Already connected, just subscribe to the new tokens
        ws_client_->subscribe(tokens);
    }
}

void KiteBroker::unsubscribe_realtime(const std::vector<uint32_t>& tokens) {
    std::lock_guard<std::mutex> lock(ws_mutex_);
    
    if (ws_client_ && ws_client_->is_connected()) {
        ws_client_->unsubscribe(tokens);
    }
}

void KiteBroker::set_realtime_mode(const std::string& mode) {
    std::lock_guard<std::mutex> lock(ws_mutex_);
    
    if (ws_client_) {
        ws_client_->set_mode(mode);
    }
}

bool KiteBroker::is_realtime_connected() const {
    std::lock_guard<std::mutex> lock(ws_mutex_);
    return ws_client_ && ws_client_->is_connected();
}

} // namespace hftbot
