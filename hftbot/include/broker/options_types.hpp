#pragma once

#include <string>
#include <vector>
#include <chrono>
#include <optional>
#include <nlohmann/json.hpp>

namespace hftbot {

using json = nlohmann::json;

/**
 * @brief Enum for instrument types
 */
enum class InstrumentType {
    EQUITY,
    OPTION_CALL,
    OPTION_PUT,
    FUTURE
};

/**
 * @brief Enum for option type
 */
enum class OptionType {
    CALL,
    PUT
};

/**
 * @brief Convert OptionType to string
 */
inline std::string option_type_to_string(OptionType type) {
    return type == OptionType::CALL ? "CE" : "PE";
}

/**
 * @brief Convert string to OptionType
 */
inline OptionType string_to_option_type(const std::string& str) {
    if (str == "CE" || str == "CALL" || str == "call") return OptionType::CALL;
    return OptionType::PUT;
}

/**
 * @brief Greeks structure for options
 */
struct Greeks {
    double delta = 0.0;      // Rate of change of option price w.r.t underlying
    double gamma = 0.0;      // Rate of change of delta w.r.t underlying
    double theta = 0.0;      // Time decay (per day)
    double vega = 0.0;       // Sensitivity to volatility changes
    double rho = 0.0;        // Sensitivity to interest rate changes

    json to_json() const {
        return {
            {"delta", delta},
            {"gamma", gamma},
            {"theta", theta},
            {"vega", vega},
            {"rho", rho}
        };
    }

    static Greeks from_json(const json& j) {
        Greeks g;
        g.delta = j.value("delta", 0.0);
        g.gamma = j.value("gamma", 0.0);
        g.theta = j.value("theta", 0.0);
        g.vega = j.value("vega", 0.0);
        g.rho = j.value("rho", 0.0);
        return g;
    }
};

/**
 * @brief Option contract structure
 */
struct OptionContract {
    std::string symbol;                              // e.g., "NIFTY24DEC20000CE"
    std::string underlying;                          // e.g., "NIFTY"
    OptionType option_type;                          // CALL or PUT
    double strike_price;                             // Strike price
    std::string expiry_date;                         // Expiry date (YYYY-MM-DD)
    std::string exchange;                            // NSE, BSE, etc.

    // Market data
    double last_price = 0.0;
    double bid_price = 0.0;
    double ask_price = 0.0;
    double bid_qty = 0.0;
    double ask_qty = 0.0;
    long volume = 0;
    long open_interest = 0;

    // Greeks
    Greeks greeks;

    // Implied volatility
    double implied_volatility = 0.0;

    // Metadata
    int lot_size = 1;
    std::chrono::system_clock::time_point last_updated;

    /**
     * @brief Check if option is In-The-Money
     */
    bool is_itm(double underlying_price) const {
        if (option_type == OptionType::CALL) {
            return underlying_price > strike_price;
        } else {
            return underlying_price < strike_price;
        }
    }

    /**
     * @brief Check if option is At-The-Money
     */
    bool is_atm(double underlying_price, double threshold = 0.5) const {
        double price_diff_pct = std::abs(underlying_price - strike_price) / strike_price * 100.0;
        return price_diff_pct <= threshold;
    }

    /**
     * @brief Check if option is Out-of-The-Money
     */
    bool is_otm(double underlying_price) const {
        return !is_itm(underlying_price) && !is_atm(underlying_price);
    }

    /**
     * @brief Get moneyness string
     */
    std::string get_moneyness(double underlying_price) const {
        if (is_itm(underlying_price)) return "ITM";
        if (is_atm(underlying_price)) return "ATM";
        return "OTM";
    }

    /**
     * @brief Calculate intrinsic value
     */
    double intrinsic_value(double underlying_price) const {
        if (option_type == OptionType::CALL) {
            return std::max(0.0, underlying_price - strike_price);
        } else {
            return std::max(0.0, strike_price - underlying_price);
        }
    }

    /**
     * @brief Calculate time value
     */
    double time_value(double underlying_price) const {
        return std::max(0.0, last_price - intrinsic_value(underlying_price));
    }

    json to_json() const {
        return {
            {"symbol", symbol},
            {"underlying", underlying},
            {"option_type", option_type_to_string(option_type)},
            {"strike_price", strike_price},
            {"expiry_date", expiry_date},
            {"exchange", exchange},
            {"last_price", last_price},
            {"bid_price", bid_price},
            {"ask_price", ask_price},
            {"bid_qty", bid_qty},
            {"ask_qty", ask_qty},
            {"volume", volume},
            {"open_interest", open_interest},
            {"greeks", greeks.to_json()},
            {"implied_volatility", implied_volatility},
            {"lot_size", lot_size}
        };
    }

    static OptionContract from_json(const json& j) {
        OptionContract opt;
        opt.symbol = j.value("symbol", "");
        opt.underlying = j.value("underlying", "");
        opt.option_type = string_to_option_type(j.value("option_type", "CE"));
        opt.strike_price = j.value("strike_price", 0.0);
        opt.expiry_date = j.value("expiry_date", "");
        opt.exchange = j.value("exchange", "NSE");
        opt.last_price = j.value("last_price", 0.0);
        opt.bid_price = j.value("bid_price", 0.0);
        opt.ask_price = j.value("ask_price", 0.0);
        opt.bid_qty = j.value("bid_qty", 0.0);
        opt.ask_qty = j.value("ask_qty", 0.0);
        opt.volume = j.value("volume", 0L);
        opt.open_interest = j.value("open_interest", 0L);
        opt.implied_volatility = j.value("implied_volatility", 0.0);
        opt.lot_size = j.value("lot_size", 1);

        if (j.contains("greeks")) {
            opt.greeks = Greeks::from_json(j["greeks"]);
        }

        return opt;
    }
};

/**
 * @brief Option chain for a specific expiry
 */
struct OptionChain {
    std::string underlying;
    std::string expiry_date;
    double underlying_price = 0.0;
    std::vector<OptionContract> calls;
    std::vector<OptionContract> puts;

    // PCR (Put-Call Ratio) metrics
    double pcr_oi = 0.0;        // Based on Open Interest
    double pcr_volume = 0.0;    // Based on Volume

    /**
     * @brief Get ATM strike
     */
    double get_atm_strike() const {
        if (calls.empty()) return 0.0;

        double min_diff = std::numeric_limits<double>::max();
        double atm_strike = 0.0;

        for (const auto& call : calls) {
            double diff = std::abs(call.strike_price - underlying_price);
            if (diff < min_diff) {
                min_diff = diff;
                atm_strike = call.strike_price;
            }
        }

        return atm_strike;
    }

    /**
     * @brief Get option by strike and type
     */
    std::optional<OptionContract> get_option(double strike, OptionType type) const {
        const auto& options = (type == OptionType::CALL) ? calls : puts;

        for (const auto& opt : options) {
            if (std::abs(opt.strike_price - strike) < 0.01) {
                return opt;
            }
        }

        return std::nullopt;
    }

    /**
     * @brief Calculate PCR metrics
     */
    void calculate_pcr() {
        long total_call_oi = 0;
        long total_put_oi = 0;
        long total_call_volume = 0;
        long total_put_volume = 0;

        for (const auto& call : calls) {
            total_call_oi += call.open_interest;
            total_call_volume += call.volume;
        }

        for (const auto& put : puts) {
            total_put_oi += put.open_interest;
            total_put_volume += put.volume;
        }

        pcr_oi = total_call_oi > 0 ? static_cast<double>(total_put_oi) / total_call_oi : 0.0;
        pcr_volume = total_call_volume > 0 ? static_cast<double>(total_put_volume) / total_call_volume : 0.0;
    }

    json to_json() const {
        json calls_json = json::array();
        for (const auto& call : calls) {
            calls_json.push_back(call.to_json());
        }

        json puts_json = json::array();
        for (const auto& put : puts) {
            puts_json.push_back(put.to_json());
        }

        return {
            {"underlying", underlying},
            {"expiry_date", expiry_date},
            {"underlying_price", underlying_price},
            {"atm_strike", get_atm_strike()},
            {"pcr_oi", pcr_oi},
            {"pcr_volume", pcr_volume},
            {"calls", calls_json},
            {"puts", puts_json}
        };
    }
};

/**
 * @brief Option strategy leg
 */
struct OptionLeg {
    OptionContract contract;
    int quantity;               // Positive for buy, negative for sell
    std::string action;         // "BUY" or "SELL"

    json to_json() const {
        return {
            {"contract", contract.to_json()},
            {"quantity", quantity},
            {"action", action}
        };
    }
};

/**
 * @brief Multi-leg option strategy
 */
struct OptionStrategy {
    std::string name;
    std::string strategy_type;  // straddle, strangle, iron_condor, etc.
    std::vector<OptionLeg> legs;

    // Entry/Exit times for intraday
    std::string entry_time = "09:30";
    std::string exit_time = "15:15";

    // Risk parameters
    double max_loss = 0.0;
    double target_profit = 0.0;

    /**
     * @brief Calculate total premium (net debit/credit)
     */
    double calculate_net_premium() const {
        double total = 0.0;
        for (const auto& leg : legs) {
            if (leg.action == "BUY") {
                total -= leg.contract.last_price * leg.quantity * leg.contract.lot_size;
            } else {
                total += leg.contract.last_price * leg.quantity * leg.contract.lot_size;
            }
        }
        return total;
    }

    /**
     * @brief Calculate portfolio Greeks
     */
    Greeks calculate_portfolio_greeks() const {
        Greeks portfolio_greeks;

        for (const auto& leg : legs) {
            int multiplier = (leg.action == "BUY") ? 1 : -1;
            int total_qty = leg.quantity * leg.contract.lot_size * multiplier;

            portfolio_greeks.delta += leg.contract.greeks.delta * total_qty;
            portfolio_greeks.gamma += leg.contract.greeks.gamma * total_qty;
            portfolio_greeks.theta += leg.contract.greeks.theta * total_qty;
            portfolio_greeks.vega += leg.contract.greeks.vega * total_qty;
            portfolio_greeks.rho += leg.contract.greeks.rho * total_qty;
        }

        return portfolio_greeks;
    }

    /**
     * @brief Calculate payoff at expiry
     */
    double calculate_payoff(double underlying_price) const {
        double payoff = 0.0;

        for (const auto& leg : legs) {
            double leg_payoff = 0.0;

            if (leg.contract.option_type == OptionType::CALL) {
                leg_payoff = std::max(0.0, underlying_price - leg.contract.strike_price);
            } else {
                leg_payoff = std::max(0.0, leg.contract.strike_price - underlying_price);
            }

            if (leg.action == "BUY") {
                payoff += (leg_payoff - leg.contract.last_price) * leg.quantity * leg.contract.lot_size;
            } else {
                payoff += (leg.contract.last_price - leg_payoff) * leg.quantity * leg.contract.lot_size;
            }
        }

        return payoff;
    }

    json to_json() const {
        json legs_json = json::array();
        for (const auto& leg : legs) {
            legs_json.push_back(leg.to_json());
        }

        return {
            {"name", name},
            {"strategy_type", strategy_type},
            {"legs", legs_json},
            {"entry_time", entry_time},
            {"exit_time", exit_time},
            {"max_loss", max_loss},
            {"target_profit", target_profit},
            {"net_premium", calculate_net_premium()},
            {"portfolio_greeks", calculate_portfolio_greeks().to_json()}
        };
    }
};

} // namespace hftbot
