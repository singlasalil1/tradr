import React, { useState } from 'react';
import { Plus, Trash2, Search } from 'lucide-react';

const InstrumentSelection = ({
  selectedSpots,
  selectedOptions,
  addSpot,
  removeSpot,
  addOption,
  removeOption
}) => {
  const [spotSearch, setSpotSearch] = useState('');
  const [optionConfig, setOptionConfig] = useState({
    spot: '',
    strike: '',
    type: 'CALL',
    expiry: ''
  });

  const handleAddSpot = () => {
    if (spotSearch.trim()) {
      addSpot(spotSearch.trim().toUpperCase());
      setSpotSearch('');
    }
  };

  const handleAddOption = () => {
    if (optionConfig.spot && optionConfig.strike && optionConfig.expiry) {
      addOption(optionConfig.spot, optionConfig);
      setOptionConfig({
        spot: '',
        strike: '',
        type: 'CALL',
        expiry: ''
      });
    }
  };

  return (
    <div className="space-y-6">
      {/* Spot Instruments */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Spot Instruments</h3>

        <div className="flex gap-2 mb-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
            <input
              type="text"
              value={spotSearch}
              onChange={(e) => setSpotSearch(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleAddSpot()}
              placeholder="Enter symbol (e.g., AAPL, TSLA)"
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>
          <button
            onClick={handleAddSpot}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 flex items-center"
          >
            <Plus className="w-4 h-4 mr-1" />
            Add
          </button>
        </div>

        <div className="space-y-2">
          {selectedSpots.length === 0 ? (
            <p className="text-sm text-gray-500 text-center py-4">No spot instruments selected</p>
          ) : (
            selectedSpots.map((spot) => (
              <div key={spot} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                <span className="font-medium text-gray-900">{spot}</span>
                <button
                  onClick={() => removeSpot(spot)}
                  className="text-red-600 hover:text-red-800"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Options */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Options</h3>

        <div className="grid grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Underlying</label>
            <select
              value={optionConfig.spot}
              onChange={(e) => setOptionConfig({ ...optionConfig, spot: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Select spot</option>
              {selectedSpots.map((spot) => (
                <option key={spot} value={spot}>{spot}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Strike Price</label>
            <input
              type="number"
              value={optionConfig.strike}
              onChange={(e) => setOptionConfig({ ...optionConfig, strike: e.target.value })}
              placeholder="100.00"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Type</label>
            <select
              value={optionConfig.type}
              onChange={(e) => setOptionConfig({ ...optionConfig, type: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            >
              <option value="CALL">Call</option>
              <option value="PUT">Put</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Expiry</label>
            <input
              type="date"
              value={optionConfig.expiry}
              onChange={(e) => setOptionConfig({ ...optionConfig, expiry: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <button
          onClick={handleAddOption}
          disabled={!optionConfig.spot || !optionConfig.strike || !optionConfig.expiry}
          className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center justify-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Option
        </button>

        <div className="mt-4 space-y-2">
          {selectedOptions.length === 0 ? (
            <p className="text-sm text-gray-500 text-center py-4">No options selected</p>
          ) : (
            selectedOptions.map((option) => (
              <div key={option.key} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                <div className="flex-1">
                  <span className="font-medium text-gray-900">
                    {option.spot} {option.strike} {option.type}
                  </span>
                  <span className="text-sm text-gray-500 ml-2">
                    Exp: {option.expiry}
                  </span>
                </div>
                <button
                  onClick={() => removeOption(option.key)}
                  className="text-red-600 hover:text-red-800"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default InstrumentSelection;
