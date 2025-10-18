import { useState, useEffect, useMemo } from 'react';
import { getIndicators } from '../../../../services/indicatorService';

export const useIndicators = () => {
  const [indicators, setIndicators] = useState([]);
  const [availableIndicators, setAvailableIndicators] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  // Group indicators by category
  const indicatorsByCategory = useMemo(() => {
    return indicators.reduce((acc, indicator) => {
      const category = indicator.category || 'Uncategorized';
      if (!acc[category]) {
        acc[category] = [];
      }
      acc[category].push(indicator);
      return acc;
    }, {});
  }, [indicators]);

  // Fetch indicators on component mount
  useEffect(() => {
    const fetchIndicators = async () => {
      try {
        setIsLoading(true);
        const data = await getIndicators();
        setAvailableIndicators(data);
        setError(null);
      } catch (err) {
        console.error('Failed to fetch indicators:', err);
        setError('Failed to load indicators. Please try again later.');
      } finally {
        setIsLoading(false);
      }
    };

    fetchIndicators();
  }, []);

  // Add a new indicator
  const addIndicator = (indicator) => {
    const newIndicator = {
      id: `${indicator.code || indicator}_${Date.now()}`,
      name: indicator.name || indicator,
      code: indicator.code || indicator,
      displayName: indicator.displayName || indicator.name || indicator,
      params: indicator.params || {},
      metadata: {
        category: indicator.category,
        description: indicator.description,
        implemented_in_cpp: indicator.implemented_in_cpp || false
      },
      expanded: false
    };
    
    setIndicators([...indicators, newIndicator]);
  };

  // Remove an indicator
  const removeIndicator = (id) => {
    setIndicators(indicators.filter(ind => ind.id !== id));
  };

  // Toggle indicator expansion
  const toggleIndicator = (id) => {
    setIndicators(indicators.map(ind => 
      ind.id === id ? { ...ind, expanded: !ind.expanded } : ind
    ));
  };

  // Update indicator parameter
  const updateIndicatorParam = (id, param, value) => {
    setIndicators(indicators.map(ind => {
      if (ind.id === id) {
        return {
          ...ind,
          params: {
            ...ind.params,
            [param]: value
          }
        };
      }
      return ind;
    }));
  };

  // Update indicator display name
  const updateIndicatorDisplayName = (id, displayName) => {
    setIndicators(indicators.map(ind => 
      ind.id === id ? { ...ind, displayName } : ind
    ));
  };

  return {
    indicators,
    indicatorsByCategory,
    availableIndicators,
    isLoading,
    error,
    addIndicator,
    removeIndicator,
    toggleIndicator,
    updateIndicatorParam,
    updateIndicatorDisplayName
  };
};

export default useIndicators;
