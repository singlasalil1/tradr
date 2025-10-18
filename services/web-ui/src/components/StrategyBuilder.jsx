import React, { useState, useEffect } from 'react';
import { Plus, Trash2, Download, Copy, Settings, TrendingUp, Code } from 'lucide-react';
import { generateStrategyYAML, indicatorPresets, operators, strategyTemplates } from '../utils/yamlGenerator';

const StrategyBuilder = ({ onSave, onCancel, initialStrategy = null }) => {
  const [strategy, setStrategy] = useState({
    name: '',
    symbol: '',
    exchange: 'NSE',
    quantity: 10,
    broker: {
      type: 'paper',
      trading_mode: 'paper',
      initial_capital: 100000.0,
      enable_real_orders: false,
      max_daily_loss: 5000.0,
      max_position_size: 10000.0
    },
    settings: {
      max_open_positions: 6,
      risk_per_trade: 0.02,
      default_quantity: 120
    },
    indicators: {},
    entryCondition: {
      operator: '>',
      left: '',
      right: ''
    },
    exitCondition: {
      operator: '<',
      left: '',
      right: ''
    }
  });

  const [yamlPreview, setYamlPreview] = useState('');
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [copiedYAML, setCopiedYAML] = useState(false);

  useEffect(() => {
    if (initialStrategy) {
      // Merge initialStrategy with default strategy structure
      setStrategy(prev => {
        const merged = {
          ...prev,
          name: initialStrategy.name || prev.name,
          symbol: initialStrategy.symbol || prev.symbol,
          exchange: initialStrategy.exchange || prev.exchange,
          quantity: initialStrategy.quantity || prev.quantity,
          broker: initialStrategy.broker || prev.broker,
          settings: initialStrategy.settings || prev.settings,
          indicators: initialStrategy.indicators && Object.keys(initialStrategy.indicators).length > 0
            ? initialStrategy.indicators
            : prev.indicators,
          entryCondition: initialStrategy.entryCondition || prev.entryCondition,
          exitCondition: initialStrategy.exitCondition || prev.exitCondition,
          description: initialStrategy.description || prev.description
        };
        return merged;
      });
    }
  }, [initialStrategy]);

  useEffect(() => {
    // Update YAML preview whenever strategy changes
    if (strategy.name && strategy.symbol && Object.keys(strategy.indicators).length > 0) {
      const yaml = generateStrategyYAML(strategy);
      setYamlPreview(yaml);
    } else {
      // Provide helpful feedback
      let message = '# YAML Preview\n\n';
      if (!strategy.name) {
        message += '# ⚠️  Please enter a strategy name\n';
      }
      if (!strategy.symbol) {
        message += '# ⚠️  Please enter a stock symbol\n';
      }
      if (Object.keys(strategy.indicators).length === 0) {
        message += '# ⚠️  Please add at least one indicator\n';
      }
      message += '\n# Once all required fields are filled, your YAML will appear here...';
      setYamlPreview(message);
    }
  }, [strategy]);

  const handleLoadTemplate = (templateKey) => {
    const template = strategyTemplates[templateKey];
    if (template) {
      setStrategy({
        ...strategy,
        name: template.name,
        indicators: template.indicators,
        entryCondition: template.entryCondition,
        exitCondition: template.exitCondition
      });
    }
  };

  const handleAddIndicator = () => {
    const indicatorName = `indicator_${Object.keys(strategy.indicators).length + 1}`;
    setStrategy({
      ...strategy,
      indicators: {
        ...strategy.indicators,
        [indicatorName]: {
          type: 'EMA',
          numeric_params: { period: 9 },
          price_source: 'CLOSE'
        }
      }
    });
  };

  const handleRemoveIndicator = (indicatorName) => {
    const newIndicators = { ...strategy.indicators };
    delete newIndicators[indicatorName];
    setStrategy({ ...strategy, indicators: newIndicators });
  };

  const handleIndicatorChange = (indicatorName, field, value) => {
    const newIndicators = { ...strategy.indicators };

    if (field === 'type') {
      // When changing indicator type, reset params to defaults
      const preset = indicatorPresets[value];
      const defaultParams = {};
      preset.params.forEach(param => {
        defaultParams[param.name] = param.default;
      });
      newIndicators[indicatorName] = {
        type: value,
        numeric_params: defaultParams,
        price_source: preset.price_sources[0] || 'CLOSE'
      };
    } else if (field === 'price_source') {
      newIndicators[indicatorName].price_source = value;
    } else if (field.startsWith('param_')) {
      const paramName = field.replace('param_', '');
      newIndicators[indicatorName].numeric_params[paramName] = parseFloat(value);
    }

    setStrategy({ ...strategy, indicators: newIndicators });
  };

  const handleIndicatorNameChange = (oldName, newName) => {
    if (newName && newName !== oldName && !strategy.indicators[newName]) {
      const newIndicators = {};
      Object.keys(strategy.indicators).forEach(key => {
        if (key === oldName) {
          newIndicators[newName] = strategy.indicators[key];
        } else {
          newIndicators[key] = strategy.indicators[key];
        }
      });
      setStrategy({ ...strategy, indicators: newIndicators });
    }
  };

  const handleConditionChange = (conditionType, field, value) => {
    setStrategy({
      ...strategy,
      [conditionType]: {
        ...strategy[conditionType],
        [field]: value
      }
    });
  };

  const handleDownloadYAML = () => {
    const blob = new Blob([yamlPreview], { type: 'text/yaml' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${strategy.symbol || 'strategy'}_${strategy.name.replace(/\s+/g, '_').toLowerCase()}.yaml`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const handleCopyYAML = () => {
    navigator.clipboard.writeText(yamlPreview);
    setCopiedYAML(true);
    setTimeout(() => setCopiedYAML(false), 2000);
  };

  const handleSave = () => {
    if (onSave) {
      onSave({ ...strategy, yaml: yamlPreview });
    }
  };

  const getIndicatorOptions = () => {
    return Object.keys(strategy.indicators).concat(['price', ...Object.keys(indicatorPresets).map(k => k.toLowerCase())]);
  };

  return (
    <div className="flex flex-col h-full">
      {/* Top Action Bar - Fixed */}
      <div className="flex items-center justify-between px-6 py-3 bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-500 rounded-lg flex items-center justify-center">
            <Code className="w-4 h-4 text-white" />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-gray-900">Strategy Builder</h4>
            <p className="text-xs text-gray-500">{strategy.name || 'Untitled Strategy'}</p>
          </div>
        </div>
        <div className="flex items-center space-x-3">
          {onCancel && (
            <button
              onClick={onCancel}
              className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors border border-gray-200"
            >
              Cancel
            </button>
          )}
          <button
            onClick={handleSave}
            disabled={!strategy.name || !strategy.symbol || Object.keys(strategy.indicators).length === 0}
            className="px-4 py-2 text-sm font-medium bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
          >
            Save Strategy
          </button>
        </div>
      </div>

      {/* Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 flex-1 overflow-hidden p-6">
        {/* Left Panel - Strategy Configuration */}
        <div className="space-y-6 overflow-y-auto pr-2">
        {/* Templates - Only show if no initial strategy */}
        {!initialStrategy && (
          <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg border border-blue-200 p-4">
            <h4 className="text-sm font-semibold text-gray-900 mb-3">Quick Start Templates</h4>
            <div className="grid grid-cols-3 gap-2">
              {Object.entries(strategyTemplates).map(([key, template]) => (
                <button
                  key={key}
                  onClick={() => handleLoadTemplate(key)}
                  className="px-3 py-2 bg-white border border-blue-200 rounded-lg hover:bg-blue-50 transition-colors text-xs font-medium text-gray-700"
                >
                  {template.name.split(' ')[0]}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Basic Information */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-3">Basic Information</h4>
          <div className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-gray-700 mb-1">Strategy Name *</label>
              <input
                type="text"
                value={strategy.name}
                onChange={(e) => setStrategy({ ...strategy, name: e.target.value })}
                placeholder="My Trading Strategy"
                className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-gray-700 mb-1">Symbol *</label>
                <input
                  type="text"
                  value={strategy.symbol}
                  onChange={(e) => setStrategy({ ...strategy, symbol: e.target.value.toUpperCase() })}
                  placeholder="AAPL"
                  className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-700 mb-1">Exchange</label>
                <input
                  type="text"
                  value={strategy.exchange}
                  onChange={(e) => setStrategy({ ...strategy, exchange: e.target.value.toUpperCase() })}
                  placeholder="NSE"
                  className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-gray-700 mb-1">Quantity</label>
              <input
                type="number"
                value={strategy.quantity}
                onChange={(e) => setStrategy({ ...strategy, quantity: parseInt(e.target.value) || 10 })}
                className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        </div>

        {/* Indicators */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between mb-3">
            <h4 className="text-sm font-semibold text-gray-900">Indicators</h4>
            <button
              onClick={handleAddIndicator}
              className="flex items-center space-x-1 px-2 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
            >
              <Plus className="w-3 h-3" />
              <span>Add</span>
            </button>
          </div>

          <div className="space-y-3">
            {Object.entries(strategy.indicators).map(([indicatorName, indicator]) => {
              const preset = indicatorPresets[indicator.type];
              return (
                <div key={indicatorName} className="border border-gray-200 rounded-lg p-3 bg-gray-50">
                  <div className="flex items-center justify-between mb-2">
                    <input
                      type="text"
                      value={indicatorName}
                      onChange={(e) => handleIndicatorNameChange(indicatorName, e.target.value)}
                      className="text-xs font-medium text-gray-900 bg-transparent border-b border-transparent hover:border-gray-300 focus:outline-none focus:border-blue-500 px-1"
                    />
                    <button
                      onClick={() => handleRemoveIndicator(indicatorName)}
                      className="text-red-600 hover:text-red-700"
                    >
                      <Trash2 className="w-3 h-3" />
                    </button>
                  </div>

                  <div className="space-y-2">
                    <div>
                      <label className="block text-xs font-medium text-gray-600 mb-1">Type</label>
                      <select
                        value={indicator.type}
                        onChange={(e) => handleIndicatorChange(indicatorName, 'type', e.target.value)}
                        className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        {Object.keys(indicatorPresets).map(type => (
                          <option key={type} value={type}>{type}</option>
                        ))}
                      </select>
                    </div>

                    {preset?.params.map(param => (
                      <div key={param.name}>
                        <label className="block text-xs font-medium text-gray-600 mb-1">
                          {param.label}
                        </label>
                        <input
                          type="number"
                          value={indicator.numeric_params[param.name] || param.default}
                          onChange={(e) => handleIndicatorChange(indicatorName, `param_${param.name}`, e.target.value)}
                          min={param.min}
                          max={param.max}
                          step={param.step || 1}
                          className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                    ))}

                    {preset?.price_sources && preset.price_sources.length > 0 && (
                      <div>
                        <label className="block text-xs font-medium text-gray-600 mb-1">Price Source</label>
                        <select
                          value={indicator.price_source}
                          onChange={(e) => handleIndicatorChange(indicatorName, 'price_source', e.target.value)}
                          className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                          {preset.price_sources.map(source => (
                            <option key={source} value={source}>{source}</option>
                          ))}
                        </select>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}

            {Object.keys(strategy.indicators).length === 0 && (
              <p className="text-xs text-gray-500 text-center py-4">
                No indicators added yet. Click "Add" to create one.
              </p>
            )}
          </div>
        </div>

        {/* Entry Condition */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-3">Entry Condition</h4>
          <div className="grid grid-cols-3 gap-2">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Left</label>
              <input
                type="text"
                value={strategy.entryCondition.left}
                onChange={(e) => handleConditionChange('entryCondition', 'left', e.target.value)}
                placeholder="fast_ema"
                className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Operator</label>
              <select
                value={strategy.entryCondition.operator}
                onChange={(e) => handleConditionChange('entryCondition', 'operator', e.target.value)}
                className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                {operators.map(op => (
                  <option key={op.value} value={op.value}>{op.value}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Right</label>
              <input
                type="text"
                value={strategy.entryCondition.right}
                onChange={(e) => handleConditionChange('entryCondition', 'right', e.target.value)}
                placeholder="slow_ema"
                className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        </div>

        {/* Exit Condition */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-3">Exit Condition</h4>
          <div className="grid grid-cols-3 gap-2">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Left</label>
              <input
                type="text"
                value={strategy.exitCondition.left}
                onChange={(e) => handleConditionChange('exitCondition', 'left', e.target.value)}
                placeholder="fast_ema"
                className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Operator</label>
              <select
                value={strategy.exitCondition.operator}
                onChange={(e) => handleConditionChange('exitCondition', 'operator', e.target.value)}
                className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                {operators.map(op => (
                  <option key={op.value} value={op.value}>{op.value}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Right</label>
              <input
                type="text"
                value={strategy.exitCondition.right}
                onChange={(e) => handleConditionChange('exitCondition', 'right', e.target.value)}
                placeholder="slow_ema"
                className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        </div>

        {/* Advanced Settings */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="flex items-center justify-between w-full text-sm font-semibold text-gray-900 mb-3"
          >
            <span>Advanced Settings</span>
            <Settings className={`w-4 h-4 transition-transform ${showAdvanced ? 'rotate-90' : ''}`} />
          </button>

          {showAdvanced && (
            <div className="space-y-3 pt-2 border-t border-gray-200">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Initial Capital</label>
                  <input
                    type="number"
                    value={strategy.broker.initial_capital}
                    onChange={(e) => setStrategy({
                      ...strategy,
                      broker: { ...strategy.broker, initial_capital: parseFloat(e.target.value) }
                    })}
                    className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Max Daily Loss</label>
                  <input
                    type="number"
                    value={strategy.broker.max_daily_loss}
                    onChange={(e) => setStrategy({
                      ...strategy,
                      broker: { ...strategy.broker, max_daily_loss: parseFloat(e.target.value) }
                    })}
                    className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Max Positions</label>
                  <input
                    type="number"
                    value={strategy.settings.max_open_positions}
                    onChange={(e) => setStrategy({
                      ...strategy,
                      settings: { ...strategy.settings, max_open_positions: parseInt(e.target.value) }
                    })}
                    className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Risk Per Trade</label>
                  <input
                    type="number"
                    step="0.01"
                    value={strategy.settings.risk_per_trade}
                    onChange={(e) => setStrategy({
                      ...strategy,
                      settings: { ...strategy.settings, risk_per_trade: parseFloat(e.target.value) }
                    })}
                    className="w-full px-2 py-1.5 text-xs border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

        {/* Right Panel - YAML Preview */}
        <div className="bg-white rounded-lg border border-gray-200 p-4 flex flex-col overflow-hidden">
          <div className="flex items-center justify-between mb-3">
            <h4 className="text-sm font-semibold text-gray-900">YAML Preview</h4>
            <div className="flex items-center space-x-2">
              <button
                onClick={handleCopyYAML}
                className="flex items-center space-x-1 px-3 py-1.5 text-xs border border-gray-200 rounded hover:bg-gray-50 transition-colors"
              >
                <Copy className="w-3 h-3" />
                <span>{copiedYAML ? 'Copied!' : 'Copy'}</span>
              </button>
              <button
                onClick={handleDownloadYAML}
                disabled={!strategy.name || !strategy.symbol}
                className="flex items-center space-x-1 px-3 py-1.5 text-xs bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Download className="w-3 h-3" />
                <span>Download</span>
              </button>
            </div>
          </div>

          <div className="flex-1 overflow-hidden">
            <pre className="text-xs font-mono bg-gray-900 text-green-400 p-4 rounded-lg h-full overflow-y-auto whitespace-pre">
              {yamlPreview}
            </pre>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StrategyBuilder;
