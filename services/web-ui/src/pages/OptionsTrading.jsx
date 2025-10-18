import React, { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, Play, TrendingUp, X, Pause, Zap, Shield, Target } from 'lucide-react';
import OptionsStrategyBuilder from '../components/options/OptionsStrategyBuilder';
import { getStrategies, saveStrategy, deleteStrategy } from '../services/strategyService';

// Complex Options Strategy Templates
const strategyTemplates = [
  {
    id: 'iron_condor',
    name: 'Iron Condor',
    description: 'Profit from low volatility with defined risk',
    icon: Shield,
    color: 'blue',
    template: {
      name: 'Iron Condor Strategy',
      description: 'Neutral strategy that profits from low volatility with limited risk and reward',
      strategyType: 'options',
      selectedSpots: ['NIFTY'],
      selectedOptions: [],
      strategyExplanation: {
        overview: 'The Iron Condor is a neutral options strategy that profits when the underlying stays within a defined range. It combines a bear call spread and a bull put spread.',
        structure: [
          'Sell 1 OTM Call',
          'Buy 1 Further OTM Call (protection)',
          'Sell 1 OTM Put',
          'Buy 1 Further OTM Put (protection)'
        ],
        whenToUse: [
          'Market is expected to trade in a range',
          'Implied Volatility is relatively high (IV Percentile < 50%)',
          'Low expected movement in the underlying',
          'Time decay is favorable (30-45 DTE optimal)'
        ],
        profitScenario: 'Maximum profit occurs when the underlying closes between the short strikes at expiration. Profit is the net credit received.',
        riskScenario: 'Maximum loss occurs if the underlying moves beyond either long strike. Loss is limited to the width of the spread minus the credit received.',
        indicators: [
          'RSI (40-60): Confirms neutral market conditions',
          'ATR < 100: Low volatility environment',
          'Bollinger Bands Width < 2: Tight range indicates low volatility',
          'IV Percentile: Entry when IV is elevated but not extreme'
        ],
        exitStrategy: [
          'Exit at 50% of max profit',
          'Exit 7 days before expiration to avoid gamma risk',
          'Exit if one side is tested (underlying approaches a short strike)'
        ]
      },
      indicators: [
        { id: 1, name: 'RSI', params: { period: 14 }, expanded: false, displayName: 'RSI (14)' },
        { id: 2, name: 'ATR', params: { period: 14 }, expanded: false, displayName: 'ATR (14)' },
        { id: 3, name: 'Bollinger Bands', params: { period: 20, stdDev: 2 }, expanded: false, displayName: 'BB (20, 2)' },
        { id: 4, name: 'IV Percentile', params: {}, expanded: false, displayName: 'IV Percentile' }
      ],
      goZone: {
        enabled: true,
        min: '19000',
        max: '20000',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'IV Percentile', comparison: '<', value: '50' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'OR'
      },
      basicConditionGroups: [
        {
          conditions: [
            { instrument: '', indicator: 'RSI', comparison: '>', value: '40' },
            { instrument: '', indicator: 'RSI', comparison: '<', value: '60' }
          ],
          logicOperator: 'AND'
        }
      ],
      basicGroupsLogic: 'AND',
      targetLogic: { type: 'percentage', value: '50' },
      entryCondition: {
        instrument: '',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'ATR', comparison: '<', value: '100' },
              { indicator: 'Bollinger Bands Width', comparison: '<', value: '2' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'AND'
      },
      exitCondition: {
        type: 'target',
        value: '50',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Time to Expiry', comparison: '<', value: '7' }
            ],
            logicOperator: 'OR'
          }
        ],
        groupLogicOperator: 'OR'
      }
    }
  },
  {
    id: 'straddle',
    name: 'Long Straddle',
    description: 'Profit from high volatility in either direction',
    icon: Zap,
    color: 'purple',
    template: {
      name: 'Long Straddle Strategy',
      description: 'Buy ATM call and put to profit from large price movements',
      strategyType: 'options',
      selectedSpots: ['NIFTY'],
      selectedOptions: [],
      indicators: [
        { id: 1, name: 'Historical Volatility', params: { period: 20 }, expanded: false, displayName: 'HV (20)' },
        { id: 2, name: 'IV', params: {}, expanded: false, displayName: 'Implied Volatility' },
        { id: 3, name: 'ATM IV', params: {}, expanded: false, displayName: 'ATM IV' },
        { id: 4, name: 'Days to Event', params: {}, expanded: false, displayName: 'Days to Event' },
        { id: 5, name: 'IV Percentile', params: {}, expanded: false, displayName: 'IV Percentile' }
      ],
      goZone: {
        enabled: true,
        min: '19000',
        max: '20000',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'IV Percentile', comparison: '<', value: '30' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'OR'
      },
      basicConditionGroups: [
        {
          conditions: [
            { instrument: '', indicator: 'Historical Volatility', comparison: '<', value: '20' },
            { instrument: '', indicator: 'IV', comparison: '<', value: 'HV' }
          ],
          logicOperator: 'AND'
        }
      ],
      basicGroupsLogic: 'AND',
      targetLogic: { type: 'percentage', value: '100' },
      entryCondition: {
        instrument: '',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Days to Event', comparison: '<', value: '3' },
              { indicator: 'ATM IV', comparison: '<', value: '25' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'AND'
      },
      exitCondition: {
        type: 'target',
        value: '100',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Profit %', comparison: '>', value: '100' }
            ],
            logicOperator: 'OR'
          },
          {
            conditions: [
              { indicator: 'Loss %', comparison: '>', value: '50' }
            ],
            logicOperator: 'OR'
          }
        ],
        groupLogicOperator: 'OR'
      }
    }
  },
  {
    id: 'iron_butterfly',
    name: 'Iron Butterfly',
    description: 'High probability neutral strategy',
    icon: Target,
    color: 'green',
    template: {
      name: 'Iron Butterfly Strategy',
      description: 'Sell ATM straddle and buy OTM strangle for protection',
      strategyType: 'options',
      selectedSpots: ['NIFTY'],
      selectedOptions: [],
      indicators: [
        { id: 1, name: 'RSI', params: { period: 14 }, expanded: false, displayName: 'RSI (14)' },
        { id: 2, name: 'MACD', params: { fast: 12, slow: 26, signal: 9 }, expanded: false, displayName: 'MACD (12,26,9)' },
        { id: 3, name: 'IV Rank', params: {}, expanded: false, displayName: 'IV Rank' },
        { id: 4, name: 'Days to Expiry', params: {}, expanded: false, displayName: 'Days to Expiry' },
        { id: 5, name: 'IV Percentile', params: {}, expanded: false, displayName: 'IV Percentile' }
      ],
      goZone: {
        enabled: true,
        min: '19000',
        max: '20000',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'IV Percentile', comparison: '>', value: '50' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'OR'
      },
      basicConditionGroups: [
        {
          conditions: [
            { instrument: '', indicator: 'RSI', comparison: '>', value: '45' },
            { instrument: '', indicator: 'RSI', comparison: '<', value: '55' }
          ],
          logicOperator: 'AND'
        },
        {
          conditions: [
            { instrument: '', indicator: 'MACD', comparison: '>', value: '-5' },
            { instrument: '', indicator: 'MACD', comparison: '<', value: '5' }
          ],
          logicOperator: 'AND'
        }
      ],
      basicGroupsLogic: 'AND',
      targetLogic: { type: 'percentage', value: '60' },
      entryCondition: {
        instrument: '',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'IV Rank', comparison: '>', value: '60' },
              { indicator: 'Days to Expiry', comparison: '>', value: '30' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'AND'
      },
      exitCondition: {
        type: 'target',
        value: '60',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Days to Expiry', comparison: '<', value: '7' }
            ],
            logicOperator: 'OR'
          },
          {
            conditions: [
              { indicator: 'Loss %', comparison: '>', value: '100' }
            ],
            logicOperator: 'OR'
          }
        ],
        groupLogicOperator: 'OR'
      }
    }
  },
  {
    id: 'bull_call_spread',
    name: 'Bull Call Spread',
    description: 'Bullish strategy with limited risk',
    icon: TrendingUp,
    color: 'emerald',
    template: {
      name: 'Bull Call Spread Strategy',
      description: 'Buy lower strike call, sell higher strike call for bullish moves',
      strategyType: 'options',
      selectedSpots: ['NIFTY'],
      selectedOptions: [],
      indicators: [
        { id: 1, name: 'RSI', params: { period: 14 }, expanded: false, displayName: 'RSI (14)' },
        { id: 2, name: 'EMA', params: { length: 20 }, expanded: false, displayName: 'EMA 20' },
        { id: 3, name: 'EMA', params: { length: 50 }, expanded: false, displayName: 'EMA 50' },
        { id: 4, name: 'MACD', params: { fast: 12, slow: 26, signal: 9 }, expanded: false, displayName: 'MACD (12,26,9)' },
        { id: 5, name: 'VWAP', params: {}, expanded: false, displayName: 'VWAP' }
      ],
      goZone: {
        enabled: true,
        min: '19000',
        max: '21000',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Trend', comparison: '==', value: 'Bullish' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'OR'
      },
      basicConditionGroups: [
        {
          conditions: [
            { instrument: '', indicator: 'RSI', comparison: '>', value: '50' },
            { instrument: '', indicator: 'EMA 20', comparison: '>', value: 'EMA 50' }
          ],
          logicOperator: 'AND'
        }
      ],
      basicGroupsLogic: 'AND',
      targetLogic: { type: 'percentage', value: '75' },
      entryCondition: {
        instrument: '',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'MACD', comparison: '>', value: 'Signal Line' },
              { indicator: 'Price', comparison: '>', value: 'VWAP' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'AND'
      },
      exitCondition: {
        type: 'target',
        value: '75',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Profit %', comparison: '>', value: '75' }
            ],
            logicOperator: 'OR'
          },
          {
            conditions: [
              { indicator: 'RSI', comparison: '>', value: '70' }
            ],
            logicOperator: 'OR'
          }
        ],
        groupLogicOperator: 'OR'
      }
    }
  },
  {
    id: 'strangle',
    name: 'Long Strangle',
    description: 'Lower cost volatility play',
    icon: Zap,
    color: 'orange',
    template: {
      name: 'Long Strangle Strategy',
      description: 'Buy OTM call and put for cheaper volatility exposure',
      strategyType: 'options',
      selectedSpots: ['NIFTY'],
      selectedOptions: [],
      indicators: [
        { id: 1, name: 'IV Percentile', params: {}, expanded: false, displayName: 'IV Percentile' },
        { id: 2, name: 'IV', params: {}, expanded: false, displayName: 'Implied Volatility' },
        { id: 3, name: 'Historical Average', params: {}, expanded: false, displayName: 'Historical Average' },
        { id: 4, name: 'Days to Event', params: {}, expanded: false, displayName: 'Days to Event' },
        { id: 5, name: 'IV Skew', params: {}, expanded: false, displayName: 'IV Skew' }
      ],
      goZone: {
        enabled: true,
        min: '18500',
        max: '20500',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'IV Percentile', comparison: '<', value: '40' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'OR'
      },
      basicConditionGroups: [
        {
          conditions: [
            { instrument: '', indicator: 'Upcoming Event', comparison: '==', value: 'true' },
            { instrument: '', indicator: 'IV', comparison: '<', value: 'Historical Average' }
          ],
          logicOperator: 'AND'
        }
      ],
      basicGroupsLogic: 'AND',
      targetLogic: { type: 'percentage', value: '150' },
      entryCondition: {
        instrument: '',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Days to Event', comparison: '<', value: '5' },
              { indicator: 'IV Skew', comparison: '<', value: '10' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'AND'
      },
      exitCondition: {
        type: 'target',
        value: '150',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Profit %', comparison: '>', value: '150' }
            ],
            logicOperator: 'OR'
          },
          {
            conditions: [
              { indicator: 'Days to Expiry', comparison: '<', value: '1' }
            ],
            logicOperator: 'OR'
          }
        ],
        groupLogicOperator: 'OR'
      }
    }
  },
  {
    id: 'ratio_spread',
    name: 'Call Ratio Spread',
    description: 'Advanced bullish strategy with upside risk',
    icon: Target,
    color: 'indigo',
    template: {
      name: 'Call Ratio Spread Strategy',
      description: 'Buy 1 ITM call, sell 2 OTM calls for credit or minimal debit',
      strategyType: 'options',
      selectedSpots: ['NIFTY'],
      selectedOptions: [],
      indicators: [
        { id: 1, name: 'RSI', params: { period: 14 }, expanded: false, displayName: 'RSI (14)' },
        { id: 2, name: 'IV Rank', params: {}, expanded: false, displayName: 'IV Rank' },
        { id: 3, name: 'Expected Move', params: {}, expanded: false, displayName: 'Expected Move' },
        { id: 4, name: 'Trend', params: {}, expanded: false, displayName: 'Trend Indicator' },
        { id: 5, name: 'IV', params: {}, expanded: false, displayName: 'Implied Volatility' }
      ],
      goZone: {
        enabled: true,
        min: '19000',
        max: '19800',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Expected Move', comparison: '<', value: '500' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'OR'
      },
      basicConditionGroups: [
        {
          conditions: [
            { instrument: '', indicator: 'Trend', comparison: '==', value: 'Mildly Bullish' },
            { instrument: '', indicator: 'IV', comparison: '>', value: 'HV' }
          ],
          logicOperator: 'AND'
        }
      ],
      basicGroupsLogic: 'AND',
      targetLogic: { type: 'points', value: '200' },
      entryCondition: {
        instrument: '',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'RSI', comparison: '>', value: '45' },
              { indicator: 'RSI', comparison: '<', value: '65' },
              { indicator: 'IV Rank', comparison: '>', value: '50' }
            ],
            logicOperator: 'AND'
          }
        ],
        groupLogicOperator: 'AND'
      },
      exitCondition: {
        type: 'target',
        value: '80',
        conditionGroups: [
          {
            conditions: [
              { indicator: 'Profit %', comparison: '>', value: '80' }
            ],
            logicOperator: 'OR'
          },
          {
            conditions: [
              { indicator: 'Price', comparison: '>', value: 'Upper Strike' }
            ],
            logicOperator: 'OR'
          }
        ],
        groupLogicOperator: 'OR'
      }
    }
  }
];

const OptionsTrading = () => {
  const [view, setView] = useState('list'); // 'list' or 'builder'
  const [strategies, setStrategies] = useState([]);
  const [editingStrategy, setEditingStrategy] = useState(null);
  const [simulationModal, setSimulationModal] = useState({ open: false, strategy: null });
  const [simulationLog, setSimulationLog] = useState([]);
  const [isSimulating, setIsSimulating] = useState(false);

  useEffect(() => {
    loadStrategies();
  }, []);

  const loadStrategies = async () => {
    const allStrategies = await getStrategies();
    // Filter only options strategies
    const optionsStrategies = allStrategies?.filter(s => s.strategyType === 'options') || [];
    setStrategies(optionsStrategies);
  };

  const handleSaveStrategy = async (strategy) => {
    await saveStrategy(strategy);
    setView('list');
    setEditingStrategy(null);
    await loadStrategies();
  };

  const handleEditStrategy = (strategy) => {
    setEditingStrategy(strategy);
    setView('builder');
  };

  const handleDeleteStrategy = async (strategyId) => {
    if (confirm('Are you sure you want to delete this strategy?')) {
      await deleteStrategy(strategyId);
      await loadStrategies();
    }
  };

  const handleNewStrategy = () => {
    setEditingStrategy(null);
    setView('builder');
  };

  const handleUseTemplate = (template) => {
    setEditingStrategy(template);
    setView('builder');
  };

  const handleCancelBuilder = () => {
    setEditingStrategy(null);
    setView('list');
  };

  const handleRunSimulation = (strategy) => {
    setSimulationModal({ open: true, strategy });
    setSimulationLog([]);
    setIsSimulating(false);
  };

  const startSimulation = () => {
    setIsSimulating(true);
    const logs = [
      { time: '00:00:00', message: 'Starting simulation...', type: 'info' },
      { time: '00:00:01', message: `Strategy: ${simulationModal.strategy?.name}`, type: 'info' },
      { time: '00:00:02', message: 'Loading market data...', type: 'data' },
      { time: '00:00:03', message: 'Initializing indicators...', type: 'info' },
      { time: '00:00:04', message: 'Simulation running...', type: 'success' },
      { time: '00:00:05', message: 'Tick 1: NIFTY @ 19500, RSI: 45', type: 'data' },
      { time: '00:00:06', message: 'Entry condition met', type: 'success' },
      { time: '00:00:07', message: 'BUY NIFTY 19500 CE @ 150', type: 'trade' },
      { time: '00:00:10', message: 'Tick 10: NIFTY @ 19550, RSI: 52', type: 'data' },
      { time: '00:00:15', message: 'Target reached', type: 'success' },
      { time: '00:00:16', message: 'SELL NIFTY 19500 CE @ 180', type: 'trade' },
      { time: '00:00:17', message: 'Profit: +30 points', type: 'success' },
    ];

    // Simulate streaming logs
    logs.forEach((log, idx) => {
      setTimeout(() => {
        setSimulationLog(prev => [...prev, log]);
        if (idx === logs.length - 1) {
          setIsSimulating(false);
        }
      }, idx * 500);
    });
  };

  const stopSimulation = () => {
    setIsSimulating(false);
    setSimulationLog(prev => [...prev, { time: new Date().toLocaleTimeString(), message: 'Simulation stopped by user', type: 'info' }]);
  };

  const clearLog = () => {
    setSimulationLog([]);
  };

  const closeSimulationModal = () => {
    setSimulationModal({ open: false, strategy: null });
    setSimulationLog([]);
    setIsSimulating(false);
  };

  // If in builder view, show full-screen builder
  if (view === 'builder') {
    return (
      <div className="h-screen">
        <OptionsStrategyBuilder
          initialStrategy={editingStrategy}
          onSave={handleSaveStrategy}
          onCancel={handleCancelBuilder}
        />
      </div>
    );
  }

  // List view - show saved strategies
  return (
    <div className="min-h-screen bg-gray-50 text-gray-900">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Options Strategies</h1>
          <p className="text-sm text-gray-600 mt-1">Build and manage your options trading strategies</p>
        </div>
        <button
          onClick={handleNewStrategy}
          className="flex items-center space-x-2 px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-all shadow-lg"
        >
          <Plus className="w-5 h-5" />
          <span className="font-medium">New Strategy</span>
        </button>
      </div>

      {/* Strategy Templates Section */}
      <div className="max-w-7xl mx-auto p-6">
        <div className="mb-8">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Strategy Templates</h2>
          <p className="text-sm text-gray-600 mb-4">Start with a proven strategy template and customize it to your needs</p>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {strategyTemplates.map((stratTemplate) => {
              const IconComponent = stratTemplate.icon;
              const colorClasses = {
                blue: 'bg-blue-50 border-blue-200 hover:border-blue-400 text-blue-700',
                purple: 'bg-purple-50 border-purple-200 hover:border-purple-400 text-purple-700',
                green: 'bg-green-50 border-green-200 hover:border-green-400 text-green-700',
                emerald: 'bg-emerald-50 border-emerald-200 hover:border-emerald-400 text-emerald-700',
                orange: 'bg-orange-50 border-orange-200 hover:border-orange-400 text-orange-700',
                indigo: 'bg-indigo-50 border-indigo-200 hover:border-indigo-400 text-indigo-700'
              };

              return (
                <button
                  key={stratTemplate.id}
                  onClick={() => handleUseTemplate(stratTemplate.template)}
                  className={`p-4 border-2 rounded-lg transition-all text-left ${colorClasses[stratTemplate.color]}`}
                >
                  <div className="flex items-start justify-between mb-3">
                    <IconComponent className="w-6 h-6" />
                    <span className="text-xs font-medium px-2 py-1 bg-white/60 rounded">Template</span>
                  </div>
                  <h3 className="font-semibold text-gray-900 mb-1">{stratTemplate.name}</h3>
                  <p className="text-xs text-gray-600">{stratTemplate.description}</p>
                  <div className="mt-3 text-xs font-medium opacity-75">Click to customize →</div>
                </button>
              );
            })}
          </div>
        </div>

        {/* My Strategies Section */}
        <div className="border-t border-gray-200 pt-8">
          <h2 className="text-xl font-bold text-gray-900 mb-4">My Strategies</h2>
        </div>
      </div>

      {/* Strategies Grid */}
      <div className="max-w-7xl mx-auto px-6 pb-6">
        {strategies.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="bg-white rounded-full p-6 mb-4">
              <TrendingUp className="w-12 h-12 text-blue-600" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">No Strategies Yet</h3>
            <p className="text-gray-600 mb-6 text-center max-w-md">
              Create your first options strategy using our advanced builder with Go Zones, conditions, and indicators.
            </p>
            <button
              onClick={handleNewStrategy}
              className="flex items-center space-x-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-all shadow-lg"
            >
              <Plus className="w-5 h-5" />
              <span className="font-medium">Create Your First Strategy</span>
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {strategies.map((strategy) => (
              <div
                key={strategy.id}
                className="bg-white rounded-lg border border-gray-200 hover:border-blue-400 transition-all overflow-hidden"
              >
                {/* Strategy Header */}
                <div className="p-5 border-b border-gray-200">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">{strategy.name}</h3>
                  <p className="text-sm text-gray-600">{strategy.description || 'No description'}</p>
                </div>

                {/* Strategy Details */}
                <div className="p-5 space-y-3">
                  {/* Selected Spots */}
                  {strategy.selectedSpots && strategy.selectedSpots.length > 0 && (
                    <div>
                      <div className="text-xs text-gray-500 mb-1">Spot Instruments</div>
                      <div className="flex flex-wrap gap-1">
                        {strategy.selectedSpots.map(spot => (
                          <span key={spot} className="px-2 py-0.5 bg-blue-50/30 border border-blue-400/50 text-blue-700 rounded text-xs">
                            {spot}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Selected Options */}
                  {strategy.selectedOptions && strategy.selectedOptions.length > 0 && (
                    <div>
                      <div className="text-xs text-gray-500 mb-1">Options ({strategy.selectedOptions.length})</div>
                      <div className="flex flex-wrap gap-1">
                        {strategy.selectedOptions.slice(0, 3).map(option => (
                          <span key={option.key} className="px-2 py-0.5 bg-blue-50/30 border border-blue-400/50 text-blue-700 rounded text-xs">
                            {option.label}
                          </span>
                        ))}
                        {strategy.selectedOptions.length > 3 && (
                          <span className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-xs">
                            +{strategy.selectedOptions.length - 3} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Indicators */}
                  {strategy.indicators && strategy.indicators.length > 0 && (
                    <div>
                      <div className="text-xs text-gray-500 mb-1">Indicators</div>
                      <div className="flex flex-wrap gap-1">
                        {strategy.indicators.map(ind => (
                          <span key={ind.id} className="px-2 py-0.5 bg-gray-100 text-gray-700 rounded text-xs">
                            {ind.name}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Go Zone */}
                  {strategy.goZone?.enabled && (
                    <div>
                      <div className="text-xs text-gray-500 mb-1">Go Zone</div>
                      <div className="text-sm text-green-400">
                        {strategy.goZone.min} — {strategy.goZone.max}
                      </div>
                    </div>
                  )}

                  {/* Conditions Count */}
                  {strategy.basicConditions && strategy.basicConditions.length > 0 && (
                    <div>
                      <div className="text-xs text-gray-500 mb-1">Basic Conditions</div>
                      <div className="text-sm text-blue-600">
                        {strategy.basicConditions.length} condition{strategy.basicConditions.length > 1 ? 's' : ''}
                      </div>
                    </div>
                  )}
                </div>

                {/* Actions */}
                <div className="p-4 bg-gray-50 border-t border-gray-200 flex items-center justify-between">
                  <button
                    onClick={() => handleEditStrategy(strategy)}
                    className="flex items-center space-x-2 px-4 py-2 bg-white hover:bg-gray-50 border border-gray-300 text-gray-700 rounded-lg transition-colors"
                  >
                    <Edit2 className="w-4 h-4" />
                    <span className="text-sm">Edit</span>
                  </button>
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() => handleRunSimulation(strategy)}
                      className="p-2 bg-green-600 hover:bg-green-500 text-white rounded-lg transition-colors"
                      title="Run Simulation"
                    >
                      <Play className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleDeleteStrategy(strategy.id)}
                      className="p-2 bg-red-50/30 hover:bg-red-50/50 text-red-700 rounded-lg transition-colors"
                      title="Delete Strategy"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Simulation Modal */}
      {simulationModal.open && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg shadow-2xl w-full max-w-4xl max-h-[80vh] flex flex-col">
            {/* Modal Header */}
            <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold text-gray-900">Strategy Simulation</h2>
                <p className="text-sm text-gray-600 mt-1">{simulationModal.strategy?.name}</p>
              </div>
              <button
                onClick={closeSimulationModal}
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <X className="w-5 h-5 text-gray-600" />
              </button>
            </div>

            {/* Modal Body - Simulation Controls */}
            <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between bg-gray-50">
              <div className="flex items-center space-x-3">
                <button
                  onClick={startSimulation}
                  disabled={isSimulating}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
                    isSimulating
                      ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                      : 'bg-green-600 hover:bg-green-700 text-white'
                  }`}
                >
                  <Play className="w-4 h-4" />
                  <span>Start</span>
                </button>
                <button
                  onClick={stopSimulation}
                  disabled={!isSimulating}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
                    !isSimulating
                      ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                      : 'bg-gray-600 hover:bg-gray-700 text-white'
                  }`}
                >
                  <Pause className="w-4 h-4" />
                  <span>Stop</span>
                </button>
              </div>
              <button
                onClick={clearLog}
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                Clear Log
              </button>
            </div>

            {/* Modal Body - Simulation Log */}
            <div className="flex-1 overflow-y-auto p-4 font-mono text-xs space-y-1 bg-gray-900 text-white">
              {simulationLog.length === 0 ? (
                <div className="text-center text-gray-500 py-8">
                  Click "Start" to begin simulation
                </div>
              ) : (
                simulationLog.map((log, idx) => (
                  <div
                    key={idx}
                    className={`flex items-start space-x-3 ${
                      log.type === 'success' ? 'text-green-400' :
                      log.type === 'trade' ? 'text-blue-400' :
                      log.type === 'error' ? 'text-red-400' :
                      log.type === 'data' ? 'text-cyan-400' :
                      'text-gray-300'
                    }`}
                  >
                    <span className="text-gray-500 w-20">{log.time}</span>
                    <span>{log.message}</span>
                  </div>
                ))
              )}
            </div>

            {/* Modal Footer */}
            <div className="px-6 py-4 border-t border-gray-200 bg-gray-50">
              <div className="flex items-center justify-between text-sm text-gray-600">
                <div>
                  {simulationLog.length} log entries
                </div>
                <div>
                  {isSimulating && (
                    <span className="flex items-center space-x-2 text-green-600">
                      <span className="w-2 h-2 bg-green-600 rounded-full animate-pulse"></span>
                      <span>Running...</span>
                    </span>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default OptionsTrading;
