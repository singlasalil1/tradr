import React, { useState, useEffect } from 'react';
import { TrendingUp, TrendingDown, Activity, RefreshCw } from 'lucide-react';
import axios from 'axios';

const STOCK_API_URL = import.meta.env.VITE_STOCK_API_URL || 'http://localhost:8002';

const FibonacciLevels = ({ symbol, onLevelSelect }) => {
  const [loading, setLoading] = useState(false);
  const [fibData, setFibData] = useState(null);
  const [error, setError] = useState(null);
  const [period, setPeriod] = useState('1mo');
  const [showPatterns, setShowPatterns] = useState(true);

  const fetchFibonacciLevels = async () => {
    if (!symbol) return;

    setLoading(true);
    setError(null);

    try {
      const response = await axios.get(`${STOCK_API_URL}/fibonacci/${symbol}`, {
        params: { period }
      });

      if (response.data.success) {
        setFibData(response.data.data);
      } else {
        setError('Failed to fetch Fibonacci levels');
      }
    } catch (err) {
      console.error('Error fetching Fibonacci levels:', err);
      setError(err.response?.data?.detail || 'Failed to fetch Fibonacci levels');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (symbol) {
      fetchFibonacciLevels();
    }
  }, [symbol]);

  const handleRefresh = () => {
    fetchFibonacciLevels();
  };

  const getFibLevelColor = (levelName) => {
    const colorMap = {
      '0.0': 'bg-red-500',
      '23.6': 'bg-orange-500',
      '38.2': 'bg-yellow-500',
      '50.0': 'bg-blue-500',
      '61.8': 'bg-green-500',
      '78.6': 'bg-teal-500',
      '100.0': 'bg-purple-500',
      '161.8': 'bg-pink-500',
      '261.8': 'bg-indigo-500'
    };
    return colorMap[levelName] || 'bg-gray-500';
  };

  const getPatternIcon = (patternType) => {
    if (patternType?.includes('triangle')) return '▲';
    if (patternType === 'head_and_shoulders') return '⌒';
    if (patternType?.includes('double')) return '⚏';
    return '◆';
  };

  if (!symbol) {
    return (
      <div className="bg-gray-50 rounded-lg p-6 text-center text-gray-500">
        <Activity className="w-8 h-8 mx-auto mb-2 text-gray-400" />
        <p>Enter a symbol to view Fibonacci levels</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6 text-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
        <p className="text-sm text-gray-600">Calculating Fibonacci levels...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 rounded-lg border border-red-200 p-6">
        <p className="text-red-600 text-sm">{error}</p>
        <button
          onClick={handleRefresh}
          className="mt-2 text-sm text-red-700 hover:text-red-800 underline"
        >
          Try again
        </button>
      </div>
    );
  }

  if (!fibData) return null;

  const { fibonacci_levels, nearest_fibonacci, swing_high, swing_low, trend, detected_patterns, current_price } = fibData;

  // Sort Fibonacci levels
  const fibLevels = Object.entries(fibonacci_levels || {})
    .filter(([key]) => key.startsWith('fib_'))
    .sort((a, b) => b[1] - a[1]); // Sort descending

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-gray-900 flex items-center space-x-2">
          <Activity className="w-5 h-5" />
          <span>Fibonacci Levels - {symbol}</span>
        </h3>
        <div className="flex items-center space-x-2">
          <select
            value={period}
            onChange={(e) => {
              setPeriod(e.target.value);
              setTimeout(fetchFibonacciLevels, 100);
            }}
            className="text-sm border border-gray-300 rounded px-2 py-1"
          >
            <option value="1wk">1 Week</option>
            <option value="1mo">1 Month</option>
            <option value="3mo">3 Months</option>
            <option value="6mo">6 Months</option>
            <option value="1y">1 Year</option>
          </select>
          <button
            onClick={handleRefresh}
            className="p-1 hover:bg-gray-100 rounded"
            title="Refresh"
          >
            <RefreshCw className="w-4 h-4 text-gray-600" />
          </button>
        </div>
      </div>

      {/* Current Price & Trend */}
      <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-gray-600 mb-1">Current Price</p>
            <p className="text-2xl font-bold text-gray-900">₹{current_price?.toFixed(2)}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600 mb-1">Trend</p>
            <div className={`inline-flex items-center space-x-1 px-3 py-1 rounded-full ${
              trend === 'uptrend' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
            }`}>
              {trend === 'uptrend' ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
              <span className="text-sm font-medium capitalize">{trend}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Swing Points */}
      <div className="grid grid-cols-2 gap-3">
        <div className="bg-red-50 border border-red-200 rounded-lg p-3">
          <p className="text-xs text-red-600 mb-1">Swing High</p>
          <p className="text-lg font-bold text-red-700">₹{swing_high?.price?.toFixed(2)}</p>
          <p className="text-xs text-red-500 mt-1">{swing_high?.timestamp?.split('T')[0]}</p>
        </div>
        <div className="bg-green-50 border border-green-200 rounded-lg p-3">
          <p className="text-xs text-green-600 mb-1">Swing Low</p>
          <p className="text-lg font-bold text-green-700">₹{swing_low?.price?.toFixed(2)}</p>
          <p className="text-xs text-green-500 mt-1">{swing_low?.timestamp?.split('T')[0]}</p>
        </div>
      </div>

      {/* Fibonacci Levels */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h4 className="text-sm font-semibold text-gray-900 mb-3">Retracement Levels</h4>
        <div className="space-y-2">
          {fibLevels.map(([key, value]) => {
            const levelName = key.replace('fib_', '');
            const isNear = nearest_fibonacci?.level === levelName;
            const distanceFromCurrent = Math.abs(value - current_price);
            const percentDistance = ((distanceFromCurrent / current_price) * 100).toFixed(2);

            return (
              <div
                key={key}
                onClick={() => onLevelSelect && onLevelSelect({ level: levelName, price: value })}
                className={`flex items-center justify-between p-2 rounded-lg cursor-pointer transition-all ${
                  isNear ? 'bg-blue-50 border-2 border-blue-300' : 'hover:bg-gray-50 border border-gray-200'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <div className={`w-2 h-8 rounded ${getFibLevelColor(levelName)}`}></div>
                  <div>
                    <p className={`text-sm font-semibold ${isNear ? 'text-blue-700' : 'text-gray-900'}`}>
                      {levelName}%
                    </p>
                    {isNear && (
                      <p className="text-xs text-blue-600">← Nearest level ({percentDistance}% away)</p>
                    )}
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm font-mono font-semibold text-gray-900">₹{value.toFixed(2)}</p>
                  <p className={`text-xs ${value > current_price ? 'text-red-600' : 'text-green-600'}`}>
                    {value > current_price ? '+' : ''}{(value - current_price).toFixed(2)}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Detected Patterns */}
      {showPatterns && detected_patterns && detected_patterns.length > 0 && (
        <div className="bg-purple-50 rounded-lg border border-purple-200 p-4">
          <h4 className="text-sm font-semibold text-purple-900 mb-3 flex items-center justify-between">
            <span>Detected Patterns ({detected_patterns.length})</span>
            <button
              onClick={() => setShowPatterns(false)}
              className="text-xs text-purple-600 hover:text-purple-700"
            >
              Hide
            </button>
          </h4>
          <div className="space-y-2">
            {detected_patterns.map((pattern, idx) => (
              <div
                key={idx}
                className="bg-white rounded-lg p-3 border border-purple-200"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-2">
                    <span className="text-2xl">{getPatternIcon(pattern.pattern)}</span>
                    <div>
                      <p className="text-sm font-semibold text-gray-900 capitalize">
                        {pattern.pattern.replace(/_/g, ' ')}
                      </p>
                      {pattern.neckline && (
                        <p className="text-xs text-gray-600 mt-1">
                          Neckline: ₹{pattern.neckline.toFixed(2)}
                        </p>
                      )}
                    </div>
                  </div>
                  <div className="bg-purple-100 px-2 py-1 rounded">
                    <p className="text-xs font-medium text-purple-700">
                      {(pattern.confidence * 100).toFixed(0)}% confidence
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* No patterns detected */}
      {(!detected_patterns || detected_patterns.length === 0) && (
        <div className="bg-gray-50 rounded-lg p-4 text-center text-sm text-gray-600">
          No chart patterns detected in this timeframe
        </div>
      )}
    </div>
  );
};

export default FibonacciLevels;
