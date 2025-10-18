import React from 'react';
import { Info, TrendingUp, Shield, Target } from 'lucide-react';

const StrategyPreview = ({ strategyExplanation }) => {
  return (
    <div className="space-y-4">
      <div className="flex items-center space-x-2">
        <Info className="w-5 h-5 text-blue-600" />
        <h3 className="text-lg font-semibold text-gray-900">Strategy Information</h3>
      </div>

      {strategyExplanation?.overview && (
        <div className="bg-blue-50 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-2">Overview</h4>
          <p className="text-sm text-gray-700">{strategyExplanation.overview}</p>
        </div>
      )}

      {strategyExplanation?.entryLogic && (
        <div className="bg-green-50 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-2">
            <TrendingUp className="w-4 h-4 text-green-600" />
            <h4 className="text-sm font-semibold text-gray-900">Entry Logic</h4>
          </div>
          <p className="text-sm text-gray-700">{strategyExplanation.entryLogic}</p>
        </div>
      )}

      {strategyExplanation?.exitLogic && (
        <div className="bg-red-50 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-2">
            <Target className="w-4 h-4 text-red-600" />
            <h4 className="text-sm font-semibold text-gray-900">Exit Logic</h4>
          </div>
          <p className="text-sm text-gray-700">{strategyExplanation.exitLogic}</p>
        </div>
      )}

      {strategyExplanation?.riskManagement && (
        <div className="bg-yellow-50 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-2">
            <Shield className="w-4 h-4 text-yellow-600" />
            <h4 className="text-sm font-semibold text-gray-900">Risk Management</h4>
          </div>
          <p className="text-sm text-gray-700">{strategyExplanation.riskManagement}</p>
        </div>
      )}

      {strategyExplanation?.keyPoints && strategyExplanation.keyPoints.length > 0 && (
        <div className="bg-gray-50 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-2">Key Points</h4>
          <ul className="list-disc list-inside space-y-1">
            {strategyExplanation.keyPoints.map((point, index) => (
              <li key={index} className="text-sm text-gray-700">{point}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default StrategyPreview;
