#pragma once

#include <cmath>
#include <algorithm>

namespace hftbot {
namespace pricing {

/**
 * @brief Black-Scholes option pricing model
 */
class BlackScholes {
public:
    /**
     * @brief Calculate cumulative normal distribution
     */
    static double norm_cdf(double x) {
        return 0.5 * std::erfc(-x * M_SQRT1_2);
    }

    /**
     * @brief Calculate probability density function of normal distribution
     */
    static double norm_pdf(double x) {
        return (1.0 / std::sqrt(2.0 * M_PI)) * std::exp(-0.5 * x * x);
    }

    /**
     * @brief Calculate d1 parameter for Black-Scholes
     */
    static double calculate_d1(double S, double K, double r, double sigma, double T) {
        return (std::log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * std::sqrt(T));
    }

    /**
     * @brief Calculate d2 parameter for Black-Scholes
     */
    static double calculate_d2(double d1, double sigma, double T) {
        return d1 - sigma * std::sqrt(T);
    }

    /**
     * @brief Calculate call option price using Black-Scholes
     *
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate (annual)
     * @param sigma Volatility (annual)
     * @param T Time to expiration (in years)
     * @return Call option price
     */
    static double call_price(double S, double K, double r, double sigma, double T) {
        if (T <= 0.0) {
            return std::max(0.0, S - K);  // Intrinsic value at expiry
        }

        double d1 = calculate_d1(S, K, r, sigma, T);
        double d2 = calculate_d2(d1, sigma, T);

        double call = S * norm_cdf(d1) - K * std::exp(-r * T) * norm_cdf(d2);
        return std::max(0.0, call);
    }

    /**
     * @brief Calculate put option price using Black-Scholes
     *
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate (annual)
     * @param sigma Volatility (annual)
     * @param T Time to expiration (in years)
     * @return Put option price
     */
    static double put_price(double S, double K, double r, double sigma, double T) {
        if (T <= 0.0) {
            return std::max(0.0, K - S);  // Intrinsic value at expiry
        }

        double d1 = calculate_d1(S, K, r, sigma, T);
        double d2 = calculate_d2(d1, sigma, T);

        double put = K * std::exp(-r * T) * norm_cdf(-d2) - S * norm_cdf(-d1);
        return std::max(0.0, put);
    }

    /**
     * @brief Calculate option delta
     *
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate
     * @param sigma Volatility
     * @param T Time to expiration
     * @param is_call True for call, false for put
     * @return Delta value
     */
    static double delta(double S, double K, double r, double sigma, double T, bool is_call = true) {
        if (T <= 0.0) {
            if (is_call) {
                return S >= K ? 1.0 : 0.0;
            } else {
                return S <= K ? -1.0 : 0.0;
            }
        }

        double d1 = calculate_d1(S, K, r, sigma, T);

        if (is_call) {
            return norm_cdf(d1);
        } else {
            return norm_cdf(d1) - 1.0;  // Put delta is call delta - 1
        }
    }

    /**
     * @brief Calculate option gamma (same for calls and puts)
     *
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate
     * @param sigma Volatility
     * @param T Time to expiration
     * @return Gamma value
     */
    static double gamma(double S, double K, double r, double sigma, double T) {
        if (T <= 0.0) return 0.0;

        double d1 = calculate_d1(S, K, r, sigma, T);
        return norm_pdf(d1) / (S * sigma * std::sqrt(T));
    }

    /**
     * @brief Calculate option theta (time decay)
     *
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate
     * @param sigma Volatility
     * @param T Time to expiration
     * @param is_call True for call, false for put
     * @return Theta value (per year, divide by 365 for daily)
     */
    static double theta(double S, double K, double r, double sigma, double T, bool is_call = true) {
        if (T <= 0.0) return 0.0;

        double d1 = calculate_d1(S, K, r, sigma, T);
        double d2 = calculate_d2(d1, sigma, T);

        double term1 = -(S * norm_pdf(d1) * sigma) / (2.0 * std::sqrt(T));

        if (is_call) {
            double term2 = r * K * std::exp(-r * T) * norm_cdf(d2);
            return term1 - term2;
        } else {
            double term2 = r * K * std::exp(-r * T) * norm_cdf(-d2);
            return term1 + term2;
        }
    }

    /**
     * @brief Calculate option vega (sensitivity to volatility)
     *
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate
     * @param sigma Volatility
     * @param T Time to expiration
     * @return Vega value (per 1% change in volatility)
     */
    static double vega(double S, double K, double r, double sigma, double T) {
        if (T <= 0.0) return 0.0;

        double d1 = calculate_d1(S, K, r, sigma, T);
        return S * norm_pdf(d1) * std::sqrt(T) / 100.0;  // Divide by 100 for 1% change
    }

    /**
     * @brief Calculate option rho (sensitivity to interest rate)
     *
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate
     * @param sigma Volatility
     * @param T Time to expiration
     * @param is_call True for call, false for put
     * @return Rho value (per 1% change in interest rate)
     */
    static double rho(double S, double K, double r, double sigma, double T, bool is_call = true) {
        if (T <= 0.0) return 0.0;

        double d1 = calculate_d1(S, K, r, sigma, T);
        double d2 = calculate_d2(d1, sigma, T);

        if (is_call) {
            return K * T * std::exp(-r * T) * norm_cdf(d2) / 100.0;
        } else {
            return -K * T * std::exp(-r * T) * norm_cdf(-d2) / 100.0;
        }
    }

    /**
     * @brief Calculate implied volatility using Newton-Raphson method
     *
     * @param market_price Market price of option
     * @param S Current stock price
     * @param K Strike price
     * @param r Risk-free interest rate
     * @param T Time to expiration
     * @param is_call True for call, false for put
     * @param max_iterations Maximum iterations for convergence
     * @param tolerance Convergence tolerance
     * @return Implied volatility
     */
    static double implied_volatility(
        double market_price,
        double S,
        double K,
        double r,
        double T,
        bool is_call = true,
        int max_iterations = 100,
        double tolerance = 1e-5
    ) {
        if (T <= 0.0) return 0.0;

        // Initial guess
        double sigma = 0.3;  // 30% volatility

        for (int i = 0; i < max_iterations; ++i) {
            double price = is_call ? call_price(S, K, r, sigma, T) : put_price(S, K, r, sigma, T);
            double vega_val = vega(S, K, r, sigma, T);

            if (std::abs(vega_val) < 1e-10) break;  // Avoid division by zero

            double diff = market_price - price;

            if (std::abs(diff) < tolerance) {
                return sigma;
            }

            // Newton-Raphson update
            sigma = sigma + diff / (vega_val * 100.0);  // vega is per 1% change

            // Keep sigma in reasonable bounds
            sigma = std::max(0.01, std::min(sigma, 5.0));
        }

        return sigma;
    }

    /**
     * @brief Calculate all Greeks at once
     */
    struct Greeks {
        double delta;
        double gamma;
        double theta;
        double vega;
        double rho;
    };

    static Greeks calculate_greeks(double S, double K, double r, double sigma, double T, bool is_call = true) {
        Greeks greeks;
        greeks.delta = delta(S, K, r, sigma, T, is_call);
        greeks.gamma = gamma(S, K, r, sigma, T);
        greeks.theta = theta(S, K, r, sigma, T, is_call) / 365.0;  // Daily theta
        greeks.vega = vega(S, K, r, sigma, T);
        greeks.rho = rho(S, K, r, sigma, T, is_call);
        return greeks;
    }
};

} // namespace pricing
} // namespace hftbot
