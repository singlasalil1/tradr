// YAML Generator for HFT Bot Strategy Configurations

export const generateStrategyYAML = (strategy) => {
  const {
    name,
    symbol,
    exchange = 'NSE',
    quantity = 10,
    broker = {},
    settings = {},
    indicators = {},
    entryCondition = {},
    exitCondition = {}
  } = strategy;

  // Generate timestamp
  const timestamp = new Date().toISOString();

  // Build YAML string
  let yaml = `# Generated on: ${timestamp}\n`;
  yaml += `# Strategy: ${name}\n`;
  yaml += `\n`;

  // Strategy name
  yaml += `name: ${name}\n`;
  yaml += `\n`;

  // Broker configuration
  yaml += `broker:\n`;
  yaml += `  type: ${broker.type || 'paper'}\n`;
  yaml += `  trading_mode: ${broker.trading_mode || 'paper'}\n`;
  yaml += `  initial_capital: ${broker.initial_capital || 100000.0}\n`;
  yaml += `  enable_real_orders: ${broker.enable_real_orders || false}\n`;
  yaml += `  max_daily_loss: ${broker.max_daily_loss || 5000.0}\n`;
  yaml += `  max_position_size: ${broker.max_position_size || 10000.0}\n`;
  yaml += `\n`;

  // Settings
  yaml += `settings:\n`;
  yaml += `  max_open_positions: ${settings.max_open_positions || 6}\n`;
  yaml += `  risk_per_trade: ${settings.risk_per_trade || 0.02}\n`;
  yaml += `  default_quantity: ${settings.default_quantity || 120}\n`;
  yaml += `\n`;

  // Indicators
  yaml += `indicators:\n`;
  Object.entries(indicators).forEach(([key, indicator]) => {
    yaml += `  ${key}:\n`;
    yaml += `    type: ${indicator.type}\n`;
    if (indicator.numeric_params) {
      yaml += `    numeric_params:\n`;
      Object.entries(indicator.numeric_params).forEach(([param, value]) => {
        yaml += `      ${param}: ${value}\n`;
      });
    }
    if (indicator.price_source) {
      yaml += `    price_source: ${indicator.price_source}\n`;
    }
  });
  yaml += `\n`;

  // Entry rule
  yaml += `entry_rule:\n`;
  yaml += `  condition:\n`;
  yaml += `    operator: '${entryCondition.operator || '>'}'\n`;
  yaml += `    left: ${entryCondition.left || 'fast_ema'}\n`;
  yaml += `    right: ${entryCondition.right || 'slow_ema'}\n`;
  yaml += `\n`;

  // Exit rule
  yaml += `exit_rule:\n`;
  yaml += `  condition:\n`;
  yaml += `    operator: ${exitCondition.operator || '<'}\n`;
  yaml += `    left: ${exitCondition.left || 'fast_ema'}\n`;
  yaml += `    right: ${exitCondition.right || 'slow_ema'}\n`;
  yaml += `\n`;

  // Instruments
  yaml += `instruments:\n`;
  yaml += `- symbol: ${symbol}\n`;
  yaml += `  exchange: ${exchange}\n`;
  yaml += `  quantity: ${quantity}\n`;

  return yaml;
};

// Generate YAML for Options Strategy
// Helper function to generate condition YAML
const generateConditionYAML = (condition, indent = 4) => {
  const spaces = ' '.repeat(indent);
  let yaml = '';
  
  yaml += `${spaces}watch_instrument: ${condition.watchInstrument || ''}\n`;
  yaml += `${spaces}indicator: ${condition.indicator || ''}\n`;
  yaml += `${spaces}operator: ${condition.operator || '>'}\n`;
  yaml += `${spaces}value: ${condition.value || ''}\n`;
  
  return yaml;
};

// Helper function to generate inner group YAML
const generateInnerGroupYAML = (innerGroup, indent = 6) => {
  const spaces = ' '.repeat(indent);
  let yaml = '';
  
  yaml += `${spaces}- condition_logic: ${innerGroup.conditionLogic || 'AND'}\n`;
  yaml += `${spaces}  conditions:\n`;
  
  if (innerGroup.conditions && innerGroup.conditions.length > 0) {
    innerGroup.conditions.forEach(condition => {
      yaml += `${spaces}  - \n${generateConditionYAML(condition, indent + 4)}`;
    });
  } else {
    yaml += `${spaces}  []\n`;
  }
  
  return yaml;
};

// Helper function to generate outer group YAML
const generateOuterGroupYAML = (outerGroup, indent = 4) => {
  const spaces = ' '.repeat(indent);
  let yaml = '';
  
  yaml += `${spaces}- inner_logic: ${outerGroup.innerLogic || 'OR'}\n`;
  yaml += `${spaces}  inner_condition_groups:\n`;
  
  if (outerGroup.innerConditionGroups && outerGroup.innerConditionGroups.length > 0) {
    outerGroup.innerConditionGroups.forEach(innerGroup => {
      yaml += generateInnerGroupYAML(innerGroup, indent + 4);
    });
  } else {
    yaml += `${spaces}  []\n`;
  }
  
  return yaml;
};

export const generateOptionsStrategyYAML = (strategy) => {
  const {
    name,
    description,
    selectedSpots = [],
    selectedOptions = [],
    indicators = [],
    goZone = {},
    basicConditionGroups = [],
    basicGroupsLogic = 'OR',
    targetLogic = {},
    entryCondition = { instrumentGroups: [] },
    exitCondition = { instrumentGroups: [] },
    broker = {},
    settings = {}
  } = strategy;

  // Generate timestamp
  const timestamp = new Date().toISOString();

  // Build YAML string
  let yaml = `# Generated on: ${timestamp}\n`;
  yaml += `# Options Strategy: ${name}\n`;
  if (description) {
    yaml += `# Description: ${description}\n`;
  }
  yaml += `\n`;

  // Strategy name
  yaml += `name: ${name}\n`;
  yaml += `strategy_type: options\n`;
  yaml += `\n`;

  // Broker configuration
  yaml += `broker:\n`;
  yaml += `  type: ${broker.type || 'paper'}\n`;
  yaml += `  trading_mode: ${broker.trading_mode || 'paper'}\n`;
  yaml += `  initial_capital: ${broker.initial_capital || 100000.0}\n`;
  yaml += `  enable_real_orders: ${broker.enable_real_orders || false}\n`;
  yaml += `  max_daily_loss: ${broker.max_daily_loss || 5000.0}\n`;
  yaml += `  max_position_size: ${broker.max_position_size || 10000.0}\n`;
  yaml += `\n`;

  // Settings
  yaml += `settings:\n`;
  yaml += `  max_open_positions: ${settings.max_open_positions || 6}\n`;
  yaml += `  risk_per_trade: ${settings.risk_per_trade || 0.02}\n`;
  yaml += `  default_quantity: ${settings.default_quantity || 1}\n`;
  yaml += `\n`;

  // Instruments (Spots)
  if (selectedSpots.length > 0) {
    yaml += `spot_instruments:\n`;
    selectedSpots.forEach(spot => {
      yaml += `- symbol: ${spot}\n`;
      yaml += `  exchange: NSE\n`;
    });
    yaml += `\n`;
  }

  // Options Instruments
  if (selectedOptions.length > 0) {
    yaml += `options_instruments:\n`;
    selectedOptions.forEach(option => {
      yaml += `- symbol: ${option.spot}\n`;
      yaml += `  strike: ${option.strike}\n`;
      yaml += `  option_type: ${option.type}\n`;
      yaml += `  premium: ${option.premium || 0}\n`;
      yaml += `  exchange: NFO\n`;
    });
    yaml += `\n`;
  }

  // Indicators
  if (indicators.length > 0) {
    yaml += `indicators:\n`;
    indicators.forEach((indicator, idx) => {
      yaml += `  indicator_${idx + 1}:\n`;
      yaml += `    type: ${indicator.name}\n`;
      if (indicator.params && Object.keys(indicator.params).length > 0) {
        yaml += `    params:\n`;
        Object.entries(indicator.params).forEach(([param, value]) => {
          yaml += `      ${param}: ${value}\n`;
        });
      }
    });
    yaml += `\n`;
  }

  // Go Zone
  if (goZone.enabled) {
    yaml += `go_zone:\n`;
    yaml += `  enabled: true\n`;
    yaml += `  min: ${goZone.min || 0}\n`;
    yaml += `  max: ${goZone.max || 0}\n`;

    // Go Zone Conditions (Grouped)
    if (goZone.conditionGroups && goZone.conditionGroups.length > 0) {
      yaml += `  group_logic: ${goZone.groupLogicOperator || 'OR'}\n`;
      yaml += `  groups:\n`;
      goZone.conditionGroups.forEach((group, groupIdx) => {
        yaml += `  - group_id: ${groupIdx + 1}\n`;
        yaml += `    logic_operator: ${group.logicOperator}\n`;
        yaml += `    conditions:\n`;
        group.conditions.forEach(condition => {
          yaml += `    - instrument: ${condition.instrument || ''}\n`;
          yaml += `      indicator: ${condition.indicator || ''}\n`;
          yaml += `      operator: '${condition.comparison || '>'}'\n`;
          yaml += `      value: ${condition.value || 0}\n`;
        });
      });
    }
    yaml += `\n`;
  }

  // Basic Conditions (Grouped)
  if (basicConditionGroups.length > 0) {
    yaml += `basic_conditions:\n`;
    yaml += `  group_logic: ${basicGroupsLogic}\n`;
    yaml += `  groups:\n`;
    basicConditionGroups.forEach((group, groupIdx) => {
      yaml += `  - group_id: ${groupIdx + 1}\n`;
      yaml += `    logic_operator: ${group.logicOperator}\n`;
      yaml += `    conditions:\n`;
      group.conditions.forEach(condition => {
        yaml += `    - instrument: ${condition.instrument || ''}\n`;
        yaml += `      indicator: ${condition.indicator || ''}\n`;
        yaml += `      operator: '${condition.comparison || '>'}'\n`;
        yaml += `      value: ${condition.value || 0}\n`;
      });
    });
    yaml += `\n`;
  }

  // Target Logic
  if (targetLogic.type) {
    yaml += `target_logic:\n`;
    yaml += `  type: ${targetLogic.type}\n`;
    yaml += `  value: ${targetLogic.value || 0}\n`;
    yaml += `\n`;
  }

  // Entry Condition
  yaml += `entry_rule:\n`;
  yaml += `  global_logic: ${entryCondition.globalLogic || 'OR'}\n`;
  yaml += `  instrument_groups:\n`;
  
  if (entryCondition.instrumentGroups && entryCondition.instrumentGroups.length > 0) {
    entryCondition.instrumentGroups.forEach(instGroup => {
      yaml += `  - trade_instrument: ${instGroup.tradeInstrument || ''}\n`;
      yaml += `    outer_logic: ${instGroup.outerLogic || 'OR'}\n`;
      yaml += `    outer_condition_groups:\n`;
      
      if (instGroup.outerConditionGroups && instGroup.outerConditionGroups.length > 0) {
        instGroup.outerConditionGroups.forEach(outerGroup => {
          yaml += generateOuterGroupYAML(outerGroup, 6);
        });
      } else {
        yaml += `      []\n`;
      }
    });
  } else {
    yaml += `  []\n`;
  }
  yaml += `\n`;

  // Exit Condition
  yaml += `exit_condition:\n`;
  yaml += `  type: ${exitCondition.type || 'target'}\n`;
  yaml += `  value: ${exitCondition.value || ''}\n`;
  yaml += `  global_logic: ${exitCondition.globalLogic || 'OR'}\n`;
  yaml += `  instrument_groups:\n`;
  
  if (exitCondition.instrumentGroups && exitCondition.instrumentGroups.length > 0) {
    exitCondition.instrumentGroups.forEach(group => {
      yaml += `  - trade_instrument: ${group.tradeInstrument || ''}\n`;
      yaml += `    outer_logic: ${group.outerLogic || 'OR'}\n`;
      yaml += `    outer_condition_groups:\n`;
      
      if (group.outerConditionGroups && group.outerConditionGroups.length > 0) {
        group.outerConditionGroups.forEach(outerGroup => {
          yaml += generateOuterGroupYAML(outerGroup, 6);
        });
      } else {
        yaml += `      []\n`;
      }
    });
  } else {
    yaml += `  []\n`;
  }
  yaml += `\n`;

  return yaml;
};

// Preset indicator configurations
export const indicatorPresets = {
  EMA: {
    type: 'EMA',
    params: [
      { name: 'period', label: 'Period', type: 'number', default: 9, min: 2, max: 200 }
    ],
    price_sources: ['OPEN', 'HIGH', 'LOW', 'CLOSE']
  },
  SMA: {
    type: 'SMA',
    params: [
      { name: 'period', label: 'Period', type: 'number', default: 20, min: 2, max: 200 }
    ],
    price_sources: ['OPEN', 'HIGH', 'LOW', 'CLOSE']
  },
  RSI: {
    type: 'RSI',
    params: [
      { name: 'period', label: 'Period', type: 'number', default: 14, min: 2, max: 50 }
    ],
    price_sources: ['CLOSE']
  },
  MACD: {
    type: 'MACD',
    params: [
      { name: 'fast_period', label: 'Fast Period', type: 'number', default: 12, min: 2, max: 50 },
      { name: 'slow_period', label: 'Slow Period', type: 'number', default: 26, min: 2, max: 100 },
      { name: 'signal_period', label: 'Signal Period', type: 'number', default: 9, min: 2, max: 50 }
    ],
    price_sources: ['CLOSE']
  },
  BBANDS: {
    type: 'BBANDS',
    params: [
      { name: 'period', label: 'Period', type: 'number', default: 20, min: 2, max: 100 },
      { name: 'std_dev', label: 'Std Deviation', type: 'number', default: 2, min: 1, max: 5, step: 0.1 }
    ],
    price_sources: ['CLOSE']
  },
  ATR: {
    type: 'ATR',
    params: [
      { name: 'period', label: 'Period', type: 'number', default: 14, min: 2, max: 50 }
    ],
    price_sources: []
  },
  STOCH: {
    type: 'STOCH',
    params: [
      { name: 'k_period', label: 'K Period', type: 'number', default: 14, min: 2, max: 50 },
      { name: 'd_period', label: 'D Period', type: 'number', default: 3, min: 2, max: 20 }
    ],
    price_sources: []
  }
};

// Operators for conditions
export const operators = [
  { value: '>', label: 'Greater Than (>)' },
  { value: '<', label: 'Less Than (<)' },
  { value: '>=', label: 'Greater Than or Equal (>=)' },
  { value: '<=', label: 'Less Than or Equal (<=)' },
  { value: '==', label: 'Equal To (==)' },
  { value: 'crosses_above', label: 'Crosses Above' },
  { value: 'crosses_below', label: 'Crosses Below' }
];

// Example strategy templates
export const strategyTemplates = {
  ema_crossover: {
    name: 'EMA Crossover Strategy',
    description: 'Fast and slow EMA crossover for trend following',
    indicators: {
      fast_ema: {
        type: 'EMA',
        numeric_params: { period: 9 },
        price_source: 'CLOSE'
      },
      slow_ema: {
        type: 'EMA',
        numeric_params: { period: 21 },
        price_source: 'CLOSE'
      }
    },
    entryCondition: {
      operator: '>',
      left: 'fast_ema',
      right: 'slow_ema'
    },
    exitCondition: {
      operator: '<',
      left: 'fast_ema',
      right: 'slow_ema'
    }
  },
  rsi_reversal: {
    name: 'RSI Reversal Strategy',
    description: 'Mean reversion using RSI oversold/overbought levels',
    indicators: {
      rsi: {
        type: 'RSI',
        numeric_params: { period: 14 },
        price_source: 'CLOSE'
      }
    },
    entryCondition: {
      operator: '<',
      left: 'rsi',
      right: '30'
    },
    exitCondition: {
      operator: '>',
      left: 'rsi',
      right: '70'
    }
  },
  macd_momentum: {
    name: 'MACD Momentum Strategy',
    description: 'Trend following with MACD signal line crossover',
    indicators: {
      macd: {
        type: 'MACD',
        numeric_params: {
          fast_period: 12,
          slow_period: 26,
          signal_period: 9
        },
        price_source: 'CLOSE'
      }
    },
    entryCondition: {
      operator: 'crosses_above',
      left: 'macd',
      right: 'macd_signal'
    },
    exitCondition: {
      operator: 'crosses_below',
      left: 'macd',
      right: 'macd_signal'
    }
  }
};
