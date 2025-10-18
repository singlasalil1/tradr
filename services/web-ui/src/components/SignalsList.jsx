import React from 'react';
import { Target, TrendingUp, TrendingDown, Minus, Shield, DollarSign } from 'lucide-react';

const SignalsList = ({ data }) => {
  if (!data || !data.success) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Signals data not available</p>
      </div>
    );
  }

  const signals = data.signals || [];

  if (signals.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
        <p className="text-gray-600">No trading signals generated</p>
      </div>
    );
  }

  const getSignalIcon = (signalType) => {
    if (signalType.includes('BUY')) {
      return <TrendingUp className="w-5 h-5 text-green-500" />;
    } else if (signalType.includes('SELL')) {
      return <TrendingDown className="w-5 h-5 text-red-500" />;
    } else {
      return <Minus className="w-5 h-5 text-gray-500" />;
    }
  };

  const getSignalColor = (signalType) => {
    if (signalType.includes('BUY')) {
      return 'bg-green-50 border-green-200 text-green-800';
    } else if (signalType.includes('SELL')) {
      return 'bg-red-50 border-red-200 text-red-800';
    } else {
      return 'bg-yellow-50 border-yellow-200 text-yellow-800';
    }
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-600 bg-green-100';
    if (confidence >= 0.6) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const getRiskColor = (riskScore) => {
    if (riskScore <= 0.3) return 'text-green-600';
    if (riskScore <= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg">
      {/* Header */}
      <div className="flex items-center space-x-2 p-4 border-b border-gray-200">
        <Target className="w-5 h-5 text-primary-500" />
        <h3 className="font-semibold text-gray-900">Trading Signals</h3>
        <span className="text-sm text-gray-500">({signals.length} signal{signals.length > 1 ? 's' : ''})</span>
      </div>

      {/* Signals List */}
      <div className="divide-y divide-gray-100">
        {signals.map((signal, index) => (
          <div key={index} className="p-4">
            <div className={`p-4 rounded-lg border ${getSignalColor(signal.signal_type)}`}>
              {/* Signal Header */}
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center space-x-2">
                  {getSignalIcon(signal.signal_type)}
                  <span className="font-bold text-lg">{signal.signal_type}</span>
                </div>
                <div className={`px-2 py-1 rounded-full text-xs font-medium ${getConfidenceColor(signal.confidence)}`}>
                  {(signal.confidence * 100).toFixed(1)}% Confidence
                </div>
              </div>

              {/* Signal Details Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-3">
                {/* Expected Return */}
                <div className="flex items-center space-x-2">
                  <DollarSign className="w-4 h-4 text-gray-500" />
                  <div>
                    <div className="text-xs text-gray-500">Expected Return</div>
                    <div className={`font-semibold ${
                      signal.expected_return >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {signal.expected_return >= 0 ? '+' : ''}{(signal.expected_return * 100).toFixed(2)}%
                    </div>
                  </div>
                </div>

                {/* Risk Score */}
                <div className="flex items-center space-x-2">
                  <Shield className="w-4 h-4 text-gray-500" />
                  <div>
                    <div className="text-xs text-gray-500">Risk Score</div>
                    <div className={`font-semibold ${getRiskColor(signal.risk_score)}`}>
                      {(signal.risk_score * 100).toFixed(1)}%
                    </div>
                  </div>
                </div>

                {/* Time Horizon */}
                <div className="flex items-center space-x-2">
                  <Target className="w-4 h-4 text-gray-500" />
                  <div>
                    <div className="text-xs text-gray-500">Time Horizon</div>
                    <div className="font-semibold text-gray-700">
                      {signal.time_horizon?.replace('_', ' ') || 'N/A'}
                    </div>
                  </div>
                </div>
              </div>

              {/* Signal Rationale */}
              {signal.rationale && (
                <div className="mt-3 p-3 bg-white bg-opacity-50 rounded border border-white border-opacity-30">
                  <div className="text-xs text-gray-500 mb-1">Rationale</div>
                  <div className="text-sm">{signal.rationale}</div>
                </div>
              )}

              {/* Signal Strength Indicator */}
              <div className="mt-3">
                <div className="text-xs text-gray-500 mb-1">Signal Strength</div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      signal.confidence >= 0.8 ? 'bg-green-500' :
                      signal.confidence >= 0.6 ? 'bg-yellow-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${signal.confidence * 100}%` }}
                  ></div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200 text-center">
        <p className="text-xs text-gray-500">
          Signals generated based on sentiment analysis and market data
        </p>
      </div>
    </div>
  );
};

export default SignalsList;