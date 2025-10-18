import React from 'react';

const StrategyTemplates = ({ onSelectTemplate, underlyingPrice, atmStrike }) => {
  const strategies = [
    {
      id: 'long-call',
      name: 'Long Call',
      description: 'Bullish strategy - Buy call option',
      riskReward: 'Limited Risk, Unlimited Reward',
      marketView: 'Bullish',
      maxLoss: 'Premium Paid',
      maxProfit: 'Unlimited',
      breakeven: 'Strike + Premium',
      legs: [
        { action: 'BUY', type: 'CE', strikeOffset: 0, qty: 1 }
      ]
    },
    {
      id: 'long-put',
      name: 'Long Put',
      description: 'Bearish strategy - Buy put option',
      riskReward: 'Limited Risk, High Reward',
      marketView: 'Bearish',
      maxLoss: 'Premium Paid',
      maxProfit: 'Strike - Premium',
      breakeven: 'Strike - Premium',
      legs: [
        { action: 'BUY', type: 'PE', strikeOffset: 0, qty: 1 }
      ]
    },
    {
      id: 'long-straddle',
      name: 'Long Straddle',
      description: 'Buy ATM call + put - Profit from big moves in either direction',
      riskReward: 'Limited Risk, Unlimited Reward',
      marketView: 'High Volatility Expected',
      maxLoss: 'Total Premium Paid',
      maxProfit: 'Unlimited',
      breakeven: 'Strike ± Total Premium',
      legs: [
        { action: 'BUY', type: 'CE', strikeOffset: 0, qty: 1 },
        { action: 'BUY', type: 'PE', strikeOffset: 0, qty: 1 }
      ]
    },
    {
      id: 'short-straddle',
      name: 'Short Straddle',
      description: 'Sell ATM call + put - Profit from low volatility',
      riskReward: 'Limited Reward, Unlimited Risk',
      marketView: 'Low Volatility Expected',
      maxLoss: 'Unlimited',
      maxProfit: 'Total Premium Received',
      breakeven: 'Strike ± Total Premium',
      legs: [
        { action: 'SELL', type: 'CE', strikeOffset: 0, qty: 1 },
        { action: 'SELL', type: 'PE', strikeOffset: 0, qty: 1 }
      ]
    },
    {
      id: 'long-strangle',
      name: 'Long Strangle',
      description: 'Buy OTM call + put - Cheaper than straddle, needs bigger move',
      riskReward: 'Limited Risk, Unlimited Reward',
      marketView: 'High Volatility Expected',
      maxLoss: 'Total Premium Paid',
      maxProfit: 'Unlimited',
      breakeven: '2 Points (Each Strike ± Premium)',
      legs: [
        { action: 'BUY', type: 'CE', strikeOffset: 100, qty: 1 },
        { action: 'BUY', type: 'PE', strikeOffset: -100, qty: 1 }
      ]
    },
    {
      id: 'bull-call-spread',
      name: 'Bull Call Spread',
      description: 'Buy lower strike call, Sell higher strike call',
      riskReward: 'Limited Risk, Limited Reward',
      marketView: 'Moderately Bullish',
      maxLoss: 'Net Premium Paid',
      maxProfit: 'Strike Difference - Premium',
      breakeven: 'Lower Strike + Net Premium',
      legs: [
        { action: 'BUY', type: 'CE', strikeOffset: 0, qty: 1 },
        { action: 'SELL', type: 'CE', strikeOffset: 100, qty: 1 }
      ]
    },
    {
      id: 'bear-put-spread',
      name: 'Bear Put Spread',
      description: 'Buy higher strike put, Sell lower strike put',
      riskReward: 'Limited Risk, Limited Reward',
      marketView: 'Moderately Bearish',
      maxLoss: 'Net Premium Paid',
      maxProfit: 'Strike Difference - Premium',
      breakeven: 'Higher Strike - Net Premium',
      legs: [
        { action: 'BUY', type: 'PE', strikeOffset: 0, qty: 1 },
        { action: 'SELL', type: 'PE', strikeOffset: -100, qty: 1 }
      ]
    },
    {
      id: 'iron-condor',
      name: 'Iron Condor',
      description: 'Sell OTM call spread + put spread - Profit from range-bound market',
      riskReward: 'Limited Risk, Limited Reward',
      marketView: 'Range Bound / Low Volatility',
      maxLoss: 'Strike Width - Premium',
      maxProfit: 'Net Premium Received',
      breakeven: '2 Points',
      legs: [
        { action: 'BUY', type: 'PE', strikeOffset: -200, qty: 1 },
        { action: 'SELL', type: 'PE', strikeOffset: -100, qty: 1 },
        { action: 'SELL', type: 'CE', strikeOffset: 100, qty: 1 },
        { action: 'BUY', type: 'CE', strikeOffset: 200, qty: 1 }
      ]
    },
    {
      id: 'butterfly',
      name: 'Long Call Butterfly',
      description: 'Buy 1 ITM, Sell 2 ATM, Buy 1 OTM - Max profit at middle strike',
      riskReward: 'Limited Risk, Limited Reward',
      marketView: 'Neutral / Low Volatility',
      maxLoss: 'Net Premium Paid',
      maxProfit: 'Middle Strike - Lower Strike - Premium',
      breakeven: '2 Points',
      legs: [
        { action: 'BUY', type: 'CE', strikeOffset: -100, qty: 1 },
        { action: 'SELL', type: 'CE', strikeOffset: 0, qty: 2 },
        { action: 'BUY', type: 'CE', strikeOffset: 100, qty: 1 }
      ]
    },
    {
      id: 'ratio-spread',
      name: 'Call Ratio Spread',
      description: 'Buy 1 ATM call, Sell 2 OTM calls',
      riskReward: 'Limited Risk, Limited Reward',
      marketView: 'Moderately Bullish',
      maxLoss: 'Limited at higher strike',
      maxProfit: 'At sold strike',
      breakeven: '2 Points',
      legs: [
        { action: 'BUY', type: 'CE', strikeOffset: 0, qty: 1 },
        { action: 'SELL', type: 'CE', strikeOffset: 100, qty: 2 }
      ]
    }
  ];

  const getViewColor = (view) => {
    if (view.includes('Bullish')) return 'text-green-600 bg-green-50';
    if (view.includes('Bearish')) return 'text-red-600 bg-red-50';
    if (view.includes('Volatility')) return 'text-purple-600 bg-purple-50';
    return 'text-blue-600 bg-blue-50';
  };

  return (
    <div className="space-y-4">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">Strategy Templates</h3>
        <p className="text-sm text-gray-600">
          Click on a strategy to automatically build it based on current market conditions
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {strategies.map((strategy) => (
          <div
            key={strategy.id}
            onClick={() => onSelectTemplate(strategy)}
            className="border border-gray-200 rounded-lg p-4 hover:border-blue-500 hover:shadow-md transition-all cursor-pointer bg-white"
          >
            <div className="flex items-start justify-between mb-3">
              <h4 className="text-base font-semibold text-gray-900">{strategy.name}</h4>
              <span className={`px-2 py-1 rounded text-xs font-medium ${getViewColor(strategy.marketView)}`}>
                {strategy.marketView}
              </span>
            </div>

            <p className="text-sm text-gray-600 mb-3">{strategy.description}</p>

            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="text-gray-500">Risk/Reward:</span>
                <span className="font-medium text-gray-700">{strategy.riskReward}</span>
              </div>

              <div className="flex items-center justify-between text-xs">
                <span className="text-gray-500">Max Loss:</span>
                <span className="font-medium text-red-600">{strategy.maxLoss}</span>
              </div>

              <div className="flex items-center justify-between text-xs">
                <span className="text-gray-500">Max Profit:</span>
                <span className="font-medium text-green-600">{strategy.maxProfit}</span>
              </div>

              <div className="flex items-center justify-between text-xs">
                <span className="text-gray-500">Breakeven:</span>
                <span className="font-medium text-gray-700">{strategy.breakeven}</span>
              </div>
            </div>

            <div className="mt-3 pt-3 border-t border-gray-200">
              <div className="text-xs text-gray-500 mb-2">Legs:</div>
              <div className="flex flex-wrap gap-1">
                {strategy.legs.map((leg, idx) => (
                  <span
                    key={idx}
                    className={`px-2 py-1 rounded text-xs ${
                      leg.action === 'BUY'
                        ? 'bg-green-100 text-green-700'
                        : 'bg-red-100 text-red-700'
                    }`}
                  >
                    {leg.action} {leg.qty}x {leg.type}
                  </span>
                ))}
              </div>
            </div>

            <button className="mt-3 w-full px-3 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 transition-colors">
              Build Strategy
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default StrategyTemplates;
