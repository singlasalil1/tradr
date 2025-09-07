#include "strategies/ema_crossover_strategy.hpp"
#include <spdlog/sinks/stdout_color_sinks.h>

namespace hftbot {

EmaCrossoverStrategy::EmaCrossoverStrategy(int fast_period, int slow_period)
    : fast_period_(fast_period),
      slow_period_(slow_period),
      fast_ema_(fast_period),
      slow_ema_(slow_period) {
    
    // Initialize logger
    logger_ = spdlog::stdout_color_mt("EmaCrossoverStrategy");
    logger_->info("Initialized EMA Crossover Strategy: EMA{} / EMA{}", 
                 fast_period_, slow_period_);
}

int EmaCrossoverStrategy::on_tick(Price price, Timestamp timestamp) {
    // Store previous values
    last_fast_ = fast_ema_.is_ready() ? fast_ema_.value() : 0.0;
    last_slow_ = slow_ema_.is_ready() ? slow_ema_.value() : 0.0;
    
    // Update indicators
    fast_ema_.update(price, timestamp);
    slow_ema_.update(price, timestamp);
    
    // Check for crossover only if both EMAs are ready
    if (is_ready()) {
        double fast = fast_ema_.value();
        double slow = slow_ema_.value();
        
        // Check for bullish crossover (fast crosses above slow)
        if (last_fast_ <= last_slow_ && fast > slow) {
            logger_->info("Bullish crossover detected: EMA{} ({}) > EMA{} ({})",
                        fast_period_, fast, slow_period_, slow);
            return 1; // Buy signal
        }
        // Check for bearish crossover (fast crosses below slow)
        else if (last_fast_ >= last_slow_ && fast < slow) {
            logger_->info("Bearish crossover detected: EMA{} ({}) < EMA{} ({})",
                        fast_period_, fast, slow_period_, slow);
            return -1; // Sell signal
        }
    }
    
    return 0; // No signal
}

bool EmaCrossoverStrategy::is_ready() const {
    return fast_ema_.is_ready() && slow_ema_.is_ready();
}

void EmaCrossoverStrategy::reset() {
    fast_ema_.reset();
    slow_ema_.reset();
    last_fast_ = 0.0;
    last_slow_ = 0.0;
    logger_->info("Strategy reset");
}

} // namespace hftbot
