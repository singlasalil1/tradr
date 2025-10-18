/**
 * Generates YAML configuration for an options strategy
 * @param {Object} strategy - The strategy configuration object
 * @returns {string} YAML string representation of the strategy
 */
export const generateOptionsStrategyYAML = (strategy) => {
  const config = {
    name: strategy.name || 'Untitled Strategy',
    version: '1.0',
    description: strategy.description || '',
    
    // Instruments configuration
    instruments: {
      spots: strategy.selectedSpots || [],
      options: (strategy.selectedOptions || []).map(opt => ({
        symbol: opt.spot,
        strike: opt.strike,
        type: opt.type,
        expiry: opt.expiry
      }))
    },
    
    // Entry conditions
    entry: {
      conditions: (strategy.entryConditions || []).map(group => ({
        logic: group.logic || 'AND',
        conditions: (group.conditions || []).map(cond => ({
          indicator: cond.indicator,
          operator: cond.operator,
          value: cond.value,
          on_instrument: cond.watchInstrument
        }))
      })),
      // Add any additional entry rules here
    },
    
    // Exit conditions
    exit: {
      conditions: (strategy.exitConditions || []).map(group => ({
        logic: group.logic || 'AND',
        conditions: (group.conditions || []).map(cond => ({
          indicator: cond.indicator,
          operator: cond.operator,
          value: cond.value,
          on_instrument: cond.watchInstrument
        }))
      })),
      // Add any additional exit rules here
    },
    
    // Risk management
    risk: {
      max_position_size: strategy.riskParams?.maxPositionSize || strategy.maxPositionSize || 1,
      max_loss_per_trade: strategy.riskParams?.maxLossPerTrade || strategy.maxLossPerTrade || 2,
      take_profit: strategy.riskParams?.takeProfit || strategy.takeProfit,
      stop_loss: strategy.riskParams?.stopLoss || strategy.stopLoss,
      trailing_stop_loss: strategy.riskParams?.trailingStopLoss || false,
      trailing_stop_distance: strategy.riskParams?.trailingStopDistance || null
    },
    
    // Additional metadata
    metadata: {
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      author: strategy.author || 'Strategy Builder',
      version_notes: strategy.versionNotes || 'Initial version'
    },
    
    // Indicators configuration
    indicators: (strategy.indicators || []).map(ind => ({
      name: ind.displayName || ind.name,
      type: ind.code || ind.name,
      params: ind.params || {}
    }))
  };
  
  // Convert the configuration object to YAML string
  return toYAML(config);
};

/**
 * Converts a JavaScript object to YAML string
 * @param {Object} obj - The object to convert
 * @param {number} indent - Current indentation level
 * @returns {string} YAML string
 */
const toYAML = (obj, indent = 0) => {
  const indentStr = '  '.repeat(indent);
  let result = '';
  
  if (Array.isArray(obj)) {
    if (obj.length === 0) return '[]\n';
    
    for (const item of obj) {
      if (typeof item === 'object' && item !== null && !Array.isArray(item)) {
        result += `${indentStr}-\n${toYAML(item, indent + 2)}`;
      } else if (Array.isArray(item)) {
        result += `${indentStr}- ${toYAML(item, indent + 1).trim()}\n`;
      } else {
        result += `${indentStr}- ${formatValue(item)}\n`;
      }
    }
  } else if (typeof obj === 'object' && obj !== null) {
    const keys = Object.keys(obj);
    if (keys.length === 0) return '{}\n';
    
    for (const key of keys) {
      const value = obj[key];
      
      if (value === undefined || value === null) continue;
      
      if (typeof value === 'object' && !Array.isArray(value)) {
        result += `${indentStr}${key}:\n${toYAML(value, indent + 1)}`;
      } else if (Array.isArray(value)) {
        if (value.length === 0) {
          result += `${indentStr}${key}: []\n`;
        } else {
          result += `${indentStr}${key}:\n${toYAML(value, indent + 1)}`;
        }
      } else {
        result += `${indentStr}${key}: ${formatValue(value)}\n`;
      }
    }
  } else {
    result += `${indentStr}${formatValue(obj)}\n`;
  }
  
  return result;
};

/**
 * Formats a value for YAML output
 * @param {*} value - The value to format
 * @returns {string} Formatted value
 */
const formatValue = (value) => {
  if (value === null || value === undefined) return 'null';
  if (typeof value === 'string') {
    // Quote strings that contain special characters
    if (value.includes(':') || value.includes('{') || value.includes('}') || 
        value.includes('[') || value.includes(']') || value.includes(',')) {
      return `"${value.replace(/"/g, '\\"')}"`;
    }
    return value;
  }
  if (typeof value === 'number') return value.toString();
  if (typeof value === 'boolean') return value ? 'true' : 'false';
  return JSON.stringify(value);
};

export default generateOptionsStrategyYAML;
