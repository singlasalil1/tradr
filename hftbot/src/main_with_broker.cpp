#include <iostream>
#include <memory>
#include <csignal>
#include <atomic>
#include <thread>
#include <random>
#include <unordered_map>
#include <sstream>
#include <yaml-cpp/yaml.h>
#include <spdlog/spdlog.h>
#include <spdlog/sinks/stdout_color_sinks.h>
// #include "common/types.hpp"  // Using broker/types.hpp instead
#include "broker/broker_interface.hpp"
#include "broker/broker_config.hpp"
#include "strategies/strategy_config.hpp"

using LocalPrice = double;
using LocalTimestamp = uint64_t;

namespace hftbot {

// Mock market data feed with broker integration
class MockMarketDataFeed {
public:
    using TickCallback = std::function<void(const std::string&, LocalPrice, LocalTimestamp)>;
    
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
                    callback_("DEMO", price, ts++);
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

// Enhanced strategy manager with broker integration
class BrokerIntegratedStrategyManager {
public:
    BrokerIntegratedStrategyManager(const std::string& config_file) {
        logger_ = spdlog::stdout_color_mt("StrategyManager");
        
        try {
            // Load strategy configuration
            config_ = StrategyConfig::loadFromFile(config_file);
            logger_->info("Loaded strategy configuration: {}", config_->name);
            
            // Create broker instance based on configuration
            broker_ = BrokerFactory::create_broker(config_->broker);
            logger_->info("Created {} broker in {} mode", 
                         config_->broker.broker_type, 
                         config_->broker.tradingModeString());
            
            // Log broker-specific information
            if (config_->broker.isPaperTrading()) {
                auto paper_broker = std::dynamic_pointer_cast<PaperBroker>(broker_);
                if (paper_broker) {
                    logger_->info("Paper trading initialized with capital: ${:.2f}", 
                                 paper_broker->get_initial_capital());
                }
            } else if (config_->broker.isLiveTrading()) {
                logger_->warn("LIVE TRADING MODE - Real money will be used!");
                logger_->warn("Max daily loss limit: ${:.2f}", config_->broker.max_daily_loss);
                logger_->warn("Max position size: ${:.2f}", config_->broker.max_position_size);
            } else if (config_->broker.isBacktesting()) {
                logger_->info("Backtesting mode: {} to {}", 
                             config_->broker.backtest_start_date,
                             config_->broker.backtest_end_date);
            }
            
        } catch (const std::exception& e) {
            logger_->error("Failed to initialize StrategyManager: {}", e.what());
            throw;
        }
    }
    
    void on_tick(const std::string& symbol, LocalPrice price, LocalTimestamp timestamp) {
        logger_->info("Processing tick: {} @ {:.2f} (ts: {})", symbol, price, timestamp);
        
        // Simple strategy logic: buy when price drops significantly, sell when it rises
        static double last_price = price;
        static bool has_position = false;
        
        try {
            if (!has_position && price < last_price - 2.0) {
                // Price dropped significantly, buy
                OrderRequest buy_order;
                buy_order.trading_symbol = symbol;
                buy_order.exchange = "NSE";
                buy_order.transaction_type = "BUY";
                buy_order.quantity = config_->settings.default_quantity;
                buy_order.order_type = OrderType::MARKET;
                buy_order.product = ProductType::INTRADAY;
                buy_order.price = price;
                
                logger_->info("Placing BUY order for {} at {:.2f}", symbol, price);
                auto response = broker_->place_order(buy_order);
                logger_->info("Order placed: {} - {}", response.order_id, response.status);
                
                has_position = (response.status == "COMPLETE");
                
            } else if (has_position && price > last_price + 2.0) {
                // Price rose significantly, sell
                OrderRequest sell_order;
                sell_order.trading_symbol = symbol;
                sell_order.exchange = "NSE";
                sell_order.transaction_type = "SELL";
                sell_order.quantity = config_->settings.default_quantity;
                sell_order.order_type = OrderType::MARKET;
                sell_order.product = ProductType::INTRADAY;
                sell_order.price = price;
                
                logger_->info("Placing SELL order for {} at {:.2f}", symbol, price);
                auto response = broker_->place_order(sell_order);
                logger_->info("Order placed: {} - {}", response.order_id, response.status);
                
                has_position = !(response.status == "COMPLETE");
            }
            
            last_price = price;
            
            // Show paper trading P&L if applicable
            if (config_->broker.isPaperTrading()) {
                auto paper_broker = std::dynamic_pointer_cast<PaperBroker>(broker_);
                if (paper_broker) {
                    double pnl = paper_broker->get_pnl();
                    if (pnl != 0) {
                        logger_->info("Paper Trading P&L: ${:.2f}", pnl);
                    }
                }
            }
            
        } catch (const std::exception& e) {
            logger_->error("Error processing tick: {}", e.what());
        }
    }
    
    std::vector<std::string> get_active_symbols() const {
        std::vector<std::string> symbols;
        for (const auto& instrument : config_->instruments) {
            symbols.push_back(instrument.symbol);
        }
        if (symbols.empty()) {
            symbols.push_back("DEMO"); // Fallback
        }
        return symbols;
    }
    
    const BrokerConfig& get_broker_config() const {
        return config_->broker;
    }
    
private:
    std::shared_ptr<StrategyConfig> config_;
    std::shared_ptr<IBroker> broker_;
    std::shared_ptr<spdlog::logger> logger_;
};

} // namespace hftbot

// Global flag for signal handling
std::atomic<bool> g_running{true};

// Signal handler
void signal_handler(int signal) {
    spdlog::info("Received signal: {}", signal);
    g_running = false;
}

int main(int argc, char* argv[]) {
    try {
        // Set up logging
        auto console = spdlog::stdout_color_mt("console");
        spdlog::set_default_logger(console);
        spdlog::set_level(spdlog::level::info);
        
        // Set up signal handling
        std::signal(SIGINT, signal_handler);
        std::signal(SIGTERM, signal_handler);
        
        // Get config file path
        std::string config_file = "../config/strategy_config_with_broker.yaml";
        if (argc > 1) {
            config_file = argv[1];
        }
        
        spdlog::info("=== HFT Bot with Broker Integration ===");
        spdlog::info("Loading configuration from: {}", config_file);
        
        // Initialize strategy manager with broker integration
        hftbot::BrokerIntegratedStrategyManager strategy_manager(config_file);
        
        // Get list of symbols to monitor
        auto symbols = strategy_manager.get_active_symbols();
        
        spdlog::info("Monitoring {} symbols: [{}]", 
                    symbols.size(), 
                    [&]() {
                        std::ostringstream oss;
                        for (size_t i = 0; i < symbols.size(); ++i) {
                            if (i > 0) oss << ", ";
                            oss << symbols[i];
                        }
                        return oss.str();
                    }());
        
        // Display broker configuration
        const auto& broker_config = strategy_manager.get_broker_config();
        spdlog::info("Broker: {} | Mode: {} | Capital: ${:.2f}", 
                    broker_config.broker_type,
                    broker_config.tradingModeString(),
                    broker_config.initial_capital);
        
        if (broker_config.isLiveTrading() && !broker_config.enable_real_orders) {
            spdlog::warn("Live trading mode but real orders are DISABLED");
        }
        
        // Set up market data feed with callback to strategy manager
        auto md_feed = std::make_unique<hftbot::MockMarketDataFeed>(
            [&strategy_manager](const std::string& symbol, LocalPrice price, LocalTimestamp ts) {
                strategy_manager.on_tick(symbol, price, ts);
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