import React from 'react';
import ConditionBuilder from './ConditionBuilder/ConditionBuilder';

const EntryConditions = ({
  entryConditions,
  addEntryConditionGroup,
  removeEntryConditionGroup,
  addEntryCondition,
  removeEntryCondition,
  updateEntryCondition,
  updateEntryGroupLogic,
  availableIndicators,
  selectedInstruments
}) => {
  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="mb-4">
          <h2 className="text-xl font-semibold text-gray-900">Entry Conditions</h2>
          <p className="text-sm text-gray-600 mt-1">
            Define the conditions that must be met to enter a trade. Multiple condition groups
            are evaluated with OR logic (any group can trigger entry).
          </p>
        </div>

        <ConditionBuilder
          conditionGroups={entryConditions}
          addConditionGroup={addEntryConditionGroup}
          removeConditionGroup={removeEntryConditionGroup}
          addCondition={addEntryCondition}
          removeCondition={removeEntryCondition}
          updateCondition={updateEntryCondition}
          updateGroupLogic={updateEntryGroupLogic}
          availableIndicators={availableIndicators}
          selectedInstruments={selectedInstruments}
        />
      </div>
    </div>
  );
};

export default EntryConditions;
