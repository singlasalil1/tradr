import React from 'react';
import { Save, X } from 'lucide-react';

const StrategyHeader = ({
  strategyName,
  onStrategyNameChange,
  onSave,
  onCancel,
  showYAML,
  onToggleYAML
}) => {
  return (
    <div className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
      <div className="flex items-center space-x-3 flex-1 min-w-0">
        <input
          type="text"
          value={strategyName}
          onChange={(e) => onStrategyNameChange(e.target.value)}
          placeholder="Strategy Name"
          className="bg-white text-gray-900 px-4 py-2 rounded-lg border border-gray-300 focus:border-blue-400 focus:ring-2 focus:ring-blue-200 focus:outline-none w-64"
        />
      </div>
      
      <div className="flex items-center space-x-3">
        <button
          onClick={onToggleYAML}
          className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
        >
          {showYAML ? 'Hide YAML' : 'View YAML'}
        </button>
        
        <button
          onClick={onCancel}
          className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
        >
          <X className="w-4 h-4 inline mr-1" />
          Cancel
        </button>
        
        <button
          onClick={onSave}
          className="px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md shadow-sm hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 flex items-center"
        >
          <Save className="w-4 h-4 mr-2" />
          Save Strategy
        </button>
      </div>
    </div>
  );
};

export default StrategyHeader;
