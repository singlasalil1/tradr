"""
Fibonacci Retracement and Pattern Recognition Service
Calculates Fibonacci levels and detects chart patterns
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import pandas as pd

# Standard Fibonacci ratios
FIB_RATIOS = {
    '0.0': 0.0,
    '23.6': 0.236,
    '38.2': 0.382,
    '50.0': 0.500,
    '61.8': 0.618,
    '78.6': 0.786,
    '100.0': 1.0,
    '161.8': 1.618,
    '261.8': 2.618
}

class FibonacciService:
    """Service for calculating Fibonacci retracement levels"""

    @staticmethod
    def calculate_levels(high: float, low: float, direction: str = 'uptrend') -> Dict[str, float]:
        """
        Calculate Fibonacci retracement levels between two points

        Args:
            high: Higher price point
            low: Lower price point
            direction: 'uptrend' or 'downtrend'

        Returns:
            Dictionary of Fibonacci levels
        """
        diff = high - low
        levels = {}

        if direction == 'uptrend':
            # For uptrend, calculate retracements from high
            for name, ratio in FIB_RATIOS.items():
                levels[f'fib_{name}'] = high - (diff * ratio)
        else:
            # For downtrend, calculate extensions from low
            for name, ratio in FIB_RATIOS.items():
                levels[f'fib_{name}'] = low + (diff * ratio)

        levels['swing_high'] = high
        levels['swing_low'] = low
        levels['range'] = diff

        return levels

    @staticmethod
    def find_swing_points(prices: List[float], window: int = 5) -> Tuple[List[int], List[int]]:
        """
        Find swing highs and lows in price data

        Args:
            prices: List of price values
            window: Window size for swing detection

        Returns:
            Tuple of (swing_high_indices, swing_low_indices)
        """
        highs = []
        lows = []

        for i in range(window, len(prices) - window):
            # Check if current price is a swing high
            is_high = all(prices[i] >= prices[i-j] for j in range(1, window + 1))
            is_high = is_high and all(prices[i] >= prices[i+j] for j in range(1, window + 1))

            # Check if current price is a swing low
            is_low = all(prices[i] <= prices[i-j] for j in range(1, window + 1))
            is_low = is_low and all(prices[i] <= prices[i+j] for j in range(1, window + 1))

            if is_high:
                highs.append(i)
            if is_low:
                lows.append(i)

        return highs, lows

    @staticmethod
    def get_recent_swing(prices: List[float], timestamps: List[str], lookback: int = 50) -> Dict:
        """
        Get most recent significant swing high and low

        Args:
            prices: List of price values
            timestamps: List of timestamps
            lookback: Number of bars to look back

        Returns:
            Dictionary with swing high and low information
        """
        recent_prices = prices[-lookback:] if len(prices) > lookback else prices
        recent_times = timestamps[-lookback:] if len(timestamps) > lookback else timestamps

        high_idx = np.argmax(recent_prices)
        low_idx = np.argmin(recent_prices)

        return {
            'swing_high': {
                'price': float(recent_prices[high_idx]),
                'timestamp': recent_times[high_idx],
                'index': high_idx
            },
            'swing_low': {
                'price': float(recent_prices[low_idx]),
                'timestamp': recent_times[low_idx],
                'index': low_idx
            },
            'current_price': float(recent_prices[-1]),
            'trend': 'uptrend' if low_idx < high_idx else 'downtrend'
        }


class PatternRecognition:
    """Service for detecting chart patterns"""

    @staticmethod
    def detect_head_and_shoulders(prices: List[float], window: int = 20) -> Optional[Dict]:
        """
        Detect Head and Shoulders pattern

        Returns:
            Pattern details if detected, None otherwise
        """
        if len(prices) < window * 3:
            return None

        highs, lows = FibonacciService.find_swing_points(prices, window=5)

        if len(highs) < 3:
            return None

        # Look for three consecutive highs where middle is highest
        for i in range(len(highs) - 2):
            left_shoulder = prices[highs[i]]
            head = prices[highs[i + 1]]
            right_shoulder = prices[highs[i + 2]]

            # Head should be higher than both shoulders
            # Shoulders should be roughly equal (within 2%)
            if (head > left_shoulder and head > right_shoulder and
                abs(left_shoulder - right_shoulder) / left_shoulder < 0.02):

                return {
                    'pattern': 'head_and_shoulders',
                    'left_shoulder': {'index': highs[i], 'price': left_shoulder},
                    'head': {'index': highs[i + 1], 'price': head},
                    'right_shoulder': {'index': highs[i + 2], 'price': right_shoulder},
                    'neckline': (left_shoulder + right_shoulder) / 2,
                    'confidence': 0.8
                }

        return None

    @staticmethod
    def detect_double_top_bottom(prices: List[float], window: int = 10) -> Optional[Dict]:
        """
        Detect Double Top or Double Bottom pattern

        Returns:
            Pattern details if detected, None otherwise
        """
        if len(prices) < window * 2:
            return None

        highs, lows = FibonacciService.find_swing_points(prices, window=5)

        # Check for double top
        if len(highs) >= 2:
            for i in range(len(highs) - 1):
                first_top = prices[highs[i]]
                second_top = prices[highs[i + 1]]

                # Tops should be within 1% of each other
                if abs(first_top - second_top) / first_top < 0.01:
                    return {
                        'pattern': 'double_top',
                        'first_top': {'index': highs[i], 'price': first_top},
                        'second_top': {'index': highs[i + 1], 'price': second_top},
                        'neckline': min(prices[highs[i]:highs[i + 1]]),
                        'confidence': 0.75
                    }

        # Check for double bottom
        if len(lows) >= 2:
            for i in range(len(lows) - 1):
                first_bottom = prices[lows[i]]
                second_bottom = prices[lows[i + 1]]

                # Bottoms should be within 1% of each other
                if abs(first_bottom - second_bottom) / first_bottom < 0.01:
                    return {
                        'pattern': 'double_bottom',
                        'first_bottom': {'index': lows[i], 'price': first_bottom},
                        'second_bottom': {'index': lows[i + 1], 'price': second_bottom},
                        'neckline': max(prices[lows[i]:lows[i + 1]]),
                        'confidence': 0.75
                    }

        return None

    @staticmethod
    def detect_triangle(prices: List[float], window: int = 20) -> Optional[Dict]:
        """
        Detect Triangle patterns (ascending, descending, symmetric)

        Returns:
            Pattern details if detected, None otherwise
        """
        if len(prices) < window:
            return None

        highs, lows = FibonacciService.find_swing_points(prices, window=3)

        if len(highs) < 3 or len(lows) < 3:
            return None

        # Get recent swing points
        recent_highs = [prices[h] for h in highs[-3:]]
        recent_lows = [prices[l] for l in lows[-3:]]

        # Calculate slopes
        high_slope = (recent_highs[-1] - recent_highs[0]) / len(recent_highs)
        low_slope = (recent_lows[-1] - recent_lows[0]) / len(recent_lows)

        # Ascending triangle: flat top, rising bottom
        if abs(high_slope) < 0.01 and low_slope > 0.01:
            return {
                'pattern': 'ascending_triangle',
                'resistance': max(recent_highs),
                'support_slope': low_slope,
                'confidence': 0.7
            }

        # Descending triangle: falling top, flat bottom
        if high_slope < -0.01 and abs(low_slope) < 0.01:
            return {
                'pattern': 'descending_triangle',
                'support': min(recent_lows),
                'resistance_slope': high_slope,
                'confidence': 0.7
            }

        # Symmetric triangle: converging lines
        if high_slope < 0 and low_slope > 0:
            return {
                'pattern': 'symmetric_triangle',
                'apex_price': (recent_highs[-1] + recent_lows[-1]) / 2,
                'confidence': 0.65
            }

        return None

    @staticmethod
    def detect_all_patterns(prices: List[float]) -> List[Dict]:
        """
        Detect all available patterns

        Returns:
            List of detected patterns
        """
        patterns = []

        # Head and Shoulders
        hs_pattern = PatternRecognition.detect_head_and_shoulders(prices)
        if hs_pattern:
            patterns.append(hs_pattern)

        # Double Top/Bottom
        dt_pattern = PatternRecognition.detect_double_top_bottom(prices)
        if dt_pattern:
            patterns.append(dt_pattern)

        # Triangle
        tri_pattern = PatternRecognition.detect_triangle(prices)
        if tri_pattern:
            patterns.append(tri_pattern)

        return patterns


def calculate_fibonacci_with_pattern(
    symbol: str,
    ohlcv_data: List[Dict],
    pattern_name: Optional[str] = None
) -> Dict:
    """
    Calculate Fibonacci levels based on detected pattern or recent swing

    Args:
        symbol: Stock symbol
        ohlcv_data: List of OHLCV data dictionaries
        pattern_name: Optional specific pattern to look for

    Returns:
        Dictionary with Fibonacci levels and pattern information
    """
    if not ohlcv_data or len(ohlcv_data) < 10:
        return {'error': 'Insufficient data'}

    # Extract prices and timestamps
    prices = [float(bar.get('close', bar.get('c', 0))) for bar in ohlcv_data]
    timestamps = [bar.get('timestamp', bar.get('t', '')) for bar in ohlcv_data]

    # Detect patterns
    detected_patterns = PatternRecognition.detect_all_patterns(prices)

    # Get recent swing points
    swing_data = FibonacciService.get_recent_swing(prices, timestamps)

    # Calculate Fibonacci levels
    fib_levels = FibonacciService.calculate_levels(
        swing_data['swing_high']['price'],
        swing_data['swing_low']['price'],
        swing_data['trend']
    )

    # Find which Fibonacci level the current price is near
    current_price = swing_data['current_price']
    nearest_fib = None
    min_distance = float('inf')

    for level_name, level_price in fib_levels.items():
        if level_name.startswith('fib_'):
            distance = abs(current_price - level_price)
            if distance < min_distance:
                min_distance = distance
                nearest_fib = {
                    'level': level_name.replace('fib_', ''),
                    'price': level_price,
                    'distance_percent': (distance / current_price) * 100
                }

    return {
        'symbol': symbol,
        'current_price': current_price,
        'fibonacci_levels': fib_levels,
        'nearest_fibonacci': nearest_fib,
        'swing_high': swing_data['swing_high'],
        'swing_low': swing_data['swing_low'],
        'trend': swing_data['trend'],
        'detected_patterns': detected_patterns,
        'timestamp': datetime.now().isoformat()
    }
