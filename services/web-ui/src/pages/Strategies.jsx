import React, { useState, useEffect } from 'react';
import { Plus, Play, Trash2, Edit, TrendingUp, Activity, BarChart3, ChevronDown, ChevronRight, FlaskConical } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { getStrategies, saveStrategy, deleteStrategy } from '../services/strategyService';
import { stockService } from '../services/api';
import StrategyBuilder from '../components/StrategyBuilder';
import { strategyTemplates } from '../utils/yamlGenerator';

const StrategyCard = ({ strategy, onEdit, onDelete, onDeploy }) => (
  <div className="bg-white rounded-lg border border-gray-200 p-6 hover:border-blue-300 transition-colors">
    <div className="flex items-start justify-between mb-4">
      <div className="flex-1">
        <h3 className="text-lg font-semibold text-gray-900 mb-1">{strategy.name}</h3>
        <p className="text-sm text-gray-500">{strategy.description}</p>
      </div>
      <span className={`px-2.5 py-1 text-xs font-medium rounded-full ${
        strategy.status === 'active' ? 'bg-green-100 text-green-700' :
        strategy.status === 'draft' ? 'bg-gray-100 text-gray-700' :
        'bg-yellow-100 text-yellow-700'
      }`}>
        {strategy.status}
      </span>
    </div>

    <div className="grid grid-cols-3 gap-4 mb-4">
      <div>
        <p className="text-xs text-gray-500 mb-1">Win Rate</p>
        <p className="text-sm font-semibold text-gray-900">{strategy.winRate}%</p>
      </div>
      <div>
        <p className="text-xs text-gray-500 mb-1">Total Return</p>
        <p className={`text-sm font-semibold ${strategy.totalReturn >= 0 ? 'text-green-600' : 'text-red-600'}`}>
          {strategy.totalReturn >= 0 ? '+' : ''}{strategy.totalReturn}%
        </p>
      </div>
      <div>
        <p className="text-xs text-gray-500 mb-1">Trades</p>
        <p className="text-sm font-semibold text-gray-900">{strategy.trades}</p>
      </div>
    </div>

    <div className="flex items-center space-x-2">
      <button
        onClick={() => onDeploy(strategy)}
        className="flex-1 flex items-center justify-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
      >
        <Play className="w-4 h-4" />
        <span className="text-sm font-medium">Deploy</span>
      </button>
      <button
        onClick={() => onEdit(strategy)}
        className="px-3 py-2 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
      >
        <Edit className="w-4 h-4 text-gray-600" />
      </button>
      <button
        onClick={() => onDelete(strategy)}
        className="px-3 py-2 border border-gray-200 rounded-lg hover:bg-red-50 hover:border-red-200 transition-colors"
      >
        <Trash2 className="w-4 h-4 text-gray-600 hover:text-red-600" />
      </button>
    </div>
  </div>
);

const Strategies = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [strategies, setStrategies] = useState([]);
  const [showBuilderModal, setShowBuilderModal] = useState(false);
  const [templateStrategy, setTemplateStrategy] = useState(null);
  const [editingStrategy, setEditingStrategy] = useState(null);
  const [expandedSymbols, setExpandedSymbols] = useState({});

  useEffect(() => {
    loadStrategies();
  }, []);

  const loadStrategies = async () => {
    const loaded = await getStrategies();
    setStrategies(loaded || []);
  };

  const handleTemplateClick = (templateKey) => {
    const template = strategyTemplates[templateKey];
    if (template) {
      setTemplateStrategy(template);
      setShowBuilderModal(true);
    }
  };

  const toggleSymbol = (symbol) => {
    setExpandedSymbols(prev => ({
      ...prev,
      [symbol]: !prev[symbol]
    }));
  };

  const handleDelete = async (strategy) => {
    if (confirm(`Are you sure you want to delete "${strategy.name}"?`)) {
      await deleteStrategy(strategy.id);
      await loadStrategies();
    }
  };

  const handleDeploy = (strategy) => {
    alert(`Deploying ${strategy.name} to HFT bot... (Feature coming soon)`);
  };

  const handleBacktest = (strategy) => {
    // Navigate to backtest page with strategy pre-selected
    navigate('/backtest', { state: { selectedStrategy: strategy } });
  };

  const handleEdit = (strategy) => {
    setEditingStrategy(strategy);
    setShowBuilderModal(true);
  };

  const handleBuilderSave = (strategyData) => {
    const strategyToSave = {
      ...strategyData,
      id: editingStrategy?.id || strategyData.id, // Keep existing ID if editing
      status: editingStrategy?.status || 'draft',
      winRate: editingStrategy?.winRate || 0,
      totalReturn: editingStrategy?.totalReturn || 0,
      trades: editingStrategy?.trades || 0,
      description: strategyData.description || `Strategy for ${strategyData.symbol}`,
      strategyType: 'equity'
    };

    saveStrategy(strategyToSave);
    loadStrategies();
    setShowBuilderModal(false);
    setTemplateStrategy(null);
    setEditingStrategy(null);
  };


  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Equity Trading</h2>
          <p className="text-sm text-gray-500 mt-1">Create, manage and deploy your equity trading strategies</p>
        </div>
        <button
          onClick={() => setShowBuilderModal(true)}
          className="flex items-center space-x-2 px-4 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all shadow-md hover:shadow-lg"
        >
          <Plus className="w-5 h-5" />
          <span className="font-medium">New Strategy</span>
        </button>
      </div>

      {/* Strategy Templates */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Strategy Templates</h3>
          <p className="text-sm text-gray-600 mb-4">Click on a template to open the strategy builder</p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button
              onClick={() => handleTemplateClick('ema_crossover')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-blue-400 hover:bg-blue-50 transition-all text-left group"
            >
              <div className="flex items-center justify-between mb-2">
                <h4 className="text-sm font-semibold text-gray-900">EMA Crossover</h4>
                <TrendingUp className="w-4 h-4 text-gray-400 group-hover:text-blue-600" />
              </div>
              <p className="text-xs text-gray-500 mb-2">Moving average crossover strategy</p>
              <span className="text-xs text-blue-600 font-medium">Click to use template →</span>
            </button>
            <button
              onClick={() => handleTemplateClick('rsi_reversal')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-blue-400 hover:bg-blue-50 transition-all text-left group"
            >
              <div className="flex items-center justify-between mb-2">
                <h4 className="text-sm font-semibold text-gray-900">RSI Reversal</h4>
                <Activity className="w-4 h-4 text-gray-400 group-hover:text-blue-600" />
              </div>
              <p className="text-xs text-gray-500 mb-2">Mean reversion using RSI</p>
              <span className="text-xs text-blue-600 font-medium">Click to use template →</span>
            </button>
            <button
              onClick={() => handleTemplateClick('macd_momentum')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-blue-400 hover:bg-blue-50 transition-all text-left group"
            >
              <div className="flex items-center justify-between mb-2">
                <h4 className="text-sm font-semibold text-gray-900">MACD Momentum</h4>
                <BarChart3 className="w-4 h-4 text-gray-400 group-hover:text-blue-600" />
              </div>
              <p className="text-xs text-gray-500 mb-2">Trend following with MACD</p>
              <span className="text-xs text-blue-600 font-medium">Click to use template →</span>
            </button>
          </div>
        </div>
      </div>

      {/* My Strategies - Expandable Rows */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">My Strategies</h3>

        {[...new Set(strategies.map(s => s.symbol))].filter(Boolean).length > 0 ? (
          <div className="space-y-2">
            {[...new Set(strategies.map(s => s.symbol))].filter(Boolean).map((symbol) => {
              const symbolStrategies = strategies.filter(s => s.symbol === symbol);
              const isExpanded = expandedSymbols[symbol];

              return (
                <div key={symbol} className="border border-gray-200 rounded-lg overflow-hidden">
                  {/* Symbol Header - Clickable */}
                  <button
                    onClick={() => toggleSymbol(symbol)}
                    className="w-full flex items-center justify-between p-4 bg-gray-50 hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center space-x-3">
                      {isExpanded ? (
                        <ChevronDown className="w-5 h-5 text-gray-600" />
                      ) : (
                        <ChevronRight className="w-5 h-5 text-gray-600" />
                      )}
                      <div className="text-left">
                        <h4 className="text-base font-semibold text-gray-900">{symbol}</h4>
                        <p className="text-xs text-gray-500">{symbolStrategies.length} {symbolStrategies.length === 1 ? 'strategy' : 'strategies'}</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-4">
                      {symbolStrategies.some(s => s.winRate) && (
                        <div className="text-right text-xs">
                          <span className="text-gray-500">Avg Win Rate:</span>
                          <span className="ml-2 font-semibold text-gray-900">
                            {(symbolStrategies.reduce((acc, s) => acc + (s.winRate || 0), 0) / symbolStrategies.length).toFixed(1)}%
                          </span>
                        </div>
                      )}
                    </div>
                  </button>

                  {/* Expanded Strategies */}
                  {isExpanded && (
                    <div className="p-4 bg-white space-y-3">
                      {symbolStrategies.map((strategy, idx) => (
                        <div
                          key={strategy.id}
                          className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-all"
                        >
                          <div className="flex-1">
                            <div className="flex items-center space-x-3 mb-2">
                              <h5 className="font-semibold text-gray-900">{strategy.name}</h5>
                              <span className={`px-2.5 py-0.5 text-xs font-medium rounded-full ${
                                strategy.status === 'active' ? 'bg-green-100 text-green-700' :
                                strategy.status === 'draft' ? 'bg-gray-100 text-gray-700' :
                                'bg-yellow-100 text-yellow-700'
                              }`}>
                                {strategy.status}
                              </span>
                            </div>
                            {strategy.description && (
                              <p className="text-sm text-gray-500 mb-2">{strategy.description}</p>
                            )}
                            <div className="flex items-center space-x-6 text-xs text-gray-600">
                              <div>
                                <span className="text-gray-500">Win Rate:</span>
                                <span className="ml-1 font-semibold text-gray-900">{strategy.winRate}%</span>
                              </div>
                              <div>
                                <span className="text-gray-500">Return:</span>
                                <span className={`ml-1 font-semibold ${strategy.totalReturn >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                                  {strategy.totalReturn >= 0 ? '+' : ''}{strategy.totalReturn}%
                                </span>
                              </div>
                              <div>
                                <span className="text-gray-500">Trades:</span>
                                <span className="ml-1 font-semibold text-gray-900">{strategy.trades}</span>
                              </div>
                            </div>
                          </div>

                          <div className="flex items-center space-x-2 ml-4">
                            <button
                              onClick={() => handleBacktest(strategy)}
                              className="px-3 py-2 bg-purple-600 text-white text-sm rounded-lg hover:bg-purple-700 transition-colors flex items-center space-x-1"
                              title="Run Backtest"
                            >
                              <FlaskConical className="w-4 h-4" />
                              <span>Backtest</span>
                            </button>
                            <button
                              onClick={() => handleDeploy(strategy)}
                              className="px-3 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 transition-colors flex items-center space-x-1"
                            >
                              <Play className="w-4 h-4" />
                              <span>Deploy</span>
                            </button>
                            <button
                              onClick={() => handleEdit(strategy)}
                              className="px-3 py-2 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                              title="Edit Strategy"
                            >
                              <Edit className="w-4 h-4 text-gray-600" />
                            </button>
                            <button
                              onClick={() => handleDelete(strategy)}
                              className="px-3 py-2 border border-gray-200 rounded-lg hover:bg-red-50 hover:border-red-200 transition-colors"
                            >
                              <Trash2 className="w-4 h-4 text-gray-600 hover:text-red-600" />
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500">No strategies created yet. Click "New Strategy" or use a template to get started.</p>
          </div>
        )}
      </div>


      {/* Strategy Builder Modal */}
      {showBuilderModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-gray-50 rounded-lg w-full max-w-7xl h-[90vh] overflow-hidden flex flex-col">
            <div className="px-6 py-4 border-b border-gray-200 bg-white flex items-center justify-between">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-gray-900">Equity Strategy Builder</h3>
                <p className="text-xs text-gray-500 mt-0.5">Build your strategy visually and export as YAML</p>
              </div>
              <button
                onClick={() => {
                  setShowBuilderModal(false);
                  setTemplateStrategy(null);
                  setEditingStrategy(null);
                }}
                className="text-gray-400 hover:text-gray-600 text-2xl leading-none"
              >
                ×
              </button>
            </div>

            <div className="flex-1 overflow-auto p-6">
              <StrategyBuilder
                initialStrategy={editingStrategy || templateStrategy}
                onSave={handleBuilderSave}
                onCancel={() => {
                  setShowBuilderModal(false);
                  setTemplateStrategy(null);
                  setEditingStrategy(null);
                }}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Strategies;