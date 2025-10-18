import React from 'react';
import { TrendingUp, TrendingDown, DollarSign, Activity, Building2, Calendar } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

const MarketDataCard = ({ data }) => {
  if (!data || !data.success) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Market data not available</p>
      </div>
    );
  }

  const { symbol, data: marketData } = data;

  const formatNumber = (num) => {
    if (!num) return 'N/A';
    if (num >= 1e12) return (num / 1e12).toFixed(1) + 'T';
    if (num >= 1e9) return (num / 1e9).toFixed(1) + 'B';
    if (num >= 1e6) return (num / 1e6).toFixed(1) + 'M';
    if (num >= 1e3) return (num / 1e3).toFixed(1) + 'K';
    return num.toLocaleString();
  };

  const getChangeColor = (changePercent) => {
    if (changePercent === undefined || changePercent === null) return 'text-gray-500';
    return changePercent >= 0 ? 'text-green-600' : 'text-red-600';
  };

  const getChangeIcon = (changePercent) => {
    if (changePercent === undefined || changePercent === null) {
      return <Activity className="w-5 h-5 text-gray-400" />;
    }
    return changePercent >= 0 ?
      <TrendingUp className="w-5 h-5 text-green-500" /> :
      <TrendingDown className="w-5 h-5 text-red-500" />;
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-xl font-bold text-gray-900">{symbol}</h3>
          <p className="text-sm text-gray-500">Real-time Market Data</p>
        </div>
        {marketData.timestamp && (
          <div className="flex items-center space-x-1 text-xs text-gray-500">
            <Calendar className="w-4 h-4" />
            <span>
              {formatDistanceToNow(new Date(marketData.timestamp), { addSuffix: true })}
            </span>
          </div>
        )}
      </div>

      {/* Main Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {/* Current Price */}
        {marketData.price && (
          <div className="bg-primary-50 border border-primary-200 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <DollarSign className="w-5 h-5 text-primary-500" />
              <span className="text-sm font-medium text-primary-700">Current Price</span>
            </div>
            <div className="text-2xl font-bold text-primary-900">
              ${marketData.price.toFixed(2)}
            </div>
          </div>
        )}

        {/* Price Change */}
        {marketData.change_percent !== undefined && (
          <div className={`rounded-lg p-4 border ${
            marketData.change_percent >= 0
              ? 'bg-green-50 border-green-200'
              : 'bg-red-50 border-red-200'
          }`}>
            <div className="flex items-center space-x-2 mb-2">
              {getChangeIcon(marketData.change_percent)}
              <span className={`text-sm font-medium ${
                marketData.change_percent >= 0 ? 'text-green-700' : 'text-red-700'
              }`}>
                Price Change
              </span>
            </div>
            <div className={`text-2xl font-bold ${getChangeColor(marketData.change_percent)}`}>
              {marketData.change_percent >= 0 ? '+' : ''}{marketData.change_percent.toFixed(2)}%
            </div>
          </div>
        )}

        {/* Volume */}
        {marketData.volume && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Activity className="w-5 h-5 text-blue-500" />
              <span className="text-sm font-medium text-blue-700">Volume</span>
            </div>
            <div className="text-2xl font-bold text-blue-900">
              {formatNumber(marketData.volume)}
            </div>
          </div>
        )}

        {/* Market Cap */}
        {marketData.market_cap && (
          <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Building2 className="w-5 h-5 text-purple-500" />
              <span className="text-sm font-medium text-purple-700">Market Cap</span>
            </div>
            <div className="text-2xl font-bold text-purple-900">
              ${formatNumber(marketData.market_cap)}
            </div>
          </div>
        )}
      </div>

      {/* Additional Details */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Price Summary */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-900 mb-3">Price Summary</h4>
          <div className="space-y-2 text-sm">
            {marketData.price && (
              <div className="flex justify-between">
                <span className="text-gray-600">Current Price:</span>
                <span className="font-medium">${marketData.price.toFixed(2)}</span>
              </div>
            )}
            {marketData.change_percent !== undefined && (
              <div className="flex justify-between">
                <span className="text-gray-600">Change (%):</span>
                <span className={`font-medium ${getChangeColor(marketData.change_percent)}`}>
                  {marketData.change_percent >= 0 ? '+' : ''}{marketData.change_percent.toFixed(2)}%
                </span>
              </div>
            )}
          </div>
        </div>

        {/* Trading Summary */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-900 mb-3">Trading Summary</h4>
          <div className="space-y-2 text-sm">
            {marketData.volume && (
              <div className="flex justify-between">
                <span className="text-gray-600">Volume:</span>
                <span className="font-medium">{formatNumber(marketData.volume)}</span>
              </div>
            )}
            {marketData.market_cap && (
              <div className="flex justify-between">
                <span className="text-gray-600">Market Cap:</span>
                <span className="font-medium">${formatNumber(marketData.market_cap)}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="mt-4 pt-4 border-t border-gray-200 text-center">
        <p className="text-xs text-gray-500">
          Data provided by YFinance • Real-time market data
        </p>
      </div>
    </div>
  );
};

export default MarketDataCard;