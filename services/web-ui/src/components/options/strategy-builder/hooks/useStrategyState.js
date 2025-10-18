import { useState, useEffect } from 'react';

export const useStrategyState = (initialStrategy) => {
  // Initialize state from initialStrategy or with defaults
  const [selectedSpots, setSelectedSpots] = useState(initialStrategy?.selectedSpots || []);
  const [selectedOptions, setSelectedOptions] = useState(initialStrategy?.selectedOptions || []);
  const [entryConditions, setEntryConditions] = useState(initialStrategy?.entryConditions || []);
  const [exitConditions, setExitConditions] = useState(initialStrategy?.exitConditions || []);
  const [goZone, setGoZone] = useState(initialStrategy?.goZone || {
    enabled: false,
    min: '',
    max: '',
  });

  // Add a new spot to the selection
  const addSpot = (spot) => {
    if (!selectedSpots.includes(spot)) {
      setSelectedSpots([...selectedSpots, spot]);
    }
  };

  // Remove a spot from the selection
  const removeSpot = (spot) => {
    setSelectedSpots(selectedSpots.filter(s => s !== spot));
    // Also remove any options associated with this spot
    setSelectedOptions(selectedOptions.filter(opt => !opt.includes(spot)));
  };

  // Add a new option to the selection
  const addOption = (spot, option) => {
    const optionKey = `${spot}_${option.strike}_${option.type}`;
    if (!selectedOptions.some(opt => opt.key === optionKey)) {
      setSelectedOptions([...selectedOptions, { ...option, key: optionKey }]);
    }
  };

  // Remove an option from the selection
  const removeOption = (optionKey) => {
    setSelectedOptions(selectedOptions.filter(opt => opt.key !== optionKey));
  };

  // Add a new entry condition group
  const addEntryConditionGroup = () => {
    setEntryConditions([...entryConditions, {
      id: Date.now(),
      conditions: [],
      logic: 'AND',
    }]);
  };

  // Remove an entry condition group
  const removeEntryConditionGroup = (groupId) => {
    setEntryConditions(entryConditions.filter(group => group.id !== groupId));
  };

  // Add a condition to an entry group
  const addEntryCondition = (groupId) => {
    setEntryConditions(entryConditions.map(group => {
      if (group.id === groupId) {
        return {
          ...group,
          conditions: [...group.conditions, { field: '', operator: '>', value: '' }]
        };
      }
      return group;
    }));
  };

  // Update a condition in an entry group
  const updateEntryCondition = (groupId, conditionIndex, field, value) => {
    setEntryConditions(entryConditions.map(group => {
      if (group.id === groupId) {
        const updatedConditions = [...group.conditions];
        updatedConditions[conditionIndex] = {
          ...updatedConditions[conditionIndex],
          [field]: value
        };
        return { ...group, conditions: updatedConditions };
      }
      return group;
    }));
  };

  // Remove a condition from an entry group
  const removeEntryCondition = (groupId, conditionIndex) => {
    setEntryConditions(entryConditions.map(group => {
      if (group.id === groupId) {
        const updatedConditions = group.conditions.filter((_, idx) => idx !== conditionIndex);
        return { ...group, conditions: updatedConditions };
      }
      return group;
    }));
  };

  // Update entry group logic
  const updateEntryGroupLogic = (groupId, logic) => {
    setEntryConditions(entryConditions.map(group => {
      if (group.id === groupId) {
        return { ...group, logic };
      }
      return group;
    }));
  };

  // Similar functions for exit conditions...
  const addExitConditionGroup = () => {
    setExitConditions([...exitConditions, {
      id: Date.now(),
      conditions: [],
      logic: 'AND',
    }]);
  };

  const removeExitConditionGroup = (groupId) => {
    setExitConditions(exitConditions.filter(group => group.id !== groupId));
  };

  const addExitCondition = (groupId) => {
    setExitConditions(exitConditions.map(group => {
      if (group.id === groupId) {
        return {
          ...group,
          conditions: [...group.conditions, { field: '', operator: '>', value: '' }]
        };
      }
      return group;
    }));
  };

  const updateExitCondition = (groupId, conditionIndex, field, value) => {
    setExitConditions(exitConditions.map(group => {
      if (group.id === groupId) {
        const updatedConditions = [...group.conditions];
        updatedConditions[conditionIndex] = {
          ...updatedConditions[conditionIndex],
          [field]: value
        };
        return { ...group, conditions: updatedConditions };
      }
      return group;
    }));
  };

  const removeExitCondition = (groupId, conditionIndex) => {
    setExitConditions(exitConditions.map(group => {
      if (group.id === groupId) {
        const updatedConditions = group.conditions.filter((_, idx) => idx !== conditionIndex);
        return { ...group, conditions: updatedConditions };
      }
      return group;
    }));
  };

  const updateExitGroupLogic = (groupId, logic) => {
    setExitConditions(exitConditions.map(group => {
      if (group.id === groupId) {
        return { ...group, logic };
      }
      return group;
    }));
  };

  // Risk management state
  const [riskParams, setRiskParams] = useState(initialStrategy?.riskParams || {
    maxPositionSize: 1,
    maxLossPerTrade: 2,
    takeProfit: null,
    stopLoss: null,
    trailingStopLoss: false,
    trailingStopDistance: 1
  });

  const updateRiskParam = (param, value) => {
    setRiskParams({
      ...riskParams,
      [param]: value
    });
  };

  return {
    selectedSpots,
    selectedOptions,
    entryConditions,
    exitConditions,
    goZone,
    riskParams,
    setGoZone,
    addSpot,
    removeSpot,
    addOption,
    removeOption,
    addEntryConditionGroup,
    removeEntryConditionGroup,
    addEntryCondition,
    updateEntryCondition,
    removeEntryCondition,
    updateEntryGroupLogic,
    addExitConditionGroup,
    removeExitConditionGroup,
    addExitCondition,
    updateExitCondition,
    removeExitCondition,
    updateExitGroupLogic,
    updateRiskParam
  };
};

export default useStrategyState;
