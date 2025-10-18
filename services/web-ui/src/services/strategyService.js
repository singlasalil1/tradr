// Strategy Service - Database-backed with localStorage fallback
import { authService } from './authService';

const STORAGE_KEY = 'algo_bot_strategies';
const USE_API = false; // Set to true to use API with authentication, false for localStorage only

// Get all strategies
export const getStrategies = async (strategyType = null) => {
  // Try to fetch from unified strategy service
  try {
    let url = 'http://localhost:5002/api/strategies';
    if (strategyType) {
      url += `?type=${strategyType}`;
    }

    const response = await fetch(url);
    if (response.ok) {
      const result = await response.json();
      return result.strategies || [];
    }
  } catch (error) {
    console.error('Error fetching strategies from strategy service:', error);
  }

  if (USE_API) {
    try {
      const response = await authService.getStrategies(strategyType);
      if (response.success) {
        return response.strategies || [];
      }
    } catch (error) {
      console.error('Error fetching strategies from API, falling back to localStorage:', error);
      // Fall back to localStorage
    }
  }

  // localStorage fallback
  const stored = localStorage.getItem(STORAGE_KEY);
  return stored ? JSON.parse(stored) : getDefaultStrategies();
};

// Save strategy to file system
const saveStrategyToFile = async (strategy) => {
  try {
    // Use unified strategy service for both options and equity
    const apiUrl = 'http://localhost:5002/api/strategies/save';

    // Save JSON and YAML files via backend API
    const saveData = {
      strategy: strategy
    };

    console.log('Saving strategy files:', saveData);
    console.log('Using API endpoint:', apiUrl);

    // Call backend to save files
    const response = await fetch(apiUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(saveData)
    });

    if (response.ok) {
      const result = await response.json();
      console.log('Strategy files saved:', result);
      return true;
    } else {
      console.warn('Failed to save strategy files to backend');
      return false;
    }
  } catch (error) {
    console.error('Error saving strategy to file system:', error);
    return false;
  }
};

// Save strategy
export const saveStrategy = async (strategy) => {
  const newStrategy = {
    ...strategy,
    id: strategy.id || Date.now().toString(),
    createdAt: strategy.createdAt || new Date().toISOString(),
    updatedAt: new Date().toISOString()
  };

  console.log('Saving strategy:', newStrategy);

  // Save to file system (JSON + YAML)
  await saveStrategyToFile(newStrategy);

  if (USE_API) {
    try {
      if (strategy.id && typeof strategy.id === 'string' && strategy.id.length > 15) {
        // Update existing strategy (UUID-based ID)
        const response = await authService.updateStrategy(strategy.id, newStrategy);
        if (response.success) {
          console.log('Strategy updated via API');
          return newStrategy;
        }
      } else {
        // Create new strategy
        const response = await authService.createStrategy(newStrategy);
        if (response.success) {
          console.log('Strategy created via API');
          return { ...newStrategy, id: response.strategy_id };
        }
      }
    } catch (error) {
      console.error('Error saving strategy to API, falling back to localStorage:', error);
      // Fall back to localStorage
    }
  }

  // localStorage fallback
  const strategies = await getStrategies();
  console.log('Current strategies before save:', strategies);
  const index = strategies.findIndex(s => s.id === newStrategy.id);
  if (index >= 0) {
    strategies[index] = newStrategy;
    console.log('Updated existing strategy at index', index);
  } else {
    strategies.push(newStrategy);
    console.log('Added new strategy, total:', strategies.length);
  }

  localStorage.setItem(STORAGE_KEY, JSON.stringify(strategies));
  console.log('Strategy saved to localStorage');
  return newStrategy;
};

// Delete strategy
export const deleteStrategy = async (id) => {
  // Try to delete from unified strategy service
  try {
    const apiUrl = `http://localhost:5002/api/strategies/${id}`;
    const response = await fetch(apiUrl, { method: 'DELETE' });
    if (response.ok) {
      console.log('Strategy deleted from backend service');
    }
  } catch (error) {
    console.error('Error deleting strategy from backend service:', error);
  }

  if (USE_API) {
    try {
      const response = await authService.deleteStrategy(id);
      if (response.success) {
        return true;
      }
    } catch (error) {
      console.error('Error deleting strategy from API, falling back to localStorage:', error);
      // Fall back to localStorage
    }
  }

  // localStorage fallback
  const allStrategies = await getStrategies();
  const filtered = allStrategies.filter(s => s.id !== id);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(filtered));
  return true;
};

// Get strategy by ID
export const getStrategyById = async (id) => {
  // Try to fetch from unified strategy service
  try {
    const apiUrl = `http://localhost:5002/api/strategies/${id}`;
    const response = await fetch(apiUrl);
    if (response.ok) {
      const result = await response.json();
      return result.strategy;
    }
  } catch (error) {
    console.error('Error fetching strategy from backend service:', error);
  }

  if (USE_API) {
    try {
      const response = await authService.getStrategy(id);
      if (response.success) {
        return response.strategy;
      }
    } catch (error) {
      console.error('Error fetching strategy from API, falling back to localStorage:', error);
      // Fall back to localStorage
    }
  }

  // localStorage fallback
  const strategies = await getStrategies();
  return strategies.find(s => s.id === id);
};

// Default strategies
const getDefaultStrategies = () => [
  {
    id: 1,
    name: 'EMA Crossover',
    description: 'Fast and slow EMA crossover strategy',
    status: 'draft',
    type: 'ema_crossover',
    symbol: 'AAPL',
    timeframe: '1h',
    parameters: {
      fast_period: 12,
      slow_period: 26
    },
    winRate: 68,
    totalReturn: 24.5,
    trades: 156,
    createdAt: new Date().toISOString()
  },
  {
    id: 2,
    name: 'RSI Reversal',
    description: 'Oversold/overbought RSI strategy',
    status: 'draft',
    type: 'rsi_reversal',
    symbol: 'TSLA',
    timeframe: '15m',
    parameters: {
      period: 14,
      oversold: 30,
      overbought: 70
    },
    winRate: 62,
    totalReturn: 18.2,
    trades: 89,
    createdAt: new Date().toISOString()
  },
  {
    id: 3,
    name: 'MACD Momentum',
    description: 'MACD signal line crossover',
    status: 'draft',
    type: 'macd_momentum',
    symbol: 'GOOGL',
    timeframe: '1h',
    parameters: {
      fast: 12,
      slow: 26,
      signal: 9
    },
    winRate: 71,
    totalReturn: 31.7,
    trades: 203,
    createdAt: new Date().toISOString()
  }
];

// Generate HFT config from strategy
export const generateHFTConfig = (strategy) => {
  return {
    strategy: {
      name: strategy.name,
      type: strategy.type,
      symbol: strategy.symbol,
      timeframe: strategy.timeframe,
      parameters: strategy.parameters
    },
    risk_management: {
      max_position_size: 1000,
      stop_loss_pct: 2.0,
      take_profit_pct: 5.0
    },
    execution: {
      order_type: 'limit',
      slippage_tolerance: 0.1
    }
  };
};

export default {
  getStrategies,
  saveStrategy,
  deleteStrategy,
  getStrategyById,
  generateHFTConfig
};