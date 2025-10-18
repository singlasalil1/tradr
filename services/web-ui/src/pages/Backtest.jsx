import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Play, Calendar, DollarSign, TrendingUp, TrendingDown, BarChart3, Rocket, Download, Search, Edit, Trash2, ExternalLink } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { hftService } from '../services/api';
import { getStrategies, deleteStrategy } from '../services/strategyService';
import { generateStrategyYAML } from '../utils/yamlGenerator';

const Backtest = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [backtestConfig, setBacktestConfig] = useState({
    startDate: '2024-01-01',
    endDate: '2024-12-31',
    initialCapital: 10000
  });

  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [savedStrategies, setSavedStrategies] = useState([]);
  const [selectedStrategy, setSelectedStrategy] = useState(null);
  const [strategyYaml, setStrategyYaml] = useState('');
  const [deployLoading, setDeployLoading] = useState(false);
  const [autoRun, setAutoRun] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [symbolFilter, setSymbolFilter] = useState('all');
  const [strategyTypeFilter, setStrategyTypeFilter] = useState('all'); // 'all', 'equity', 'options'

  useEffect(() => {
    // Load saved strategies
    const loadStrategies = async () => {
      const strategies = await getStrategies();
      setSavedStrategies(strategies || []);
    };
    loadStrategies();

    // Check if strategy was passed via navigation
    if (location.state?.selectedStrategy) {
      const strategy = location.state.selectedStrategy;
      setSelectedStrategy(strategy);

      // Update initial capital from strategy
      if (strategy.broker?.initial_capital) {
        setBacktestConfig(prev => ({
          ...prev,
          initialCapital: strategy.broker.initial_capital
        }));
      }

      // Generate YAML
      const yaml = generateStrategyYAML(strategy);
      setStrategyYaml(yaml);
      setAutoRun(true);
    }
  }, [location]);

  // Auto-run backtest when strategy is pre-selected
  useEffect(() => {
    if (autoRun && selectedStrategy && strategyYaml) {
      setAutoRun(false);
      // Small delay to ensure UI updates
      setTimeout(() => {
        handleRunBacktest();
      }, 500);
    }
  }, [autoRun, selectedStrategy, strategyYaml]);

  const handleRunBacktest = async () => {
    if (!selectedStrategy || !backtestConfig.startDate || !backtestConfig.endDate) {
      setError('Please select a strategy and fill in all required fields');
      return;
    }

    setLoading(true);
    setError(null);
    setResults(null);

    try {
      // Send YAML with backtest parameters to AI Analyzer service
      const backtestParams = {
        yaml_config: strategyYaml,
        symbol: selectedStrategy.symbol,
        strategy_type: selectedStrategy.type || 'ema_crossover',
        timeframe: '1d',
        start_date: backtestConfig.startDate,
        end_date: backtestConfig.endDate,
        initial_capital: parseFloat(backtestConfig.initialCapital),
        commission: 0.001
      };

      const response = await hftService.runBacktest(backtestParams);

      if (response.success) {
        setResults({
          totalReturn: response.total_return,
          sharpeRatio: response.sharpe_ratio,
          maxDrawdown: response.max_drawdown,
          winRate: response.win_rate,
          totalTrades: response.total_trades,
          profitFactor: response.profit_factor,
          avgWin: response.avg_win,
          avgLoss: response.avg_loss,
          finalValue: response.final_value,
          trades: response.trades,
          equityCurve: response.equity_curve
        });
      }
    } catch (err) {
      console.error('Backtest error:', err);
      setError(err.message || 'Failed to run backtest. Please check your inputs and try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleStrategySelect = (strategyId) => {
    const strategy = savedStrategies.find(s => s.id === strategyId);
    if (strategy) {
      setSelectedStrategy(strategy);

      // Update initial capital from strategy
      if (strategy.broker?.initial_capital) {
        setBacktestConfig(prev => ({
          ...prev,
          initialCapital: strategy.broker.initial_capital
        }));
      }

      // Generate YAML
      const yaml = generateStrategyYAML(strategy);
      setStrategyYaml(yaml);
      setError(null);
      setResults(null);
    }
  };

  const handleDeleteStrategy = async (strategyId, event) => {
    event.stopPropagation(); // Prevent strategy selection when deleting
    const strategy = savedStrategies.find(s => s.id === strategyId);
    if (strategy && confirm(`Are you sure you want to delete "${strategy.name}"?`)) {
      await deleteStrategy(strategyId);

      // Reload strategies
      const strategies = await getStrategies();
      setSavedStrategies(strategies || []);

      // Clear selection if deleted strategy was selected
      if (selectedStrategy?.id === strategyId) {
        setSelectedStrategy(null);
        setStrategyYaml('');
        setResults(null);
      }
    }
  };

  const handleEditStrategy = (strategy, event) => {
    event.stopPropagation(); // Prevent strategy selection when editing

    // Navigate to appropriate page based on strategy type
    if (strategy.strategyType === 'options') {
      navigate('/options');
    } else {
      navigate('/strategies');
    }
  };

  const handleDeploy = async () => {
    if (!selectedStrategy) {
      alert('Please select a strategy to deploy');
      return;
    }

    setDeployLoading(true);
    try {
      // Generate YAML from strategy
      const yaml = generateStrategyYAML(selectedStrategy);

      // Download YAML file
      const blob = new Blob([yaml], { type: 'text/yaml' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${selectedStrategy.symbol}_${selectedStrategy.name.replace(/\s+/g, '_').toLowerCase()}_deployed.yaml`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);

      // Show success message
      alert(`Strategy "${selectedStrategy.name}" YAML downloaded successfully!\n\nTo deploy to HFT bot:\n1. Place the YAML file in hftbot/config/\n2. Run: ./build/hftbot <yaml_filename>`);
    } catch (err) {
      console.error('Deploy error:', err);
      alert('Failed to deploy strategy: ' + err.message);
    } finally {
      setDeployLoading(false);
    }
  };

  // Filter strategies based on search, symbol, and type filter
  const filteredStrategies = savedStrategies.filter(strategy => {
    const matchesSearch = searchQuery === '' ||
      strategy.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      strategy.symbol.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesSymbol = symbolFilter === 'all' || strategy.symbol === symbolFilter;

    const matchesType = strategyTypeFilter === 'all' ||
      (strategyTypeFilter === 'equity' && (!strategy.strategyType || strategy.strategyType === 'equity')) ||
      (strategyTypeFilter === 'options' && strategy.strategyType === 'options');

    return matchesSearch && matchesSymbol && matchesType;
  });

  // Get unique symbols for filter
  const uniqueSymbols = [...new Set(savedStrategies.map(s => s.symbol))].filter(Boolean).sort();

  return (
    <div className="space-y-6">
      {/* Strategy Type Tabs */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="flex border-b border-gray-200">
          <button
            onClick={() => setStrategyTypeFilter('all')}
            className={`flex-1 px-6 py-4 text-sm font-medium transition-colors ${
              strategyTypeFilter === 'all'
                ? 'bg-blue-50 text-blue-700 border-b-2 border-blue-600'
                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
            }`}
          >
            All Strategies
            <span className="ml-2 px-2 py-0.5 text-xs rounded-full bg-gray-100 text-gray-700">
              {savedStrategies.length}
            </span>
          </button>
          <button
            onClick={() => setStrategyTypeFilter('equity')}
            className={`flex-1 px-6 py-4 text-sm font-medium transition-colors ${
              strategyTypeFilter === 'equity'
                ? 'bg-blue-50 text-blue-700 border-b-2 border-blue-600'
                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
            }`}
          >
            Equity Strategies
            <span className="ml-2 px-2 py-0.5 text-xs rounded-full bg-gray-100 text-gray-700">
              {savedStrategies.filter(s => !s.strategyType || s.strategyType === 'equity').length}
            </span>
          </button>
          <button
            onClick={() => setStrategyTypeFilter('options')}
            className={`flex-1 px-6 py-4 text-sm font-medium transition-colors ${
              strategyTypeFilter === 'options'
                ? 'bg-blue-50 text-blue-700 border-b-2 border-blue-600'
                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
            }`}
          >
            Options Strategies
            <span className="ml-2 px-2 py-0.5 text-xs rounded-full bg-gray-100 text-gray-700">
              {savedStrategies.filter(s => s.strategyType === 'options').length}
            </span>
          </button>
        </div>
      </div>

      {/* Strategy Selection */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Select Strategy to Backtest</h3>
          {selectedStrategy && (
            <button
              onClick={() => {
                setSelectedStrategy(null);
                setStrategyYaml('');
                setSearchQuery('');
                setSymbolFilter('all');
                setStrategyTypeFilter('all');
              }}
              className="text-sm text-gray-600 hover:text-gray-900 underline"
            >
              Clear Selection
            </button>
          )}
        </div>

        {savedStrategies.length > 0 ? (
          <>
            {/* Search and Filter */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search strategies by name or symbol..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-10 pr-4 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <select
                value={symbolFilter}
                onChange={(e) => setSymbolFilter(e.target.value)}
                className="px-4 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Symbols ({savedStrategies.length})</option>
                {uniqueSymbols.map(symbol => (
                  <option key={symbol} value={symbol}>
                    {symbol} ({savedStrategies.filter(s => s.symbol === symbol).length})
                  </option>
                ))}
              </select>
            </div>

            {/* Strategy Grid */}
            {filteredStrategies.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 max-h-96 overflow-y-auto pr-2">
                {filteredStrategies.map((strategy) => (
                  <div
                    key={strategy.id}
                    className={`relative p-4 border-2 rounded-lg transition-all ${
                      selectedStrategy?.id === strategy.id
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'
                    }`}
                  >
                    <button
                      onClick={() => handleStrategySelect(strategy.id)}
                      className="w-full text-left"
                    >
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-1">
                            <h4 className="font-semibold text-gray-900 text-sm">{strategy.name}</h4>
                            {strategy.strategyType === 'options' && (
                              <span className="px-1.5 py-0.5 bg-purple-100 text-purple-700 text-xs rounded">Options</span>
                            )}
                          </div>
                          <p className="text-xs text-gray-500">{strategy.symbol}</p>
                        </div>
                        {selectedStrategy?.id === strategy.id && (
                          <div className="w-5 h-5 bg-blue-600 rounded-full flex items-center justify-center flex-shrink-0">
                            <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                            </svg>
                          </div>
                        )}
                      </div>
                      {strategy.description && (
                        <p className="text-xs text-gray-600 line-clamp-2 mb-3">{strategy.description}</p>
                      )}
                    </button>

                    {/* Action buttons */}
                    <div className="flex items-center justify-end space-x-2 pt-2 border-t border-gray-200">
                      <button
                        onClick={(e) => handleEditStrategy(strategy, e)}
                        className="p-1.5 hover:bg-gray-200 rounded transition-colors group"
                        title="Edit strategy"
                      >
                        <ExternalLink className="w-3.5 h-3.5 text-gray-500 group-hover:text-blue-600" />
                      </button>
                      <button
                        onClick={(e) => handleDeleteStrategy(strategy.id, e)}
                        className="p-1.5 hover:bg-red-50 rounded transition-colors group"
                        title="Delete strategy"
                      >
                        <Trash2 className="w-3.5 h-3.5 text-gray-500 group-hover:text-red-600" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8 text-gray-500 text-sm">
                No strategies match your search criteria.
              </div>
            )}
          </>
        ) : (
          <div className="text-center py-8">
            <p className="text-gray-500 text-sm">No strategies found. Create a strategy first.</p>
          </div>
        )}
      </div>

      {/* Backtest Configuration - Only show when strategy is selected */}
      {selectedStrategy && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Backtest Parameters</h3>
              <p className="text-xs text-gray-500 mt-1">Testing: {selectedStrategy.name}</p>
            </div>
            <button
              onClick={handleRunBacktest}
              disabled={loading}
              className="flex items-center space-x-2 px-5 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed font-medium shadow-sm"
            >
              <Play className="w-4 h-4" />
              <span>{loading ? 'Running...' : 'Run Backtest'}</span>
            </button>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Start Date *</label>
              <input
                type="date"
                value={backtestConfig.startDate}
                onChange={(e) => setBacktestConfig({ ...backtestConfig, startDate: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">End Date *</label>
              <input
                type="date"
                value={backtestConfig.endDate}
                onChange={(e) => setBacktestConfig({ ...backtestConfig, endDate: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Initial Capital ($)</label>
              <input
                type="number"
                value={backtestConfig.initialCapital}
                onChange={(e) => setBacktestConfig({ ...backtestConfig, initialCapital: parseFloat(e.target.value) })}
                className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-sm text-red-600">{error}</p>
            </div>
          )}

          {/* YAML Preview */}
          {strategyYaml && (
            <div className="mt-4">
              <details className="group">
                <summary className="cursor-pointer text-sm font-medium text-gray-700 hover:text-gray-900 flex items-center space-x-2">
                  <span>Strategy YAML Configuration</span>
                  <svg className="w-4 h-4 transform group-open:rotate-180 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                </summary>
                <pre className="mt-2 text-xs font-mono bg-gray-900 text-green-400 p-4 rounded-lg overflow-x-auto">
                  {strategyYaml}
                </pre>
              </details>
            </div>
          )}
        </div>
      )}

      {/* Results */}
      {loading && (
        <div className="bg-white rounded-lg border border-gray-200 p-12 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-sm text-gray-600">Running backtest on historical data...</p>
          </div>
        </div>
      )}

      {results && !loading && (
        <>
          {/* Deploy Banner */}
          {selectedStrategy && (
            <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg border border-green-300 p-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
                    <Rocket className="w-6 h-6 text-green-600" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Ready to Deploy</h3>
                    <p className="text-sm text-gray-600 mt-0.5">
                      Strategy "{selectedStrategy.name}" tested successfully. Deploy to your C++ HFT bot.
                    </p>
                  </div>
                </div>
                <button
                  onClick={handleDeploy}
                  disabled={deployLoading}
                  className="flex items-center space-x-2 px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium shadow-md hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Rocket className="w-5 h-5" />
                  <span>{deployLoading ? 'Deploying...' : 'Deploy Strategy'}</span>
                </button>
              </div>
              <div className="mt-4 pt-4 border-t border-green-200">
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div>
                    <span className="text-gray-600">Symbol:</span>
                    <span className="ml-2 font-semibold text-gray-900">{selectedStrategy.symbol}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Return:</span>
                    <span className={`ml-2 font-semibold ${results.totalReturn >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {results.totalReturn >= 0 ? '+' : ''}{results.totalReturn.toFixed(2)}%
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-600">Win Rate:</span>
                    <span className="ml-2 font-semibold text-gray-900">{results.winRate.toFixed(2)}%</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Performance Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center space-x-3 mb-3">
                <div className="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center">
                  <TrendingUp className="w-5 h-5 text-green-600" />
                </div>
                <span className="text-sm font-medium text-gray-600">Total Return</span>
              </div>
              <p className="text-2xl font-bold text-green-600">+{results.totalReturn.toFixed(2)}%</p>
            </div>

            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center space-x-3 mb-3">
                <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                  <BarChart3 className="w-5 h-5 text-blue-600" />
                </div>
                <span className="text-sm font-medium text-gray-600">Sharpe Ratio</span>
              </div>
              <p className="text-2xl font-bold text-gray-900">{results.sharpeRatio.toFixed(2)}</p>
            </div>

            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center space-x-3 mb-3">
                <div className="w-10 h-10 bg-red-50 rounded-lg flex items-center justify-center">
                  <TrendingDown className="w-5 h-5 text-red-600" />
                </div>
                <span className="text-sm font-medium text-gray-600">Max Drawdown</span>
              </div>
              <p className="text-2xl font-bold text-red-600">{results.maxDrawdown.toFixed(2)}%</p>
            </div>

            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center space-x-3 mb-3">
                <div className="w-10 h-10 bg-purple-50 rounded-lg flex items-center justify-center">
                  <DollarSign className="w-5 h-5 text-purple-600" />
                </div>
                <span className="text-sm font-medium text-gray-600">Win Rate</span>
              </div>
              <p className="text-2xl font-bold text-gray-900">{results.winRate.toFixed(2)}%</p>
            </div>
          </div>

          {/* Detailed Stats */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Trade Statistics</h3>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Total Trades</span>
                  <span className="text-sm font-semibold text-gray-900">{results.totalTrades}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Profit Factor</span>
                  <span className="text-sm font-semibold text-gray-900">{results.profitFactor.toFixed(2)}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Average Win</span>
                  <span className="text-sm font-semibold text-green-600">${results.avgWin.toFixed(2)}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Average Loss</span>
                  <span className="text-sm font-semibold text-red-600">${Math.abs(results.avgLoss).toFixed(2)}</span>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Capital Performance</h3>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Initial Capital</span>
                  <span className="text-sm font-semibold text-gray-900">${backtestConfig.initialCapital.toLocaleString()}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Final Value</span>
                  <span className="text-sm font-semibold text-gray-900">${results.finalValue.toFixed(2).toLocaleString()}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Net Profit</span>
                  <span className="text-sm font-semibold text-green-600">
                    ${(results.finalValue - backtestConfig.initialCapital).toFixed(2).toLocaleString()}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Trade History */}
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              Trade History ({results.trades?.length || 0} trades)
            </h3>

            {results.trades && results.trades.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50 border-b border-gray-200">
                    <tr>
                      <th className="px-4 py-3 text-left font-medium text-gray-600">#</th>
                      <th className="px-4 py-3 text-left font-medium text-gray-600">Entry Time</th>
                      <th className="px-4 py-3 text-right font-medium text-gray-600">Entry Price</th>
                      <th className="px-4 py-3 text-left font-medium text-gray-600">Exit Time</th>
                      <th className="px-4 py-3 text-right font-medium text-gray-600">Exit Price</th>
                      <th className="px-4 py-3 text-right font-medium text-gray-600">Qty</th>
                      <th className="px-4 py-3 text-right font-medium text-gray-600">P&L</th>
                      <th className="px-4 py-3 text-right font-medium text-gray-600">Return %</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-200">
                    {results.trades.map((trade, idx) => (
                      <tr key={idx} className="hover:bg-gray-50">
                        <td className="px-4 py-3 text-gray-900">{idx + 1}</td>
                        <td className="px-4 py-3 text-gray-600">
                          {new Date(trade.entry_time).toLocaleString('en-US', {
                            month: 'short',
                            day: 'numeric',
                            year: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit'
                          })}
                        </td>
                        <td className="px-4 py-3 text-right text-gray-900 font-medium">
                          ${trade.entry_price.toFixed(2)}
                        </td>
                        <td className="px-4 py-3 text-gray-600">
                          {new Date(trade.exit_time).toLocaleString('en-US', {
                            month: 'short',
                            day: 'numeric',
                            year: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit'
                          })}
                        </td>
                        <td className="px-4 py-3 text-right text-gray-900 font-medium">
                          ${trade.exit_price.toFixed(2)}
                        </td>
                        <td className="px-4 py-3 text-right text-gray-900">
                          {trade.quantity}
                        </td>
                        <td className={`px-4 py-3 text-right font-semibold ${
                          trade.pnl >= 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {trade.pnl >= 0 ? '+' : ''}{trade.pnl.toFixed(2)}
                        </td>
                        <td className={`px-4 py-3 text-right font-semibold ${
                          trade.return_pct >= 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {trade.return_pct >= 0 ? '+' : ''}{trade.return_pct.toFixed(2)}%
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="py-8 text-center">
                <p className="text-gray-500 text-sm">
                  No trades executed. The strategy did not generate any buy/sell signals during this period.
                </p>
                <p className="text-gray-400 text-xs mt-2">
                  Try adjusting the date range or selecting a different strategy.
                </p>
              </div>
            )}
          </div>

          {/* Equity Curve */}
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Equity Curve</h3>
            {results.equityCurve && results.equityCurve.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <LineChart
                  data={results.equityCurve}
                  margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis
                    dataKey="timestamp"
                    stroke="#6b7280"
                    style={{ fontSize: '12px' }}
                    tickFormatter={(value) => {
                      const date = new Date(value);
                      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
                    }}
                  />
                  <YAxis
                    stroke="#6b7280"
                    style={{ fontSize: '12px' }}
                    tickFormatter={(value) => `$${value.toLocaleString()}`}
                    domain={['dataMin - 100', 'dataMax + 100']}
                    tickCount={10}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#fff',
                      border: '1px solid #e5e7eb',
                      borderRadius: '8px',
                      fontSize: '12px'
                    }}
                    formatter={(value) => [`$${value.toFixed(2)}`, 'Portfolio Value']}
                    labelFormatter={(value) => {
                      const date = new Date(value);
                      return date.toLocaleDateString('en-US', {
                        month: 'long',
                        day: 'numeric',
                        year: 'numeric'
                      });
                    }}
                  />
                  <Legend
                    wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }}
                  />
                  <Line
                    type="monotone"
                    dataKey="value"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    dot={false}
                    name="Portfolio Value"
                    activeDot={{ r: 6 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-64 flex items-center justify-center bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-500">No equity curve data available</p>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};

export default Backtest;