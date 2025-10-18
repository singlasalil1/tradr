import React from 'react';
import ConditionBuilder from './ConditionBuilder/ConditionBuilder';

const ExitConditions = ({
  exitConditions,
  addExitConditionGroup,
  removeExitConditionGroup,
  addExitCondition,
  removeExitCondition,
  updateExitCondition,
  updateExitGroupLogic,
  availableIndicators,
  selectedInstruments
}) => {
  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="mb-4">
          <h2 className="text-xl font-semibold text-gray-900">Exit Conditions</h2>
          <p className="text-sm text-gray-600 mt-1">
            Define the conditions that will close an open position. Multiple condition groups
            are evaluated with OR logic (any group can trigger exit).
          </p>
        </div>

        <ConditionBuilder
          conditionGroups={exitConditions}
          addConditionGroup={addExitConditionGroup}
          removeConditionGroup={removeExitConditionGroup}
          addCondition={addExitCondition}
          removeCondition={removeExitCondition}
          updateCondition={updateExitCondition}
          updateGroupLogic={updateExitGroupLogic}
          availableIndicators={availableIndicators}
          selectedInstruments={selectedInstruments}
        />
      </div>
    </div>
  );
};

export default ExitConditions;
