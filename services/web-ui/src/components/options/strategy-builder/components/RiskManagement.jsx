import React from 'react';
import { Shield, DollarSign, TrendingDown, TrendingUp } from 'lucide-react';

const RiskManagement = ({
  riskParams,
  updateRiskParam
}) => {
  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900">Risk Management</h2>
          <p className="text-sm text-gray-600 mt-1">
            Configure risk parameters and position sizing for your strategy
          </p>
        </div>

        <div className="grid grid-cols-2 gap-6">
          {/* Position Size */}
          <div className="space-y-2">
            <label className="flex items-center text-sm font-medium text-gray-700">
              <DollarSign className="w-4 h-4 mr-2 text-blue-600" />
              Max Position Size
            </label>
            <input
              type="number"
              value={riskParams.maxPositionSize || 1}
              onChange={(e) => updateRiskParam('maxPositionSize', parseFloat(e.target.value))}
              min="0.1"
              step="0.1"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              placeholder="1"
            />
            <p className="text-xs text-gray-500">Maximum position size per trade</p>
          </div>

          {/* Max Loss Per Trade */}
          <div className="space-y-2">
            <label className="flex items-center text-sm font-medium text-gray-700">
              <TrendingDown className="w-4 h-4 mr-2 text-red-600" />
              Max Loss Per Trade (%)
            </label>
            <input
              type="number"
              value={riskParams.maxLossPerTrade || 2}
              onChange={(e) => updateRiskParam('maxLossPerTrade', parseFloat(e.target.value))}
              min="0.1"
              step="0.1"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              placeholder="2"
            />
            <p className="text-xs text-gray-500">Maximum loss allowed per trade as percentage</p>
          </div>

          {/* Take Profit */}
          <div className="space-y-2">
            <label className="flex items-center text-sm font-medium text-gray-700">
              <TrendingUp className="w-4 h-4 mr-2 text-green-600" />
              Take Profit (%)
            </label>
            <input
              type="number"
              value={riskParams.takeProfit || ''}
              onChange={(e) => updateRiskParam('takeProfit', e.target.value ? parseFloat(e.target.value) : null)}
              min="0.1"
              step="0.1"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              placeholder="Optional"
            />
            <p className="text-xs text-gray-500">Take profit at this percentage gain (optional)</p>
          </div>

          {/* Stop Loss */}
          <div className="space-y-2">
            <label className="flex items-center text-sm font-medium text-gray-700">
              <Shield className="w-4 h-4 mr-2 text-orange-600" />
              Stop Loss (%)
            </label>
            <input
              type="number"
              value={riskParams.stopLoss || ''}
              onChange={(e) => updateRiskParam('stopLoss', e.target.value ? parseFloat(e.target.value) : null)}
              min="0.1"
              step="0.1"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              placeholder="Optional"
            />
            <p className="text-xs text-gray-500">Stop loss at this percentage loss (optional)</p>
          </div>
        </div>

        {/* Additional Risk Settings */}
        <div className="mt-6 pt-6 border-t border-gray-200">
          <h3 className="text-sm font-semibold text-gray-900 mb-4">Additional Settings</h3>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <label className="text-sm font-medium text-gray-700">Trailing Stop Loss</label>
                <p className="text-xs text-gray-500">Enable trailing stop loss</p>
              </div>
              <input
                type="checkbox"
                checked={riskParams.trailingStopLoss || false}
                onChange={(e) => updateRiskParam('trailingStopLoss', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
            </div>

            {riskParams.trailingStopLoss && (
              <div className="ml-6 space-y-2">
                <label className="text-sm font-medium text-gray-700">
                  Trailing Stop Distance (%)
                </label>
                <input
                  type="number"
                  value={riskParams.trailingStopDistance || 1}
                  onChange={(e) => updateRiskParam('trailingStopDistance', parseFloat(e.target.value))}
                  min="0.1"
                  step="0.1"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                />
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default RiskManagement;
