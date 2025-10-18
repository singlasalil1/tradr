import React, { useState } from 'react';
import { ChevronRight, ChevronLeft, Check, Plus, Trash2, Save } from 'lucide-react';

const STEPS = [
  { id: 1, name: 'Chart Selection', description: 'Select spot and option charts' },
  { id: 2, name: 'No-Go Zones', description: 'Define restricted trading zones' },
  { id: 3, name: 'Conditions', description: 'Set entry conditions (Patterns, Indicators, Fibonacci)' },
  { id: 4, name: 'Entry Point', description: 'Define exact entry logic' },
  { id: 5, name: 'Target & Exit', description: 'Set profit targets and stop loss' },
  { id: 6, name: 'Execution', description: 'Order management and timing' }
];

const MultiStepStrategyBuilder = ({ onSave, onCancel, initialStrategy }) => {
  const [currentStep, setCurrentStep] = useState(1);
  const [strategyName, setStrategyName] = useState(initialStrategy?.name || '');

  // Step 1: Chart Selection
  const [selectedCharts, setSelectedCharts] = useState(initialStrategy?.charts || []);

  // Step 2: No-Go Zones
  const [noGoZones, setNoGoZones] = useState(initialStrategy?.noGoZones || []);

  // Step 3: Conditions (AND/OR logic)
  const [conditions, setConditions] = useState(initialStrategy?.conditions || {
    logic: 'AND', // 'AND' or 'OR'
    groups: []
  });

  // Step 4: Entry Point
  const [entryPoint, setEntryPoint] = useState(initialStrategy?.entryPoint || {
    source: '1_candle_low', // e.g., "1_candle_low", "pattern_high"
    offset: 0,
    offsetType: 'points' // 'points', 'percent'
  });

  // Step 5: Target & Exit
  const [exitRules, setExitRules] = useState(initialStrategy?.exitRules || {
    profitTarget: { enabled: true, value: 50, type: 'points' },
    stopLoss: { enabled: true, value: 30, type: 'points' },
    trailingStop: { enabled: false, value: 20, type: 'points' },
    timeExit: { enabled: true, time: '15:15' }
  });

  // Step 6: Execution Settings
  const [execution, setExecution] = useState(initialStrategy?.execution || {
    orderType: 'MARKET', // MARKET, LIMIT
    quantity: 1,
    lotSize: 50,
    maxSlippage: 0.5,
    entryTime: { start: '09:15', end: '15:00' }
  });

  // ========== Step 1: Chart Selection ==========
  const ChartSelectionStep = () => {
    const availableCharts = [
      { id: 'NIFTY_SPOT', name: 'NIFTY 50 Spot', type: 'spot', underlying: 'NIFTY' },
      { id: 'NIFTY_FUT', name: 'NIFTY Future', type: 'future', underlying: 'NIFTY' },
      { id: 'BANKNIFTY_SPOT', name: 'BANKNIFTY Spot', type: 'spot', underlying: 'BANKNIFTY' },
      { id: 'BANKNIFTY_FUT', name: 'BANKNIFTY Future', type: 'future', underlying: 'BANKNIFTY' }
    ];

    const addChart = (chart) => {
      if (!selectedCharts.find(c => c.id === chart.id)) {
        setSelectedCharts([...selectedCharts, { ...chart, timeframe: '5m' }]);
      }
    };

    const removeChart = (chartId) => {
      setSelectedCharts(selectedCharts.filter(c => c.id !== chartId));
    };

    const updateTimeframe = (chartId, timeframe) => {
      setSelectedCharts(selectedCharts.map(c =>
        c.id === chartId ? { ...c, timeframe } : c
      ));
    };

    return (
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Select Charts</h3>
          <p className="text-sm text-gray-600 mb-4">
            Choose spot and option charts to monitor for this strategy
          </p>

          <div className="grid grid-cols-2 gap-3 mb-6">
            {availableCharts.map(chart => (
              <button
                key={chart.id}
                onClick={() => addChart(chart)}
                className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-all text-left"
              >
                <div className="font-medium text-gray-900">{chart.name}</div>
                <div className="text-xs text-gray-500 mt-1">{chart.type}</div>
              </button>
            ))}
          </div>

          {/* Selected Charts */}
          {selectedCharts.length > 0 && (
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-medium text-gray-900 mb-3">Selected Charts ({selectedCharts.length})</h4>
              <div className="space-y-2">
                {selectedCharts.map(chart => (
                  <div key={chart.id} className="flex items-center justify-between bg-white p-3 rounded border">
                    <div className="flex-1">
                      <div className="font-medium text-gray-900">{chart.name}</div>
                      <div className="text-xs text-gray-500">{chart.underlying}</div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <select
                        value={chart.timeframe}
                        onChange={(e) => updateTimeframe(chart.id, e.target.value)}
                        className="text-sm border border-gray-300 rounded px-2 py-1"
                      >
                        <option value="1m">1 min</option>
                        <option value="5m">5 min</option>
                        <option value="15m">15 min</option>
                        <option value="1h">1 hour</option>
                        <option value="1d">1 day</option>
                      </select>
                      <button
                        onClick={() => removeChart(chart.id)}
                        className="p-1 text-red-600 hover:bg-red-50 rounded"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    );
  };

  // ========== Step 2: No-Go Zones ==========
  const NoGoZonesStep = () => {
    const addZone = () => {
      setNoGoZones([...noGoZones, {
        id: Date.now(),
        type: 'time', // 'time', 'price', 'datetime'
        startTime: '09:15',
        endTime: '09:30',
        description: 'Market opening volatility'
      }]);
    };

    const removeZone = (id) => {
      setNoGoZones(noGoZones.filter(z => z.id !== id));
    };

    const updateZone = (id, field, value) => {
      setNoGoZones(noGoZones.map(z =>
        z.id === id ? { ...z, [field]: value } : z
      ));
    };

    return (
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No-Go Zones</h3>
          <p className="text-sm text-gray-600 mb-4">
            Define time/price zones where trading is NOT allowed
          </p>

          <button
            onClick={addZone}
            className="mb-4 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <Plus className="w-4 h-4" />
            <span>Add Zone</span>
          </button>

          {noGoZones.length === 0 ? (
            <div className="text-center text-gray-500 py-8">
              No zones defined. Add zones to restrict trading during specific times or price ranges.
            </div>
          ) : (
            <div className="space-y-3">
              {noGoZones.map(zone => (
                <div key={zone.id} className="bg-white border rounded-lg p-4">
                  <div className="grid grid-cols-3 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Type</label>
                      <select
                        value={zone.type}
                        onChange={(e) => updateZone(zone.id, 'type', e.target.value)}
                        className="w-full px-3 py-2 border rounded"
                      >
                        <option value="time">Time Zone</option>
                        <option value="price">Price Zone</option>
                        <option value="datetime">Date & Time</option>
                      </select>
                    </div>

                    {zone.type === 'time' && (
                      <>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-1">Start Time</label>
                          <input
                            type="time"
                            value={zone.startTime}
                            onChange={(e) => updateZone(zone.id, 'startTime', e.target.value)}
                            className="w-full px-3 py-2 border rounded"
                          />
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-1">End Time</label>
                          <input
                            type="time"
                            value={zone.endTime}
                            onChange={(e) => updateZone(zone.id, 'endTime', e.target.value)}
                            className="w-full px-3 py-2 border rounded"
                          />
                        </div>
                      </>
                    )}
                  </div>

                  <div className="mt-3 flex items-center justify-between">
                    <input
                      type="text"
                      value={zone.description}
                      onChange={(e) => updateZone(zone.id, 'description', e.target.value)}
                      placeholder="Description (e.g., Market opening)"
                      className="flex-1 px-3 py-1 text-sm border rounded mr-2"
                    />
                    <button
                      onClick={() => removeZone(zone.id)}
                      className="p-2 text-red-600 hover:bg-red-50 rounded"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  };

  // ========== Step 3: Conditions (Patterns, Indicators, Fibonacci) ==========
  const ConditionsStep = () => {
    const addConditionGroup = () => {
      const newGroup = {
        id: Date.now(),
        conditions: [{
          id: Date.now() + 1,
          type: 'pattern', // 'pattern', 'indicator', 'fibonacci'
          pattern: 'RGR',
          point1: '1_candle_high',
          point2: '2_candle_low',
          fibLevel: '0.618',
          comparison: '>',
          value: '0.618'
        }]
      };
      setConditions({
        ...conditions,
        groups: [...conditions.groups, newGroup]
      });
    };

    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Entry Conditions</h3>
            <p className="text-sm text-gray-600 mt-1">
              Define pattern + indicator + Fibonacci conditions with AND/OR logic
            </p>
          </div>
          <select
            value={conditions.logic}
            onChange={(e) => setConditions({ ...conditions, logic: e.target.value })}
            className="px-3 py-2 border rounded font-medium"
          >
            <option value="AND">ALL conditions (AND)</option>
            <option value="OR">ANY condition (OR)</option>
          </select>
        </div>

        <button
          onClick={addConditionGroup}
          className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          <Plus className="w-4 h-4" />
          <span>Add Condition</span>
        </button>

        {conditions.groups.length === 0 ? (
          <div className="text-center text-gray-500 py-8 border-2 border-dashed rounded-lg">
            No conditions added. Click "Add Condition" to start building your strategy logic.
          </div>
        ) : (
          <div className="space-y-4">
            {conditions.groups.map((group, groupIdx) => (
              <div key={group.id} className="bg-white border-2 border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <span className="font-medium text-gray-700">Condition {groupIdx + 1}</span>
                  <button
                    onClick={() => {
                      setConditions({
                        ...conditions,
                        groups: conditions.groups.filter(g => g.id !== group.id)
                      });
                    }}
                    className="text-red-600 hover:bg-red-50 p-1 rounded"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>

                {/* Condition configuration would go here */}
                <div className="bg-gray-50 p-3 rounded text-sm">
                  <div className="grid grid-cols-4 gap-2">
                    <div>
                      <label className="block text-xs text-gray-600 mb-1">Type</label>
                      <select className="w-full px-2 py-1 border rounded text-sm">
                        <option value="pattern">Pattern + Fib</option>
                        <option value="indicator">Indicator</option>
                        <option value="price">Price Action</option>
                      </select>
                    </div>
                    <div>
                      <label className="block text-xs text-gray-600 mb-1">Pattern</label>
                      <select className="w-full px-2 py-1 border rounded text-sm">
                        <option>RGR</option>
                        <option>GRG</option>
                        <option>GR</option>
                        <option>RG</option>
                      </select>
                    </div>
                    <div>
                      <label className="block text-xs text-gray-600 mb-1">Fib Level</label>
                      <select className="w-full px-2 py-1 border rounded text-sm">
                        <option value="0.618">61.8%</option>
                        <option value="0.5">50%</option>
                        <option value="0.382">38.2%</option>
                      </select>
                    </div>
                    <div>
                      <label className="block text-xs text-gray-600 mb-1">Condition</label>
                      <select className="w-full px-2 py-1 border rounded text-sm">
                        <option value=">">Price &gt; Level</option>
                        <option value="<">Price &lt; Level</option>
                        <option value="==">Price == Level</option>
                      </select>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  };

  // ========== Step 4: Entry Point ==========
  const EntryPointStep = () => {
    return (
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Entry Point Logic</h3>
          <p className="text-sm text-gray-600 mb-4">
            Define exactly where to enter based on pattern candles
          </p>

          <div className="bg-white border rounded-lg p-6 space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Entry Price Source
              </label>
              <select
                value={entryPoint.source}
                onChange={(e) => setEntryPoint({ ...entryPoint, source: e.target.value })}
                className="w-full px-3 py-2 border rounded"
              >
                <option value="1_candle_low">1st Candle Low</option>
                <option value="1_candle_high">1st Candle High</option>
                <option value="2_candle_low">2nd Candle Low</option>
                <option value="2_candle_high">2nd Candle High</option>
                <option value="3_candle_low">3rd Candle Low</option>
                <option value="3_candle_high">3rd Candle High</option>
                <option value="pattern_high">Pattern High</option>
                <option value="pattern_low">Pattern Low</option>
                <option value="fibonacci_level">Fibonacci Level</option>
              </select>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Offset Value
                </label>
                <input
                  type="number"
                  value={entryPoint.offset}
                  onChange={(e) => setEntryPoint({ ...entryPoint, offset: parseFloat(e.target.value) })}
                  className="w-full px-3 py-2 border rounded"
                  placeholder="0"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Offset Type
                </label>
                <select
                  value={entryPoint.offsetType}
                  onChange={(e) => setEntryPoint({ ...entryPoint, offsetType: e.target.value })}
                  className="w-full px-3 py-2 border rounded"
                >
                  <option value="points">Points</option>
                  <option value="percent">Percentage</option>
                </select>
              </div>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded p-3 text-sm">
              <strong>Example:</strong> If pattern detected with 1st candle low at 24500,
              and offset is +5 points, entry will be at 24505
            </div>
          </div>
        </div>
      </div>
    );
  };

  // ========== Step 5: Target & Exit ==========
  const TargetExitStep = () => {
    return (
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Exit Rules</h3>
          <p className="text-sm text-gray-600 mb-4">
            Define profit targets, stop loss, and time-based exits
          </p>

          <div className="space-y-4">
            {/* Profit Target */}
            <div className="bg-white border rounded-lg p-4">
              <div className="flex items-center justify-between mb-3">
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={exitRules.profitTarget.enabled}
                    onChange={(e) => setExitRules({
                      ...exitRules,
                      profitTarget: { ...exitRules.profitTarget, enabled: e.target.checked }
                    })}
                    className="rounded"
                  />
                  <span className="font-medium text-gray-900">Profit Target</span>
                </label>
              </div>
              {exitRules.profitTarget.enabled && (
                <div className="grid grid-cols-2 gap-3">
                  <input
                    type="number"
                    value={exitRules.profitTarget.value}
                    onChange={(e) => setExitRules({
                      ...exitRules,
                      profitTarget: { ...exitRules.profitTarget, value: parseFloat(e.target.value) }
                    })}
                    className="px-3 py-2 border rounded"
                    placeholder="50"
                  />
                  <select
                    value={exitRules.profitTarget.type}
                    onChange={(e) => setExitRules({
                      ...exitRules,
                      profitTarget: { ...exitRules.profitTarget, type: e.target.value }
                    })}
                    className="px-3 py-2 border rounded"
                  >
                    <option value="points">Points</option>
                    <option value="percent">Percentage</option>
                  </select>
                </div>
              )}
            </div>

            {/* Stop Loss */}
            <div className="bg-white border rounded-lg p-4">
              <div className="flex items-center justify-between mb-3">
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={exitRules.stopLoss.enabled}
                    onChange={(e) => setExitRules({
                      ...exitRules,
                      stopLoss: { ...exitRules.stopLoss, enabled: e.target.checked }
                    })}
                    className="rounded"
                  />
                  <span className="font-medium text-gray-900">Stop Loss</span>
                </label>
              </div>
              {exitRules.stopLoss.enabled && (
                <div className="grid grid-cols-2 gap-3">
                  <input
                    type="number"
                    value={exitRules.stopLoss.value}
                    onChange={(e) => setExitRules({
                      ...exitRules,
                      stopLoss: { ...exitRules.stopLoss, value: parseFloat(e.target.value) }
                    })}
                    className="px-3 py-2 border rounded"
                    placeholder="30"
                  />
                  <select
                    value={exitRules.stopLoss.type}
                    onChange={(e) => setExitRules({
                      ...exitRules,
                      stopLoss: { ...exitRules.stopLoss, type: e.target.value }
                    })}
                    className="px-3 py-2 border rounded"
                  >
                    <option value="points">Points</option>
                    <option value="percent">Percentage</option>
                  </select>
                </div>
              )}
            </div>

            {/* Time Exit */}
            <div className="bg-white border rounded-lg p-4">
              <div className="flex items-center justify-between mb-3">
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={exitRules.timeExit.enabled}
                    onChange={(e) => setExitRules({
                      ...exitRules,
                      timeExit: { ...exitRules.timeExit, enabled: e.target.checked }
                    })}
                    className="rounded"
                  />
                  <span className="font-medium text-gray-900">Time-Based Exit</span>
                </label>
              </div>
              {exitRules.timeExit.enabled && (
                <input
                  type="time"
                  value={exitRules.timeExit.time}
                  onChange={(e) => setExitRules({
                    ...exitRules,
                    timeExit: { ...exitRules.timeExit, time: e.target.value }
                  })}
                  className="w-full px-3 py-2 border rounded"
                />
              )}
            </div>
          </div>
        </div>
      </div>
    );
  };

  // ========== Step 6: Execution Settings ==========
  const ExecutionStep = () => {
    return (
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Order Execution</h3>
          <p className="text-sm text-gray-600 mb-4">
            Configure how orders will be executed
          </p>

          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Order Type</label>
                <select
                  value={execution.orderType}
                  onChange={(e) => setExecution({ ...execution, orderType: e.target.value })}
                  className="w-full px-3 py-2 border rounded"
                >
                  <option value="MARKET">Market Order</option>
                  <option value="LIMIT">Limit Order</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Quantity (Lots)</label>
                <input
                  type="number"
                  value={execution.quantity}
                  onChange={(e) => setExecution({ ...execution, quantity: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 border rounded"
                  min="1"
                />
              </div>
            </div>

            <div className="bg-yellow-50 border border-yellow-200 rounded p-4">
              <div className="font-medium text-yellow-900 mb-2">Trading Window</div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs text-yellow-700 mb-1">Start Time</label>
                  <input
                    type="time"
                    value={execution.entryTime.start}
                    onChange={(e) => setExecution({
                      ...execution,
                      entryTime: { ...execution.entryTime, start: e.target.value }
                    })}
                    className="w-full px-2 py-1 border rounded text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs text-yellow-700 mb-1">End Time</label>
                  <input
                    type="time"
                    value={execution.entryTime.end}
                    onChange={(e) => setExecution({
                      ...execution,
                      entryTime: { ...execution.entryTime, end: e.target.value }
                    })}
                    className="w-full px-2 py-1 border rounded text-sm"
                  />
                </div>
              </div>
              <p className="text-xs text-yellow-700 mt-2">
                Orders will only be placed within this time window
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  };

  // Render current step
  const renderStep = () => {
    switch (currentStep) {
      case 1: return <ChartSelectionStep />;
      case 2: return <NoGoZonesStep />;
      case 3: return <ConditionsStep />;
      case 4: return <EntryPointStep />;
      case 5: return <TargetExitStep />;
      case 6: return <ExecutionStep />;
      default: return null;
    }
  };

  const handleSave = () => {
    const strategy = {
      name: strategyName,
      strategyType: 'options',
      charts: selectedCharts,
      noGoZones,
      conditions,
      entryPoint,
      exitRules,
      execution,
      createdAt: new Date().toISOString()
    };
    onSave(strategy);
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header with Strategy Name */}
      <div className="px-6 py-4 border-b">
        <input
          type="text"
          value={strategyName}
          onChange={(e) => setStrategyName(e.target.value)}
          placeholder="Enter strategy name..."
          className="text-xl font-semibold w-full px-3 py-2 border-b-2 border-transparent focus:border-blue-500 outline-none"
        />
      </div>

      {/* Step Progress */}
      <div className="px-6 py-4 border-b bg-gray-50">
        <div className="flex items-center justify-between">
          {STEPS.map((step, idx) => (
            <React.Fragment key={step.id}>
              <div
                className={`flex items-center cursor-pointer ${
                  currentStep === step.id ? 'text-blue-600' : 'text-gray-400'
                }`}
                onClick={() => setCurrentStep(step.id)}
              >
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center ${
                    currentStep === step.id
                      ? 'bg-blue-600 text-white'
                      : currentStep > step.id
                      ? 'bg-green-500 text-white'
                      : 'bg-gray-200 text-gray-600'
                  }`}
                >
                  {currentStep > step.id ? <Check className="w-4 h-4" /> : step.id}
                </div>
                <div className="ml-2 hidden md:block">
                  <div className="text-xs font-medium">{step.name}</div>
                </div>
              </div>
              {idx < STEPS.length - 1 && (
                <div className="flex-1 h-0.5 bg-gray-300 mx-2" />
              )}
            </React.Fragment>
          ))}
        </div>
      </div>

      {/* Step Content */}
      <div className="flex-1 overflow-auto px-6 py-6">
        {renderStep()}
      </div>

      {/* Navigation Footer */}
      <div className="px-6 py-4 border-t bg-gray-50 flex items-center justify-between">
        <button
          onClick={() => currentStep > 1 && setCurrentStep(currentStep - 1)}
          disabled={currentStep === 1}
          className="flex items-center space-x-2 px-4 py-2 border rounded-lg hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <ChevronLeft className="w-4 h-4" />
          <span>Previous</span>
        </button>

        <div className="flex items-center space-x-3">
          <button
            onClick={onCancel}
            className="px-4 py-2 border rounded-lg hover:bg-gray-100"
          >
            Cancel
          </button>

          {currentStep < 6 ? (
            <button
              onClick={() => setCurrentStep(currentStep + 1)}
              className="flex items-center space-x-2 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <span>Next</span>
              <ChevronRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              onClick={handleSave}
              className="flex items-center space-x-2 px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
            >
              <Save className="w-4 h-4" />
              <span>Save Strategy</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default MultiStepStrategyBuilder;
