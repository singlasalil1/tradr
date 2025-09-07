#include <iostream>
#include <memory>
#include <csignal>
#include <atomic>
#include <thread>
#include <random>
#include <sstream>
#include <spdlog/spdlog.h>
#include <spdlog/sinks/stdout_color_sinks.h>
#include "broker/broker_interface.hpp"
#include "broker/broker_config.hpp"

using LocalPrice = double;
using LocalTimestamp = uint64_t;

namespace hftbot {

// Simple mock market data feed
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
                // Simulate price movement
                double change = (std::rand() % 200 - 100) / 100.0;
                price += change;
                if (price < 50.0) price = 50.0;
                if (price > 200.0) price = 200.0;
                
                if (callback_) {
                    callback_("TESTSTOCK", price, ts++);
                }
                
                std::this_thread::sleep_for(std::chrono::milliseconds(500));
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

// Simple trading strategy tester
class SimpleTradingBot {
public:
    SimpleTradingBot(std::shared_ptr<IBroker> broker) : broker_(broker) {
        logger_ = spdlog::stdout_color_mt("TradingBot");
        
        // Display broker type
        if (auto paper_broker = std::dynamic_pointer_cast<PaperBroker>(broker_)) {
            logger_->info("Using Paper Broker - Initial Capital: ${:.2f}", 
                         paper_broker->get_initial_capital());
        } else if (auto backtest_broker = std::dynamic_pointer_cast<BacktestBroker>(broker_)) {
            logger_->info("Using Backtest Broker");
        } else {
            logger_->info("Using broker: {}", typeid(*broker_).name());
        }
    }
    
    void on_tick(const std::string& symbol, LocalPrice price, LocalTimestamp timestamp) {
        logger_->info("Tick: {} @ ${:.2f} (ts: {})", symbol, price, timestamp);
        
        // Simple strategy: buy when price is low, sell when price is high
        static bool has_position = false;
        static LocalPrice last_buy_price = 0.0;
        
        try {
            if (!has_position && price < 80.0) {
                // Buy when price is low
                OrderRequest buy_order;
                buy_order.trading_symbol = symbol;
                buy_order.exchange = "NSE";
                buy_order.transaction_type = "BUY";
                buy_order.quantity = 10;
                buy_order.order_type = OrderType::MARKET;
                buy_order.product = ProductType::INTRADAY;
                buy_order.price = price;
                
                logger_->info("🟢 Placing BUY order for {} at ${:.2f}", symbol, price);
                auto response = broker_->place_order(buy_order);
                logger_->info("Order response: {} - {} (Filled: {} @ ${:.2f})", 
                             response.order_id, response.status, 
                             response.filled_quantity, response.average_price);
                
                if (response.status == "COMPLETE") {
                    has_position = true;
                    last_buy_price = response.average_price;
                }
                
            } else if (has_position && price > last_buy_price + 10.0) {
                // Sell for profit
                OrderRequest sell_order;
                sell_order.trading_symbol = symbol;
                sell_order.exchange = "NSE";
                sell_order.transaction_type = "SELL";
                sell_order.quantity = 10;
                sell_order.order_type = OrderType::MARKET;
                sell_order.product = ProductType::INTRADAY;
                sell_order.price = price;
                
                logger_->info("🔴 Placing SELL order for {} at ${:.2f} (profit: ${:.2f})", 
                             symbol, price, price - last_buy_price);
                auto response = broker_->place_order(sell_order);
                logger_->info("Order response: {} - {} (Filled: {} @ ${:.2f})", 
                             response.order_id, response.status, 
                             response.filled_quantity, response.average_price);
                
                if (response.status == "COMPLETE") {
                    has_position = false;
                    double profit = (response.average_price - last_buy_price) * response.filled_quantity;
                    logger_->info("💰 Trade completed! Profit: ${:.2f}", profit);
                }
            }
            
            // Show P&L for paper trading
            if (auto paper_broker = std::dynamic_pointer_cast<PaperBroker>(broker_)) {
                double pnl = paper_broker->get_pnl();
                double balance = paper_broker->get_current_balance();
                if (timestamp % 5 == 0) {  // Every 5 ticks
                    logger_->info("📊 Paper Trading - Balance: ${:.2f}, P&L: ${:.2f}", balance, pnl);
                }
            }
            
        } catch (const std::exception& e) {
            logger_->error("Error processing tick: {}", e.what());
        }
    }
    
private:
    std::shared_ptr<IBroker> broker_;
    std::shared_ptr<spdlog::logger> logger_;
};

} // namespace hftbot

// Global flag for signal handling
std::atomic<bool> g_running{true};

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
        
        std::signal(SIGINT, signal_handler);
        std::signal(SIGTERM, signal_handler);
        
        spdlog::info("=== HFT Bot Broker Integration Test ===");
        
        // Create paper trading broker configuration
        hftbot::BrokerConfig config;
        config.broker_type = "paper";
        config.trading_mode = hftbot::TradingMode::PAPER;
        config.initial_capital = 10000.0;
        
        // Test different broker types
        std::string broker_type = "paper";
        if (argc > 1) {
            broker_type = argv[1];
            config.broker_type = broker_type;
            if (broker_type == "backtest") {
                config.trading_mode = hftbot::TradingMode::BACKTEST;
                config.backtest_start_date = "2023-01-01";
                config.backtest_end_date = "2023-12-31";
            }
        }
        
        spdlog::info("Creating {} broker...", broker_type);
        
        // Create broker
        auto broker = hftbot::BrokerFactory::create_broker(config);
        spdlog::info("✅ Broker created successfully: {} mode", config.tradingModeString());
        
        // Create trading bot
        hftbot::SimpleTradingBot trading_bot(broker);
        
        // Set up market data feed
        auto md_feed = std::make_unique<hftbot::MockMarketDataFeed>(
            [&trading_bot](const std::string& symbol, LocalPrice price, LocalTimestamp ts) {
                trading_bot.on_tick(symbol, price, ts);
            }
        );
        
        spdlog::info("🚀 Starting trading simulation...");
        md_feed->start();
        
        spdlog::info("Bot is running. Press Ctrl+C to exit...");
        
        // Main loop
        while (g_running) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
        
        md_feed->stop();
        spdlog::info("🛑 Trading simulation stopped");
        
    } catch (const std::exception& e) {
        spdlog::error("❌ Error: {}", e.what());
        return 1;
    }
    
    return 0;
}