import React, { useState } from 'react';
import { Plus, ChevronDown, ChevronRight, Trash2, Settings } from 'lucide-react';

const IndicatorsPanel = ({
  indicators,
  indicatorsByCategory,
  availableIndicators,
  addIndicator,
  removeIndicator,
  toggleIndicator,
  updateIndicatorParam,
  updateIndicatorDisplayName
}) => {
  const [expandedCategories, setExpandedCategories] = useState({});
  const [searchTerm, setSearchTerm] = useState('');

  const toggleCategory = (category) => {
    setExpandedCategories({
      ...expandedCategories,
      [category]: !expandedCategories[category]
    });
  };

  const filteredIndicators = availableIndicators.filter(ind =>
    ind.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    ind.code.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const categorizedFilteredIndicators = filteredIndicators.reduce((acc, indicator) => {
    const category = indicator.category || 'Uncategorized';
    if (!acc[category]) {
      acc[category] = [];
    }
    acc[category].push(indicator);
    return acc;
  }, {});

  return (
    <div className="space-y-4">
      {/* Search */}
      <div>
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          placeholder="Search indicators..."
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 text-sm"
        />
      </div>

      {/* Selected Indicators */}
      {indicators.length > 0 && (
        <div className="bg-blue-50 rounded-lg p-4 space-y-2">
          <h4 className="text-sm font-semibold text-gray-900 mb-2">Selected Indicators</h4>
          {indicators.map((indicator) => (
            <div key={indicator.id} className="bg-white rounded-md border border-gray-200">
              <div className="flex items-center justify-between p-3">
                <button
                  onClick={() => toggleIndicator(indicator.id)}
                  className="flex items-center flex-1 text-left"
                >
                  {indicator.expanded ? (
                    <ChevronDown className="w-4 h-4 mr-2 text-gray-500" />
                  ) : (
                    <ChevronRight className="w-4 h-4 mr-2 text-gray-500" />
                  )}
                  <span className="text-sm font-medium text-gray-900">
                    {indicator.displayName}
                  </span>
                </button>
                <button
                  onClick={() => removeIndicator(indicator.id)}
                  className="text-red-600 hover:text-red-800"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>

              {indicator.expanded && (
                <div className="px-3 pb-3 space-y-2 border-t border-gray-200 pt-3">
                  <div>
                    <label className="block text-xs font-medium text-gray-700 mb-1">
                      Display Name
                    </label>
                    <input
                      type="text"
                      value={indicator.displayName}
                      onChange={(e) => updateIndicatorDisplayName(indicator.id, e.target.value)}
                      className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500"
                    />
                  </div>

                  {indicator.params && Object.keys(indicator.params).length > 0 && (
                    <div className="space-y-2">
                      <label className="block text-xs font-medium text-gray-700">Parameters</label>
                      {Object.entries(indicator.params).map(([param, value]) => (
                        <div key={param}>
                          <label className="block text-xs text-gray-600 mb-1">{param}</label>
                          <input
                            type="number"
                            value={value}
                            onChange={(e) => updateIndicatorParam(indicator.id, param, e.target.value)}
                            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500"
                          />
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Available Indicators */}
      <div>
        <h4 className="text-sm font-semibold text-gray-900 mb-2">Available Indicators</h4>
        <div className="space-y-2">
          {Object.entries(categorizedFilteredIndicators).map(([category, categoryIndicators]) => (
            <div key={category} className="border border-gray-200 rounded-md">
              <button
                onClick={() => toggleCategory(category)}
                className="w-full flex items-center justify-between p-3 hover:bg-gray-50"
              >
                <span className="text-sm font-medium text-gray-900">{category}</span>
                {expandedCategories[category] ? (
                  <ChevronDown className="w-4 h-4 text-gray-500" />
                ) : (
                  <ChevronRight className="w-4 h-4 text-gray-500" />
                )}
              </button>

              {expandedCategories[category] && (
                <div className="border-t border-gray-200 p-2 space-y-1">
                  {categoryIndicators.map((indicator) => (
                    <button
                      key={indicator.code}
                      onClick={() => addIndicator(indicator)}
                      className="w-full text-left px-3 py-2 text-sm text-gray-700 hover:bg-blue-50 rounded flex items-center justify-between group"
                    >
                      <div className="flex-1">
                        <div className="font-medium">{indicator.name}</div>
                        {indicator.description && (
                          <div className="text-xs text-gray-500">{indicator.description}</div>
                        )}
                      </div>
                      <Plus className="w-4 h-4 text-gray-400 group-hover:text-blue-600" />
                    </button>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default IndicatorsPanel;
