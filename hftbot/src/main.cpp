#include <iostream>
#include <memory>
#include <csignal>
#include <atomic>
#include <thread>
#include <random>
#include <unordered_map>
#include <sstream>
// #include <yaml-cpp/yaml.h>  // Not needed for simple demo
#include <spdlog/spdlog.h>
#include <spdlog/sinks/stdout_color_sinks.h>
#include "common/types.hpp"

using LocalPrice = double;
using LocalTimestamp = uint64_t;

// For demonstration purposes - in a real application, this would be replaced with actual market data feed
class MockMarketDataFeed {
public:
    using TickCallback = std::function<void(LocalPrice, LocalTimestamp)>;
    
    MockMarketDataFeed(TickCallback callback) : callback_(std::move(callback)) {
        logger_ = spdlog::stdout_color_mt("MockFeed");
    }
    
    void start() {
        logger_->info("Starting mock market data feed");
        running_ = true;
        thread_ = std::thread([this]() {
            LocalPrice price = 100.0;
            LocalTimestamp ts = 0;
            
            while (running_) {
                // Simulate price movement with some randomness
                double change = (std::rand() % 100) / 100.0 - 0.5;
                price += change;
                
                // Ensure price stays positive
                if (price < 1.0) price = 1.0;
                
                // Call the callback with the new price
                if (callback_) {
                    callback_(price, ts++);
                }
                
                // Sleep to simulate real-time data
                std::this_thread::sleep_for(std::chrono::milliseconds(100));
            }
        });
    }
    
    void stop() {
        running_ = false;
        if (thread_.joinable()) {
            thread_.join();
        }
        logger_->info("Stopped mock market data feed");
    }
    
    ~MockMarketDataFeed() {
        stop();
    }

private:
    std::thread thread_;
    std::atomic<bool> running_{false};
    TickCallback callback_;
    std::shared_ptr<spdlog::logger> logger_;
};

using namespace hftbot;

// Global flag for signal handling
std::atomic<bool> g_running{true};

// Signal handler
void signal_handler(int signal) {
    spdlog::info("Received signal: {}", signal);
    g_running = false;
}

// Simple demo strategy manager for testing
class SimpleStrategyManager {
public:
    SimpleStrategyManager() {
        logger_ = spdlog::stdout_color_mt("SimpleManager");
    }
    
    void on_tick(const std::string& symbol, LocalPrice price, LocalTimestamp timestamp) {
        logger_->info("Processing tick: {} @ {} (ts: {})", symbol, price, timestamp);
        
        // Simple example logic - just log price movements
        if (price > last_price_ + 1.0) {
            logger_->info("Price increased significantly: {} -> {}", last_price_, price);
        } else if (price < last_price_ - 1.0) {
            logger_->info("Price decreased significantly: {} -> {}", last_price_, price);
        }
        
        last_price_ = price;
    }
    
    std::vector<std::string> get_active_symbols() const {
        return {"DEMO"};
    }
    
private:
    std::shared_ptr<spdlog::logger> logger_;
    double last_price_ = 100.0;
};

int main(int argc, char* argv[]) {
    try {
        // Set up logging
        auto console = spdlog::stdout_color_mt("console");
        spdlog::set_default_logger(console);
        spdlog::set_level(spdlog::level::info);
        
        // Set up signal handling
        std::signal(SIGINT, signal_handler);
        std::signal(SIGTERM, signal_handler);
        
        // Initialize simple strategy manager
        SimpleStrategyManager strategy_manager;
        
        // Get list of symbols to monitor
        auto symbols = strategy_manager.get_active_symbols();
        
        spdlog::info("Monitoring {} symbols: {}", 
                    symbols.size(), 
[&]() {
                        std::ostringstream oss;
                        for (size_t i = 0; i < symbols.size(); ++i) {
                            if (i > 0) oss << ", ";
                            oss << symbols[i];
                        }
                        return oss.str();
                    }());
        
        // Set up market data feed with callback to strategy manager
        auto md_feed = std::make_unique<MockMarketDataFeed>(
            [&strategy_manager, symbols](LocalPrice price, LocalTimestamp ts) {
                // For demo purposes, we'll use the first symbol
                // In a real application, you'd get the symbol from the market data
                if (!symbols.empty()) {
                    strategy_manager.on_tick(symbols[0], price, ts);
                }
            }
        );
        
        // Start the market data feed
        md_feed->start();
        
        spdlog::info("HFT Bot is running. Press Ctrl+C to exit...");
        
        // Main loop - just wait for exit signal
        while (g_running) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
        
        // Cleanup
        md_feed->stop();
        spdlog::info("HFT Bot stopped");
        
    } catch (const std::exception& e) {
        spdlog::error("Error: {}", e.what());
        return 1;
    }
    
    return 0;
}
