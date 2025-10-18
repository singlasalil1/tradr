// Indicator Service - Fetch indicators from strategy service
const INDICATOR_API_URL = 'http://localhost:5002/api/indicators';

/**
 * Get all indicators
 * @param {Object} filters - Optional filters { category, implemented }
 * @returns {Promise<Array>} List of indicators
 */
export const getIndicators = async (filters = {}) => {
  try {
    const params = new URLSearchParams();
    if (filters.category) {
      params.append('category', filters.category);
    }
    if (filters.implemented !== undefined) {
      params.append('implemented', filters.implemented.toString());
    }

    const url = `${INDICATOR_API_URL}${params.toString() ? '?' + params.toString() : ''}`;
    const response = await fetch(url);

    if (response.ok) {
      const result = await response.json();
      return result.indicators || [];
    } else {
      console.error('Failed to fetch indicators:', response.statusText);
      return [];
    }
  } catch (error) {
    console.error('Error fetching indicators:', error);
    return [];
  }
};

/**
 * Get indicator by code
 * @param {string} code - Indicator code (e.g., 'RSI', 'EMA')
 * @returns {Promise<Object|null>} Indicator object or null
 */
export const getIndicatorByCode = async (code) => {
  try {
    const response = await fetch(`${INDICATOR_API_URL}/${code}`);

    if (response.ok) {
      const result = await response.json();
      return result.indicator || null;
    } else {
      console.error(`Failed to fetch indicator ${code}:`, response.statusText);
      return null;
    }
  } catch (error) {
    console.error(`Error fetching indicator ${code}:`, error);
    return null;
  }
};

/**
 * Get all indicator categories
 * @returns {Promise<Array>} List of categories
 */
export const getCategories = async () => {
  try {
    const response = await fetch(`${INDICATOR_API_URL}/categories`);

    if (response.ok) {
      const result = await response.json();
      return result.categories || [];
    } else {
      console.error('Failed to fetch categories:', response.statusText);
      return [];
    }
  } catch (error) {
    console.error('Error fetching categories:', error);
    return [];
  }
};

/**
 * Get indicator summary statistics
 * @returns {Promise<Object>} Summary object
 */
export const getIndicatorSummary = async () => {
  try {
    const response = await fetch(`${INDICATOR_API_URL}/summary`);

    if (response.ok) {
      const result = await response.json();
      return result.summary || {};
    } else {
      console.error('Failed to fetch indicator summary:', response.statusText);
      return {};
    }
  } catch (error) {
    console.error('Error fetching indicator summary:', error);
    return {};
  }
};

/**
 * Validate indicator parameters
 * @param {string} code - Indicator code
 * @param {Object} params - Parameters to validate
 * @returns {Promise<Object>} Validation result { valid, errors, warnings }
 */
export const validateIndicatorParams = async (code, params) => {
  try {
    const response = await fetch(`${INDICATOR_API_URL}/validate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ code, params }),
    });

    if (response.ok) {
      const result = await response.json();
      return result.validation || { valid: false, errors: ['Unknown error'], warnings: [] };
    } else {
      console.error('Failed to validate indicator params:', response.statusText);
      return { valid: false, errors: ['Validation request failed'], warnings: [] };
    }
  } catch (error) {
    console.error('Error validating indicator params:', error);
    return { valid: false, errors: ['Network error'], warnings: [] };
  }
};

/**
 * Get indicators grouped by category
 * @returns {Promise<Object>} Object with categories as keys and indicator arrays as values
 */
export const getIndicatorsByCategory = async () => {
  try {
    const indicators = await getIndicators();
    const grouped = {};

    indicators.forEach(indicator => {
      const category = indicator.category || 'Unknown';
      if (!grouped[category]) {
        grouped[category] = [];
      }
      grouped[category].push(indicator);
    });

    return grouped;
  } catch (error) {
    console.error('Error grouping indicators by category:', error);
    return {};
  }
};

/**
 * Get only implemented indicators
 * @returns {Promise<Array>} List of implemented indicators
 */
export const getImplementedIndicators = async () => {
  return getIndicators({ implemented: true });
};

/**
 * Get only unimplemented indicators
 * @returns {Promise<Array>} List of unimplemented indicators
 */
export const getUnimplementedIndicators = async () => {
  return getIndicators({ implemented: false });
};

/**
 * Format indicator parameters for display
 * @param {Object} indicator - Indicator object
 * @returns {string} Formatted parameter string
 */
export const formatIndicatorParams = (indicator) => {
  if (!indicator.parameters || indicator.parameters.length === 0) {
    return 'No parameters';
  }

  return indicator.parameters
    .map(p => {
      const required = p.required ? '*' : '';
      const defaultVal = p.default !== undefined ? `=${p.default}` : '';
      return `${p.name}${required}${defaultVal}`;
    })
    .join(', ');
};

/**
 * Get indicator color by category
 * @param {string} category - Category name
 * @returns {string} Hex color code
 */
export const getCategoryColor = (category) => {
  const colors = {
    'Trend': '#3B82F6',      // Blue
    'Momentum': '#10B981',   // Green
    'Volatility': '#F59E0B', // Orange
    'Volume': '#8B5CF6',     // Purple
    'Options': '#EF4444'     // Red
  };
  return colors[category] || '#6B7280'; // Default gray
};

export default {
  getIndicators,
  getIndicatorByCode,
  getCategories,
  getIndicatorSummary,
  validateIndicatorParams,
  getIndicatorsByCategory,
  getImplementedIndicators,
  getUnimplementedIndicators,
  formatIndicatorParams,
  getCategoryColor
};
