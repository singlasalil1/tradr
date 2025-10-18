#include <httplib.h>
#include <nlohmann/json.hpp>
#include <yaml-cpp/yaml.h>
#include <spdlog/spdlog.h>
#include <spdlog/sinks/stdout_color_sinks.h>
#include <fstream>
#include <thread>
#include <atomic>
#include <csignal>

#include "strategies/strategy_config.hpp"
#include "strategies/base_strategy.hpp"
#include "broker/broker_interface.hpp"
#include "data/historical_data_provider.hpp"

using json = nlohmann::json;
using namespace hftbot;

// Global flag for graceful shutdown
std::atomic<bool> g_running{true};

void signal_handler(int signal) {
    spdlog::info("Received signal: {}, shutting down...", signal);
    g_running = false;
}

// Backtest result structure
struct BacktestResult {
    bool success;
    std::string message;
    double total_return;
    double sharpe_ratio;
    double max_drawdown;
    double win_rate;
    int total_trades;
    double profit_factor;
    double avg_win;
    double avg_loss;
    double final_value;
    std::vector<json> trades;
    std::vector<json> equity_curve;

    json to_json() const {
        return {
            {"success", success},
            {"message", message},
            {"total_return", total_return},
            {"sharpe_ratio", sharpe_ratio},
            {"max_drawdown", max_drawdown},
            {"win_rate", win_rate},
            {"total_trades", total_trades},
            {"profit_factor", profit_factor},
            {"avg_win", avg_win},
            {"avg_loss", avg_loss},
            {"final_value", final_value},
            {"trades", trades},
            {"equity_curve", equity_curve}
        };
    }
};

// Global data provider configuration
std::string g_data_provider = "mock";  // Default to mock
std::string g_alphavantage_api_key = "";

// Run backtest with YAML config
BacktestResult run_backtest(const std::string& yaml_config,
                            const std::string& start_date,
                            const std::string& end_date,
                            double initial_capital) {
    BacktestResult result{};  // Initialize all fields to zero
    result.success = false;

    try {
        // Parse YAML config
        YAML::Node config_node = YAML::Load(yaml_config);

        // Create temporary file for YAML config
        std::string temp_file = "/tmp/backtest_strategy_" + std::to_string(std::time(nullptr)) + ".yaml";
        std::ofstream out(temp_file);
        out << yaml_config;
        out.close();

        // Load strategy configuration
        auto strategy_config = StrategyConfig::loadFromFile(temp_file);
        spdlog::info("Loaded strategy: {}", strategy_config->name);

        // Create strategy instance
        auto strategy = create_strategy(strategy_config);
        strategy->initialize();

        // Get symbol from instruments
        if (strategy_config->instruments.empty()) {
            result.message = "No instruments configured in strategy";
            return result;
        }

        std::string symbol = strategy_config->instruments[0].symbol;
        spdlog::info("Running backtest for symbol: {}", symbol);

        // Create data provider
        std::map<std::string, std::string> provider_config;
        if (!g_alphavantage_api_key.empty()) {
            provider_config["api_key"] = g_alphavantage_api_key;
        }

        auto data_provider = HistoricalDataProviderFactory::create_from_string(
            g_data_provider,
            provider_config
        );

        spdlog::info("Using data provider: {}", data_provider->get_name());

        // Fetch historical data
        std::vector<HistoricalBar> historical_data;
        try {
            historical_data = data_provider->fetch_data(symbol, start_date, end_date, "1d");
        } catch (const std::exception& e) {
            result.message = std::string("Failed to fetch historical data: ") + e.what();
            spdlog::error("{}", result.message);
            return result;
        }

        if (historical_data.empty()) {
            result.message = "No historical data available for " + symbol;
            return result;
        }

        spdlog::info("Fetched {} bars of historical data", historical_data.size());

        // Initialize backtest variables
        double capital = initial_capital;
        double shares_held = 0.0;
        double entry_price = 0.0;
        std::string entry_time = "";
        std::vector<double> equity_values;
        std::vector<double> returns;
        int winning_trades = 0;
        int total_completed_trades = 0;
        double total_profit = 0.0;
        double total_loss = 0.0;
        double max_equity = capital;
        double max_drawdown = 0.0;

        equity_values.push_back(capital);

        // Run through historical data
        for (size_t i = 0; i < historical_data.size(); ++i) {
            const auto& bar = historical_data[i];

            // Update strategy with new bar data
            strategy->on_tick(symbol, bar.close, i);

            // Check if strategy is ready (indicators have enough data)
            if (!strategy->is_ready()) {
                equity_values.push_back(capital + shares_held * bar.close);
                continue;
            }

            // Get signal from strategy
            int signal = strategy->get_signal(symbol);

            // Execute trades based on signal
            if (signal == 1 && shares_held == 0) {
                // BUY signal - enter position
                int quantity = strategy->get_quantity(symbol);
                double cost = quantity * bar.close;

                if (capital >= cost) {
                    shares_held = quantity;
                    entry_price = bar.close;
                    entry_time = bar.timestamp;
                    capital -= cost;

                    spdlog::debug("BUY: {} shares @ ${:.2f}", quantity, bar.close);
                }
            }
            else if (signal == -1 && shares_held > 0) {
                // SELL signal - exit position
                double proceeds = shares_held * bar.close;
                double pnl = proceeds - (shares_held * entry_price);

                capital += proceeds;

                // Create completed trade record
                json trade_json = {
                    {"entry_time", entry_time},
                    {"exit_time", bar.timestamp},
                    {"entry_price", entry_price},
                    {"exit_price", bar.close},
                    {"quantity", static_cast<int>(shares_held)},
                    {"pnl", pnl},
                    {"return_pct", (pnl / (shares_held * entry_price)) * 100.0}
                };
                result.trades.push_back(trade_json);

                // Track win/loss statistics
                total_completed_trades++;
                if (pnl > 0) {
                    winning_trades++;
                    total_profit += pnl;
                } else {
                    total_loss += std::abs(pnl);
                }

                spdlog::debug("SELL: {} shares @ ${:.2f}, P&L: ${:.2f}",
                             shares_held, bar.close, pnl);

                shares_held = 0;
                entry_price = 0;
                entry_time = "";
            }

            // Calculate current equity
            double current_equity = capital + shares_held * bar.close;
            equity_values.push_back(current_equity);

            // Track max drawdown
            if (current_equity > max_equity) {
                max_equity = current_equity;
            }
            double drawdown = (max_equity - current_equity) / max_equity * 100.0;
            if (drawdown > max_drawdown) {
                max_drawdown = drawdown;
            }

            // Calculate returns
            if (i > 0 && equity_values[i-1] > 0) {
                double daily_return = (current_equity - equity_values[i-1]) / equity_values[i-1];
                returns.push_back(daily_return);
            }
        }

        // Close any open position at the end
        if (shares_held > 0) {
            const auto& last_bar = historical_data.back();
            double proceeds = shares_held * last_bar.close;
            double pnl = proceeds - (shares_held * entry_price);
            capital += proceeds;

            // Create completed trade record for the final position
            json trade_json = {
                {"entry_time", entry_time},
                {"exit_time", last_bar.timestamp},
                {"entry_price", entry_price},
                {"exit_price", last_bar.close},
                {"quantity", static_cast<int>(shares_held)},
                {"pnl", pnl},
                {"return_pct", (pnl / (shares_held * entry_price)) * 100.0}
            };
            result.trades.push_back(trade_json);

            total_completed_trades++;
            if (pnl > 0) {
                winning_trades++;
                total_profit += pnl;
            } else {
                total_loss += std::abs(pnl);
            }

            shares_held = 0;
        }

        // Calculate final metrics
        double final_equity = capital;
        result.final_value = final_equity;
        result.total_return = ((final_equity - initial_capital) / initial_capital) * 100.0;
        result.total_trades = total_completed_trades;
        result.win_rate = total_completed_trades > 0 ?
                         (static_cast<double>(winning_trades) / total_completed_trades * 100.0) : 0.0;

        // Calculate Sharpe ratio
        if (!returns.empty()) {
            double mean_return = 0.0;
            for (double r : returns) mean_return += r;
            mean_return /= returns.size();

            double variance = 0.0;
            for (double r : returns) {
                variance += (r - mean_return) * (r - mean_return);
            }
            variance /= returns.size();
            double std_dev = std::sqrt(variance);

            result.sharpe_ratio = std_dev > 0 ? (mean_return / std_dev) * std::sqrt(252) : 0.0;
        } else {
            result.sharpe_ratio = 0.0;
        }

        result.max_drawdown = max_drawdown;
        result.profit_factor = total_loss > 0 ? total_profit / total_loss :
                              (total_profit > 0 ? 999.99 : 0.0);
        result.avg_win = winning_trades > 0 ? total_profit / winning_trades : 0.0;
        result.avg_loss = (total_completed_trades - winning_trades) > 0 ?
                         total_loss / (total_completed_trades - winning_trades) : 0.0;

        // Build equity curve for charting
        for (size_t i = 0; i < equity_values.size() && i < historical_data.size(); ++i) {
            result.equity_curve.push_back({
                {"timestamp", historical_data[i].timestamp},
                {"value", equity_values[i]}
            });
        }

        result.success = true;
        result.message = "Backtest completed successfully";

        // Cleanup temp file
        std::remove(temp_file.c_str());

        spdlog::info("Backtest complete - Total Return: {:.2f}%, Trades: {}, Win Rate: {:.2f}%",
                    result.total_return, result.total_trades, result.win_rate);

    } catch (const std::exception& e) {
        result.message = std::string("Backtest failed: ") + e.what();
        spdlog::error("Backtest error: {}", e.what());
    }

    return result;
}

int main(int argc, char* argv[]) {
    // Setup logging
    auto console = spdlog::stdout_color_mt("http_server");
    spdlog::set_default_logger(console);
    spdlog::set_level(spdlog::level::info);

    // Setup signal handling
    std::signal(SIGINT, signal_handler);
    std::signal(SIGTERM, signal_handler);

    // Parse command line arguments
    std::string host = "0.0.0.0";
    int port = 8003;

    if (argc > 1) {
        port = std::atoi(argv[1]);
    }

    // Load data provider configuration from environment variables
    const char* provider_env = std::getenv("DATA_PROVIDER");
    if (provider_env) {
        g_data_provider = provider_env;
    }

    const char* av_key_env = std::getenv("ALPHAVANTAGE_API_KEY");
    if (av_key_env) {
        g_alphavantage_api_key = av_key_env;
    }

    spdlog::info("=== HFT Bot HTTP Server ===");
    spdlog::info("Starting server on {}:{}", host, port);
    spdlog::info("Data Provider: {}", g_data_provider);
    if (g_data_provider == "alphavantage" || g_data_provider == "alpha_vantage") {
        if (g_alphavantage_api_key.empty()) {
            spdlog::warn("Alpha Vantage selected but no API key provided!");
            spdlog::warn("Set ALPHAVANTAGE_API_KEY environment variable");
        } else {
            spdlog::info("Alpha Vantage API key loaded");
        }
    }

    // Create HTTP server
    httplib::Server svr;

    // Enable CORS
    svr.set_default_headers({
        {"Access-Control-Allow-Origin", "*"},
        {"Access-Control-Allow-Methods", "GET, POST, OPTIONS"},
        {"Access-Control-Allow-Headers", "Content-Type"}
    });

    // Handle OPTIONS for CORS preflight
    svr.Options(".*", [](const httplib::Request&, httplib::Response& res) {
        res.status = 204;
    });

    // Health check endpoint
    svr.Get("/health", [](const httplib::Request&, httplib::Response& res) {
        json response = {
            {"status", "healthy"},
            {"service", "hftbot-backtest"},
            {"version", "0.1.0"}
        };
        res.set_content(response.dump(), "application/json");
    });

    // Status endpoint
    svr.Get("/status", [](const httplib::Request&, httplib::Response& res) {
        json response = {
            {"initialized", true},
            {"service", "hftbot-backtest"},
            {"endpoints", {"/health", "/status", "/backtest", "/api/cpp/indicators"}}
        };
        res.set_content(response.dump(), "application/json");
    });

    // C++ Indicators endpoint
    svr.Get("/api/cpp/indicators", [](const httplib::Request&, httplib::Response& res) {
        json response = {
            {"service", "hftbot"},
            {"version", "1.0.0"},
            {"indicators", {
                {
                    {"code", "SMA"},
                    {"name", "Simple Moving Average"},
                    {"category", "Trend"},
                    {"implemented", true}
                },
                {
                    {"code", "EMA"},
                    {"name", "Exponential Moving Average"},
                    {"category", "Trend"},
                    {"implemented", true}
                },
                {
                    {"code", "RSI"},
                    {"name", "Relative Strength Index"},
                    {"category", "Momentum"},
                    {"implemented", true}
                }
            }},
            {"total_implemented", 3}
        };
        res.set_content(response.dump(), "application/json");
    });

    // Backtest endpoint
    svr.Post("/backtest", [](const httplib::Request& req, httplib::Response& res) {
        spdlog::info("Received backtest request");

        try {
            // Parse request body
            auto request_json = json::parse(req.body);

            // Extract parameters
            std::string yaml_config = request_json.value("yaml_config", "");
            std::string start_date = request_json.value("start_date", "2023-01-01");
            std::string end_date = request_json.value("end_date", "2023-12-31");
            double initial_capital = request_json.value("initial_capital", 100000.0);

            if (yaml_config.empty()) {
                json error_response = {
                    {"success", false},
                    {"error", "Missing yaml_config parameter"}
                };
                res.status = 400;
                res.set_content(error_response.dump(), "application/json");
                return;
            }

            spdlog::info("Running backtest: {} to {}, capital: ${:.2f}",
                        start_date, end_date, initial_capital);

            // Run backtest
            auto result = run_backtest(yaml_config, start_date, end_date, initial_capital);

            // Return results
            res.set_content(result.to_json().dump(), "application/json");

        } catch (const json::exception& e) {
            json error_response = {
                {"success", false},
                {"error", std::string("JSON parsing error: ") + e.what()}
            };
            res.status = 400;
            res.set_content(error_response.dump(), "application/json");
            spdlog::error("JSON error: {}", e.what());
        } catch (const std::exception& e) {
            json error_response = {
                {"success", false},
                {"error", std::string("Server error: ") + e.what()}
            };
            res.status = 500;
            res.set_content(error_response.dump(), "application/json");
            spdlog::error("Server error: {}", e.what());
        }
    });

    // Start server in a thread
    std::thread server_thread([&]() {
        spdlog::info("HTTP server listening on http://{}:{}", host, port);
        spdlog::info("Available endpoints:");
        spdlog::info("  GET  /health             - Health check");
        spdlog::info("  GET  /status             - Service status");
        spdlog::info("  GET  /api/cpp/indicators - List C++ implemented indicators");
        spdlog::info("  POST /backtest           - Run backtest with YAML config");

        svr.listen(host, port);
    });

    // Wait for shutdown signal
    while (g_running) {
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }

    // Graceful shutdown
    spdlog::info("Shutting down HTTP server...");
    svr.stop();

    if (server_thread.joinable()) {
        server_thread.join();
    }

    spdlog::info("HTTP server stopped");

    return 0;
}
