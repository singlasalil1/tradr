import React, { useState } from 'react';
import { TrendingUp, TrendingDown, Building2, DollarSign, Activity, Eye, EyeOff } from 'lucide-react';

const StocksList = ({ data }) => {
  const [showDetails, setShowDetails] = useState(false);

  if (!data || !data.success) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Stock data not available</p>
      </div>
    );
  }

  const stocks = data.stocks || data.results || [];

  if (stocks.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
        <p className="text-gray-600">No stocks found</p>
      </div>
    );
  }

  const formatNumber = (num) => {
    if (!num) return 'N/A';
    if (num >= 1e12) return (num / 1e12).toFixed(1) + 'T';
    if (num >= 1e9) return (num / 1e9).toFixed(1) + 'B';
    if (num >= 1e6) return (num / 1e6).toFixed(1) + 'M';
    if (num >= 1e3) return (num / 1e3).toFixed(1) + 'K';
    return num.toString();
  };

  const formatPercent = (num) => {
    if (num === undefined || num === null) return 'N/A';
    return `${num >= 0 ? '+' : ''}${num.toFixed(2)}%`;
  };

  const getChangeColor = (changePercent) => {
    if (changePercent === undefined || changePercent === null) return 'text-gray-500';
    return changePercent >= 0 ? 'text-green-600' : 'text-red-600';
  };

  const getChangeIcon = (changePercent) => {
    if (changePercent === undefined || changePercent === null) return <Activity className="w-4 h-4 text-gray-400" />;
    return changePercent >= 0 ?
      <TrendingUp className="w-4 h-4 text-green-500" /> :
      <TrendingDown className="w-4 h-4 text-red-500" />;
  };

  // Sort stocks by price change if available
  const sortedStocks = [...stocks].sort((a, b) => {
    if (a.change_percent !== undefined && b.change_percent !== undefined) {
      return b.change_percent - a.change_percent;
    }
    return 0;
  });

  return (
    <div className="bg-white border border-gray-200 rounded-lg">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <div>
          <h3 className="font-semibold text-gray-900">
            {data.stocks ? 'Stock Results' : 'Search Results'}
          </h3>
          <p className="text-sm text-gray-500">{stocks.length} stocks found</p>
        </div>
        <button
          onClick={() => setShowDetails(!showDetails)}
          className="flex items-center space-x-1 text-sm text-gray-500 hover:text-gray-700"
        >
          {showDetails ? (
            <>
              <EyeOff className="w-4 h-4" />
              <span>Hide Details</span>
            </>
          ) : (
            <>
              <Eye className="w-4 h-4" />
              <span>Show Details</span>
            </>
          )}
        </button>
      </div>

      {/* Stocks List */}
      <div className="divide-y divide-gray-100">
        {sortedStocks.slice(0, 20).map((stock, index) => (
          <div key={index} className="p-4 hover:bg-gray-50 transition-colors">
            <div className="flex items-center justify-between">
              {/* Stock Info */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-3">
                  <div>
                    <h4 className="font-semibold text-gray-900">{stock.symbol}</h4>
                    <p className="text-sm text-gray-600 truncate max-w-xs">
                      {stock.name}
                    </p>
                  </div>
                </div>

                {showDetails && (
                  <div className="mt-2 grid grid-cols-2 sm:grid-cols-4 gap-2 text-sm">
                    {stock.sector && (
                      <div className="flex items-center space-x-1">
                        <Building2 className="w-4 h-4 text-gray-400" />
                        <span className="text-gray-600">{stock.sector}</span>
                      </div>
                    )}
                    {stock.exchange && (
                      <div className="text-gray-500">
                        Exchange: {stock.exchange}
                      </div>
                    )}
                    {stock.market_cap && (
                      <div className="text-gray-500">
                        Market Cap: ${formatNumber(stock.market_cap)}
                      </div>
                    )}
                    {stock.volume && (
                      <div className="text-gray-500">
                        Volume: {formatNumber(stock.volume)}
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* Price and Change */}
              <div className="text-right">
                {stock.price && (
                  <div className="flex items-center space-x-1 mb-1">
                    <DollarSign className="w-4 h-4 text-gray-400" />
                    <span className="font-semibold text-gray-900">
                      {stock.price.toFixed(2)}
                    </span>
                  </div>
                )}

                {stock.change_percent !== undefined && (
                  <div className={`flex items-center space-x-1 text-sm ${getChangeColor(stock.change_percent)}`}>
                    {getChangeIcon(stock.change_percent)}
                    <span className="font-medium">
                      {formatPercent(stock.change_percent)}
                    </span>
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Footer */}
      {stocks.length > 20 && (
        <div className="p-4 border-t border-gray-200 text-center text-sm text-gray-500">
          Showing top 20 of {stocks.length} results
        </div>
      )}

      {data.execution_time_ms && (
        <div className="px-4 pb-2 text-xs text-gray-400">
          Retrieved in {data.execution_time_ms.toFixed(0)}ms
        </div>
      )}
    </div>
  );
};

export default StocksList;