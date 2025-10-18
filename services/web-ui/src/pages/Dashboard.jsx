import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { TrendingUp, TrendingDown, Activity, DollarSign } from 'lucide-react';
import { stockService } from '../services/api';

const StatCard = ({ title, value, change, icon: Icon, trend }) => (
  <div className="bg-white rounded-lg border border-gray-200 p-6">
    <div className="flex items-center justify-between mb-4">
      <span className="text-sm font-medium text-gray-600">{title}</span>
      <div className="w-10 h-10 bg-gray-50 rounded-lg flex items-center justify-center">
        <Icon className="w-5 h-5 text-gray-600" />
      </div>
    </div>
    <div className="space-y-1">
      <h3 className="text-2xl font-semibold text-gray-900">{value}</h3>
      {change && (
        <div className="flex items-center space-x-1">
          {trend === 'up' ? (
            <TrendingUp className="w-4 h-4 text-green-600" />
          ) : (
            <TrendingDown className="w-4 h-4 text-red-600" />
          )}
          <span className={`text-sm font-medium ${trend === 'up' ? 'text-green-600' : 'text-red-600'}`}>
            {change}
          </span>
          <span className="text-sm text-gray-500">vs last week</span>
        </div>
      )}
    </div>
  </div>
);

const Dashboard = () => {
  const navigate = useNavigate();
  const [trendingStocks, setTrendingStocks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTrendingStocks();
  }, []);

  const loadTrendingStocks = async () => {
    try {
      const response = await stockService.getTrendingStocks(5, 1000000, 2.0);
      if (response.success && response.stocks) {
        setTrendingStocks(response.stocks);
      }
    } catch (error) {
      console.error('Failed to load trending stocks:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Portfolio"
          value="$124,582"
          change="+12.5%"
          icon={DollarSign}
          trend="up"
        />
        <StatCard
          title="Active Strategies"
          value="3"
          change="+1"
          icon={Activity}
          trend="up"
        />
        <StatCard
          title="Win Rate"
          value="68%"
          change="+5.2%"
          icon={TrendingUp}
          trend="up"
        />
        <StatCard
          title="Daily P&L"
          value="$2,450"
          change="+8.3%"
          icon={DollarSign}
          trend="up"
        />
      </div>

      {/* Trending Stocks */}
      <div className="bg-white rounded-lg border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Trending Stocks</h3>
        </div>
        <div className="p-6">
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
          ) : (
            <div className="space-y-4">
              {trendingStocks.map((stock, index) => (
                <div key={index} className="flex items-center justify-between p-4 rounded-lg hover:bg-gray-50 transition-colors">
                  <div className="flex items-center space-x-4">
                    <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                      <span className="text-sm font-semibold text-blue-600">{stock.symbol}</span>
                    </div>
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">{stock.name}</h4>
                      <p className="text-xs text-gray-500">{stock.sector}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold text-gray-900">
                      ${stock.price?.toFixed(2) || 'N/A'}
                    </p>
                    {stock.change_percent && (
                      <p className={`text-xs font-medium ${stock.change_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {stock.change_percent >= 0 ? '+' : ''}{stock.change_percent.toFixed(2)}%
                      </p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <button
          onClick={() => navigate('/analysis')}
          className="bg-white rounded-lg border border-gray-200 p-6 hover:border-blue-300 hover:shadow-sm transition-all cursor-pointer text-left"
        >
          <h4 className="text-base font-semibold text-gray-900 mb-2">Analyze Stock</h4>
          <p className="text-sm text-gray-600">Get AI-powered analysis and sentiment</p>
        </button>
        <button
          onClick={() => navigate('/strategies')}
          className="bg-white rounded-lg border border-gray-200 p-6 hover:border-blue-300 hover:shadow-sm transition-all cursor-pointer text-left"
        >
          <h4 className="text-base font-semibold text-gray-900 mb-2">Build Strategy</h4>
          <p className="text-sm text-gray-600">Create and test trading strategies</p>
        </button>
        <button
          onClick={() => navigate('/backtest')}
          className="bg-white rounded-lg border border-gray-200 p-6 hover:border-blue-300 hover:shadow-sm transition-all cursor-pointer text-left"
        >
          <h4 className="text-base font-semibold text-gray-900 mb-2">Run Backtest</h4>
          <p className="text-sm text-gray-600">Test strategies on historical data</p>
        </button>
      </div>
    </div>
  );
};

export default Dashboard;