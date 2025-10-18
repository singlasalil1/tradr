import React from 'react';
import { Plus, Trash2 } from 'lucide-react';

const operators = [
  { value: '>', label: 'Greater than (>)' },
  { value: '<', label: 'Less than (<)' },
  { value: '>=', label: 'Greater than or equal (>=)' },
  { value: '<=', label: 'Less than or equal (<=)' },
  { value: '==', label: 'Equal (==)' },
  { value: '!=', label: 'Not equal (!=)' },
  { value: 'crosses_above', label: 'Crosses Above' },
  { value: 'crosses_below', label: 'Crosses Below' }
];

const ConditionBuilder = ({
  conditionGroups,
  addConditionGroup,
  removeConditionGroup,
  addCondition,
  removeCondition,
  updateCondition,
  updateGroupLogic,
  availableIndicators,
  selectedInstruments
}) => {
  return (
    <div className="space-y-4">
      {conditionGroups.length === 0 ? (
        <div className="text-center py-8 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
          <p className="text-gray-600 mb-4">No condition groups defined</p>
          <button
            onClick={addConditionGroup}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 inline-flex items-center"
          >
            <Plus className="w-4 h-4 mr-2" />
            Add Condition Group
          </button>
        </div>
      ) : (
        <>
          {conditionGroups.map((group, groupIdx) => (
            <div key={group.id} className="bg-white rounded-lg border border-gray-200 p-4">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <span className="text-sm font-semibold text-gray-700">
                    Group {groupIdx + 1}
                  </span>
                  <select
                    value={group.logic}
                    onChange={(e) => updateGroupLogic(group.id, e.target.value)}
                    className="text-sm px-2 py-1 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="AND">AND (All must be true)</option>
                    <option value="OR">OR (Any must be true)</option>
                  </select>
                </div>
                <button
                  onClick={() => removeConditionGroup(group.id)}
                  className="text-red-600 hover:text-red-800"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-3">
                {group.conditions.length === 0 ? (
                  <p className="text-sm text-gray-500 text-center py-2">
                    No conditions in this group
                  </p>
                ) : (
                  group.conditions.map((condition, condIdx) => (
                    <div key={condIdx} className="grid grid-cols-12 gap-2 items-center">
                      {/* Indicator/Field Select */}
                      <div className="col-span-3">
                        <select
                          value={condition.indicator || ''}
                          onChange={(e) =>
                            updateCondition(group.id, condIdx, 'indicator', e.target.value)
                          }
                          className="w-full text-sm px-2 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                        >
                          <option value="">Select Indicator</option>
                          {availableIndicators.map((ind) => (
                            <option key={ind.id} value={ind.displayName || ind.name}>
                              {ind.displayName || ind.name}
                            </option>
                          ))}
                        </select>
                      </div>

                      {/* Watch Instrument */}
                      <div className="col-span-2">
                        <select
                          value={condition.watchInstrument || ''}
                          onChange={(e) =>
                            updateCondition(group.id, condIdx, 'watchInstrument', e.target.value)
                          }
                          className="w-full text-sm px-2 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                        >
                          <option value="">On instrument</option>
                          {selectedInstruments.map((inst) => (
                            <option key={inst} value={inst}>
                              {inst}
                            </option>
                          ))}
                        </select>
                      </div>

                      {/* Operator */}
                      <div className="col-span-3">
                        <select
                          value={condition.operator || '>'}
                          onChange={(e) =>
                            updateCondition(group.id, condIdx, 'operator', e.target.value)
                          }
                          className="w-full text-sm px-2 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                        >
                          {operators.map((op) => (
                            <option key={op.value} value={op.value}>
                              {op.label}
                            </option>
                          ))}
                        </select>
                      </div>

                      {/* Value */}
                      <div className="col-span-3">
                        <input
                          type="text"
                          value={condition.value || ''}
                          onChange={(e) =>
                            updateCondition(group.id, condIdx, 'value', e.target.value)
                          }
                          placeholder="Value"
                          className="w-full text-sm px-2 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                        />
                      </div>

                      {/* Remove Button */}
                      <div className="col-span-1 flex justify-center">
                        <button
                          onClick={() => removeCondition(group.id, condIdx)}
                          className="text-red-600 hover:text-red-800"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  ))
                )}

                <button
                  onClick={() => addCondition(group.id)}
                  className="w-full px-3 py-2 text-sm text-blue-600 border border-blue-300 rounded-md hover:bg-blue-50 flex items-center justify-center"
                >
                  <Plus className="w-4 h-4 mr-1" />
                  Add Condition
                </button>
              </div>
            </div>
          ))}

          <button
            onClick={addConditionGroup}
            className="w-full px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 flex items-center justify-center"
          >
            <Plus className="w-4 h-4 mr-2" />
            Add Condition Group
          </button>
        </>
      )}
    </div>
  );
};

export default ConditionBuilder;
