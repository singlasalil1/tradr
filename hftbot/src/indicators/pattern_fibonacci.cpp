#include "indicators/pattern_fibonacci.hpp"
#include <spdlog/spdlog.h>
#include <algorithm>
#include <sstream>
#include <cmath>

namespace hftbot {

// ============= PatternRecognizer Implementation =============

std::string PatternRecognizer::getPatternName(CandlePattern pattern) {
    switch (pattern) {
        case CandlePattern::RGR: return "RGR";
        case CandlePattern::GRG: return "GRG";
        case CandlePattern::GR: return "GR";
        case CandlePattern::RG: return "RG";
        case CandlePattern::GGR: return "GGR";
        case CandlePattern::RRG: return "RRG";
        case CandlePattern::ENGULFING_BULLISH: return "ENGULFING_BULLISH";
        case CandlePattern::ENGULFING_BEARISH: return "ENGULFING_BEARISH";
        case CandlePattern::HAMMER: return "HAMMER";
        case CandlePattern::SHOOTING_STAR: return "SHOOTING_STAR";
        case CandlePattern::DOJI: return "DOJI";
        case CandlePattern::MORNING_STAR: return "MORNING_STAR";
        case CandlePattern::EVENING_STAR: return "EVENING_STAR";
        default: return "UNKNOWN";
    }
}

std::optional<PatternMatch> PatternRecognizer::detectPattern(
    const std::vector<Candle>& candles,
    CandlePattern pattern_type
) const {
    switch (pattern_type) {
        case CandlePattern::RGR: return detectRGR(candles);
        case CandlePattern::GRG: return detectGRG(candles);
        case CandlePattern::GR: return detectGR(candles);
        case CandlePattern::RG: return detectRG(candles);
        case CandlePattern::GGR: return detectGGR(candles);
        case CandlePattern::RRG: return detectRRG(candles);
        case CandlePattern::ENGULFING_BULLISH: return detectEngulfingBullish(candles);
        case CandlePattern::ENGULFING_BEARISH: return detectEngulfingBearish(candles);
        case CandlePattern::HAMMER: return detectHammer(candles);
        case CandlePattern::SHOOTING_STAR: return detectShootingStar(candles);
        case CandlePattern::DOJI: return detectDoji(candles);
        default: return std::nullopt;
    }
}

std::vector<PatternMatch> PatternRecognizer::detectAllPatterns(
    const std::vector<Candle>& candles
) const {
    std::vector<PatternMatch> matches;

    // Try all pattern types
    std::vector<CandlePattern> patterns = {
        CandlePattern::RGR, CandlePattern::GRG,
        CandlePattern::GR, CandlePattern::RG,
        CandlePattern::GGR, CandlePattern::RRG,
        CandlePattern::ENGULFING_BULLISH, CandlePattern::ENGULFING_BEARISH,
        CandlePattern::HAMMER, CandlePattern::SHOOTING_STAR,
        CandlePattern::DOJI
    };

    for (const auto& pattern : patterns) {
        auto match = detectPattern(candles, pattern);
        if (match) {
            matches.push_back(*match);
        }
    }

    return matches;
}

// RGR Pattern: Red-Green-Red (needs at least 3 candles)
std::optional<PatternMatch> PatternRecognizer::detectRGR(const std::vector<Candle>& candles) const {
    if (candles.size() < 3) return std::nullopt;

    // Check last 3 candles
    int idx = candles.size() - 3;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];
    const auto& c3 = candles[idx + 2];

    if (c1.isBearish() && c2.isBullish() && c3.isBearish()) {
        PatternMatch match;
        match.pattern = CandlePattern::RGR;
        match.candle_indices = {idx, idx + 1, idx + 2};
        match.confidence = 0.8;
        match.detected_at = c3.timestamp;
        return match;
    }

    return std::nullopt;
}

// GRG Pattern: Green-Red-Green
std::optional<PatternMatch> PatternRecognizer::detectGRG(const std::vector<Candle>& candles) const {
    if (candles.size() < 3) return std::nullopt;

    int idx = candles.size() - 3;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];
    const auto& c3 = candles[idx + 2];

    if (c1.isBullish() && c2.isBearish() && c3.isBullish()) {
        PatternMatch match;
        match.pattern = CandlePattern::GRG;
        match.candle_indices = {idx, idx + 1, idx + 2};
        match.confidence = 0.8;
        match.detected_at = c3.timestamp;
        return match;
    }

    return std::nullopt;
}

// GR Pattern: Green-Red
std::optional<PatternMatch> PatternRecognizer::detectGR(const std::vector<Candle>& candles) const {
    if (candles.size() < 2) return std::nullopt;

    int idx = candles.size() - 2;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];

    if (c1.isBullish() && c2.isBearish()) {
        PatternMatch match;
        match.pattern = CandlePattern::GR;
        match.candle_indices = {idx, idx + 1};
        match.confidence = 0.7;
        match.detected_at = c2.timestamp;
        return match;
    }

    return std::nullopt;
}

// RG Pattern: Red-Green
std::optional<PatternMatch> PatternRecognizer::detectRG(const std::vector<Candle>& candles) const {
    if (candles.size() < 2) return std::nullopt;

    int idx = candles.size() - 2;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];

    if (c1.isBearish() && c2.isBullish()) {
        PatternMatch match;
        match.pattern = CandlePattern::RG;
        match.candle_indices = {idx, idx + 1};
        match.confidence = 0.7;
        match.detected_at = c2.timestamp;
        return match;
    }

    return std::nullopt;
}

// GGR Pattern: Green-Green-Red
std::optional<PatternMatch> PatternRecognizer::detectGGR(const std::vector<Candle>& candles) const {
    if (candles.size() < 3) return std::nullopt;

    int idx = candles.size() - 3;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];
    const auto& c3 = candles[idx + 2];

    if (c1.isBullish() && c2.isBullish() && c3.isBearish()) {
        PatternMatch match;
        match.pattern = CandlePattern::GGR;
        match.candle_indices = {idx, idx + 1, idx + 2};
        match.confidence = 0.75;
        match.detected_at = c3.timestamp;
        return match;
    }

    return std::nullopt;
}

// RRG Pattern: Red-Red-Green
std::optional<PatternMatch> PatternRecognizer::detectRRG(const std::vector<Candle>& candles) const {
    if (candles.size() < 3) return std::nullopt;

    int idx = candles.size() - 3;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];
    const auto& c3 = candles[idx + 2];

    if (c1.isBearish() && c2.isBearish() && c3.isBullish()) {
        PatternMatch match;
        match.pattern = CandlePattern::RRG;
        match.candle_indices = {idx, idx + 1, idx + 2};
        match.confidence = 0.75;
        match.detected_at = c3.timestamp;
        return match;
    }

    return std::nullopt;
}

// Bullish Engulfing
std::optional<PatternMatch> PatternRecognizer::detectEngulfingBullish(const std::vector<Candle>& candles) const {
    if (candles.size() < 2) return std::nullopt;

    int idx = candles.size() - 2;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];

    if (c1.isBearish() && c2.isBullish() &&
        c2.open < c1.close && c2.close > c1.open) {
        PatternMatch match;
        match.pattern = CandlePattern::ENGULFING_BULLISH;
        match.candle_indices = {idx, idx + 1};
        match.confidence = 0.85;
        match.detected_at = c2.timestamp;
        return match;
    }

    return std::nullopt;
}

// Bearish Engulfing
std::optional<PatternMatch> PatternRecognizer::detectEngulfingBearish(const std::vector<Candle>& candles) const {
    if (candles.size() < 2) return std::nullopt;

    int idx = candles.size() - 2;
    const auto& c1 = candles[idx];
    const auto& c2 = candles[idx + 1];

    if (c1.isBullish() && c2.isBearish() &&
        c2.open > c1.close && c2.close < c1.open) {
        PatternMatch match;
        match.pattern = CandlePattern::ENGULFING_BEARISH;
        match.candle_indices = {idx, idx + 1};
        match.confidence = 0.85;
        match.detected_at = c2.timestamp;
        return match;
    }

    return std::nullopt;
}

// Hammer
std::optional<PatternMatch> PatternRecognizer::detectHammer(const std::vector<Candle>& candles) const {
    if (candles.empty()) return std::nullopt;

    const auto& c = candles.back();
    int idx = candles.size() - 1;

    // Hammer: small body, long lower shadow, little/no upper shadow
    double body_size = c.body();
    double lower_shadow = c.lowerShadow();
    double upper_shadow = c.upperShadow();

    if (lower_shadow > 2 * body_size && upper_shadow < body_size * 0.3) {
        PatternMatch match;
        match.pattern = CandlePattern::HAMMER;
        match.candle_indices = {idx};
        match.confidence = 0.75;
        match.detected_at = c.timestamp;
        return match;
    }

    return std::nullopt;
}

// Shooting Star
std::optional<PatternMatch> PatternRecognizer::detectShootingStar(const std::vector<Candle>& candles) const {
    if (candles.empty()) return std::nullopt;

    const auto& c = candles.back();
    int idx = candles.size() - 1;

    // Shooting star: small body, long upper shadow, little/no lower shadow
    double body_size = c.body();
    double lower_shadow = c.lowerShadow();
    double upper_shadow = c.upperShadow();

    if (upper_shadow > 2 * body_size && lower_shadow < body_size * 0.3) {
        PatternMatch match;
        match.pattern = CandlePattern::SHOOTING_STAR;
        match.candle_indices = {idx};
        match.confidence = 0.75;
        match.detected_at = c.timestamp;
        return match;
    }

    return std::nullopt;
}

// Doji
std::optional<PatternMatch> PatternRecognizer::detectDoji(const std::vector<Candle>& candles) const {
    if (candles.empty()) return std::nullopt;

    const auto& c = candles.back();
    int idx = candles.size() - 1;

    // Doji: very small body (open ≈ close)
    double body_size = c.body();
    double range = c.range();

    if (body_size < range * 0.1) {
        PatternMatch match;
        match.pattern = CandlePattern::DOJI;
        match.candle_indices = {idx};
        match.confidence = 0.8;
        match.detected_at = c.timestamp;
        return match;
    }

    return std::nullopt;
}

// ============= FibonacciCalculator Implementation =============

double FibonacciCalculator::getPoint(const Candle& candle, const std::string& point_type) const {
    if (point_type == "high") return candle.high;
    if (point_type == "low") return candle.low;
    if (point_type == "close") return candle.close;
    if (point_type == "open") return candle.open;
    return candle.close;  // Default
}

double FibonacciCalculator::getFibLevelPrice(double high, double low, FibLevel level) {
    double diff = high - low;
    double ratio = static_cast<double>(static_cast<int>(level)) / 1000.0;
    return high - (diff * ratio);
}

FibonacciResult FibonacciCalculator::calculate(
    const std::vector<Candle>& candles,
    int candle1_index,
    const std::string& point1_type,
    int candle2_index,
    const std::string& point2_type
) const {
    FibonacciResult result;

    if (candle1_index < 0 || candle1_index >= candles.size() ||
        candle2_index < 0 || candle2_index >= candles.size()) {
        spdlog::error("Invalid candle indices");
        return result;
    }

    double point1 = getPoint(candles[candle1_index], point1_type);
    double point2 = getPoint(candles[candle2_index], point2_type);

    // Determine high and low
    if (point1 > point2) {
        result.high_point = point1;
        result.low_point = point2;
        result.high_candle_index = candle1_index;
        result.low_candle_index = candle2_index;
        result.is_uptrend = false;  // High came after low
    } else {
        result.high_point = point2;
        result.low_point = point1;
        result.high_candle_index = candle2_index;
        result.low_candle_index = candle1_index;
        result.is_uptrend = true;  // Low came before high
    }

    // Calculate all Fibonacci levels
    std::vector<FibLevel> fib_levels = {
        FibLevel::FIB_0_0, FibLevel::FIB_23_6, FibLevel::FIB_38_2,
        FibLevel::FIB_50_0, FibLevel::FIB_61_8, FibLevel::FIB_78_6,
        FibLevel::FIB_100_0
    };

    for (const auto& level : fib_levels) {
        double price = getFibLevelPrice(result.high_point, result.low_point, level);
        result.levels.emplace_back(price, level);
    }

    return result;
}

FibonacciResult FibonacciCalculator::calculateFromPattern(
    const std::vector<Candle>& candles,
    const PatternMatch& pattern,
    const std::string& point1_type,
    const std::string& point2_type
) const {
    if (pattern.candle_indices.size() < 2) {
        spdlog::error("Pattern must have at least 2 candles");
        return FibonacciResult{};
    }

    return calculate(
        candles,
        pattern.candle_indices[0],
        point1_type,
        pattern.candle_indices[1],
        point2_type
    );
}

bool FibonacciCalculator::isPriceNearLevel(
    double price,
    const FibonacciResult& fib_result,
    FibLevel target_level,
    double tolerance_percent
) const {
    auto level_price = fib_result.getLevelPrice(target_level);
    if (!level_price) return false;

    double diff = std::abs(price - *level_price);
    double tolerance = (*level_price) * (tolerance_percent / 100.0);

    return diff <= tolerance;
}

// ============= PatternFibonacciIndicator Implementation =============

bool PatternFibonacciIndicator::evaluateCondition(
    const std::vector<Candle>& candles,
    const Condition& condition,
    double current_price
) const {
    auto result = evaluateWithDetails(candles, condition, current_price);
    return result.condition_met;
}

PatternFibonacciIndicator::EvaluationResult PatternFibonacciIndicator::evaluateWithDetails(
    const std::vector<Candle>& candles,
    const Condition& condition,
    double current_price
) const {
    EvaluationResult result;
    result.condition_met = false;

    // Step 1: Detect pattern
    auto pattern_match = pattern_recognizer_.detectPattern(candles, condition.pattern);
    if (!pattern_match) {
        result.reason = "Pattern not detected";
        return result;
    }

    result.pattern_match = pattern_match;

    // Step 2: Parse candle indices from point types
    // Format: "1_candle_high" means candle 1 (first in pattern), high point
    auto parse_point = [&](const std::string& point_str) -> std::pair<int, std::string> {
        size_t underscore_pos = point_str.find('_');
        if (underscore_pos == std::string::npos) return {0, "close"};

        int candle_num = std::stoi(point_str.substr(0, underscore_pos));
        std::string rest = point_str.substr(underscore_pos + 1);

        // Extract point type (high/low/close/open)
        size_t second_underscore = rest.find('_');
        std::string point_type = rest.substr(second_underscore + 1);

        return {candle_num - 1, point_type};  // Convert to 0-indexed
    };

    auto [candle1_offset, point1_type] = parse_point(condition.point1_type);
    auto [candle2_offset, point2_type] = parse_point(condition.point2_type);

    // Get actual candle indices
    int candle1_idx = pattern_match->candle_indices[candle1_offset];
    int candle2_idx = pattern_match->candle_indices[candle2_offset];

    // Step 3: Calculate Fibonacci
    auto fib_result = fib_calculator_.calculate(
        candles, candle1_idx, point1_type, candle2_idx, point2_type
    );
    result.fib_result = fib_result;

    // Step 4: Check condition
    auto target_price = fib_result.getLevelPrice(condition.target_level);
    if (!target_price) {
        result.reason = "Failed to get Fibonacci level price";
        return result;
    }

    // Evaluate comparison
    bool comparison_result = false;
    if (condition.comparison == ">") {
        comparison_result = current_price > *target_price;
    } else if (condition.comparison == "<") {
        comparison_result = current_price < *target_price;
    } else if (condition.comparison == ">=") {
        comparison_result = current_price >= *target_price;
    } else if (condition.comparison == "<=") {
        comparison_result = current_price <= *target_price;
    } else if (condition.comparison == "==") {
        comparison_result = fib_calculator_.isPriceNearLevel(
            current_price, fib_result, condition.target_level, condition.tolerance
        );
    }

    result.condition_met = comparison_result;
    result.reason = comparison_result ? "Condition met" : "Condition not met";

    return result;
}

} // namespace hftbot
