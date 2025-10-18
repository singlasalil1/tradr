#ifndef HFTBOT_PATTERN_FIBONACCI_HPP
#define HFTBOT_PATTERN_FIBONACCI_HPP

#include "common/types.hpp"
#include <vector>
#include <string>
#include <map>
#include <optional>

namespace hftbot {

// Candlestick structure
struct Candle {
    double open;
    double high;
    double low;
    double close;
    double volume;
    Timestamp timestamp;

    // Helper methods
    double body() const { return std::abs(close - open); }
    double upperShadow() const { return high - std::max(open, close); }
    double lowerShadow() const { return std::min(open, close) - low; }
    double range() const { return high - low; }
    bool isBullish() const { return close > open; }
    bool isBearish() const { return close < open; }
};

// Fibonacci ratios
enum class FibLevel {
    FIB_0_0 = 0,     // 0%
    FIB_23_6 = 236,  // 23.6%
    FIB_38_2 = 382,  // 38.2%
    FIB_50_0 = 500,  // 50%
    FIB_61_8 = 618,  // 61.8%
    FIB_78_6 = 786,  // 78.6%
    FIB_100_0 = 1000 // 100%
};

// Pattern types
enum class CandlePattern {
    RGR,        // Red-Green-Red
    GRG,        // Green-Red-Green
    GR,         // Green-Red
    RG,         // Red-Green
    GGR,        // Green-Green-Red
    RRG,        // Red-Red-Green
    ENGULFING_BULLISH,
    ENGULFING_BEARISH,
    HAMMER,
    SHOOTING_STAR,
    DOJI,
    MORNING_STAR,
    EVENING_STAR
};

// Pattern match result
struct PatternMatch {
    CandlePattern pattern;
    std::vector<int> candle_indices;  // Indices of candles in pattern
    double confidence;
    Timestamp detected_at;

    // Access specific candles
    int firstCandleIndex() const { return candle_indices.empty() ? -1 : candle_indices[0]; }
    int lastCandleIndex() const { return candle_indices.empty() ? -1 : candle_indices.back(); }
};

// Fibonacci level between two points
struct FibonacciLevel {
    double price;
    FibLevel level;
    double percentage;  // Actual percentage (e.g., 61.8)

    FibonacciLevel(double p, FibLevel l) : price(p), level(l) {
        percentage = static_cast<double>(static_cast<int>(l)) / 10.0;
    }
};

// Fibonacci calculation result
struct FibonacciResult {
    double high_point;
    double low_point;
    int high_candle_index;
    int low_candle_index;
    std::vector<FibonacciLevel> levels;
    bool is_uptrend;  // true if low came before high

    // Get specific Fibonacci level price
    std::optional<double> getLevelPrice(FibLevel level) const {
        for (const auto& fib : levels) {
            if (fib.level == level) {
                return fib.price;
            }
        }
        return std::nullopt;
    }
};

// Pattern Recognition Engine
class PatternRecognizer {
public:
    PatternRecognizer() = default;

    // Detect specific pattern
    std::optional<PatternMatch> detectPattern(
        const std::vector<Candle>& candles,
        CandlePattern pattern_type
    ) const;

    // Detect all patterns
    std::vector<PatternMatch> detectAllPatterns(
        const std::vector<Candle>& candles
    ) const;

    // Get pattern name
    static std::string getPatternName(CandlePattern pattern);

private:
    // Individual pattern detection functions
    std::optional<PatternMatch> detectRGR(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectGRG(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectGR(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectRG(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectGGR(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectRRG(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectEngulfingBullish(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectEngulfingBearish(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectHammer(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectShootingStar(const std::vector<Candle>& candles) const;
    std::optional<PatternMatch> detectDoji(const std::vector<Candle>& candles) const;
};

// Fibonacci Calculator
class FibonacciCalculator {
public:
    FibonacciCalculator() = default;

    // Calculate Fibonacci levels between two candle points
    FibonacciResult calculate(
        const std::vector<Candle>& candles,
        int candle1_index,
        const std::string& point1_type,  // "high", "low", "close", "open"
        int candle2_index,
        const std::string& point2_type
    ) const;

    // Calculate Fibonacci from pattern match
    FibonacciResult calculateFromPattern(
        const std::vector<Candle>& candles,
        const PatternMatch& pattern,
        const std::string& point1_type = "high",
        const std::string& point2_type = "low"
    ) const;

    // Check if price is near a Fibonacci level
    bool isPriceNearLevel(
        double price,
        const FibonacciResult& fib_result,
        FibLevel target_level,
        double tolerance_percent = 0.5  // 0.5% tolerance
    ) const;

    // Get Fibonacci level price
    static double getFibLevelPrice(double high, double low, FibLevel level);

private:
    double getPoint(const Candle& candle, const std::string& point_type) const;
};

// Combined Pattern + Fibonacci Indicator
class PatternFibonacciIndicator {
public:
    struct Condition {
        CandlePattern pattern;
        std::string point1_type;  // e.g., "1_candle_high"
        std::string point2_type;  // e.g., "2_candle_low"
        FibLevel target_level;
        std::string comparison;   // ">", "<", ">=", "<=", "=="
        double tolerance;

        // Parse from string format like: "Fib1 1_candle_high 2_candle_low 0.618 > 0.618"
        static std::optional<Condition> parse(const std::string& condition_str);
    };

    PatternFibonacciIndicator() = default;

    // Check if condition is met
    bool evaluateCondition(
        const std::vector<Candle>& candles,
        const Condition& condition,
        double current_price
    ) const;

    // Get detailed result
    struct EvaluationResult {
        bool condition_met;
        std::optional<PatternMatch> pattern_match;
        std::optional<FibonacciResult> fib_result;
        std::string reason;
    };

    EvaluationResult evaluateWithDetails(
        const std::vector<Candle>& candles,
        const Condition& condition,
        double current_price
    ) const;

private:
    PatternRecognizer pattern_recognizer_;
    FibonacciCalculator fib_calculator_;
};

} // namespace hftbot

#endif // HFTBOT_PATTERN_FIBONACCI_HPP
