import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, TrendingUp, Calendar, BarChart3, Newspaper, Brain, Zap, ArrowRight } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { stockService, aiService } from '../services/api';
import { saveStrategy } from '../services/strategyService';
import { strategyTemplates } from '../utils/yamlGenerator';

const StockAnalysis = () => {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedStock, setSelectedStock] = useState(null);
  const [searchResults, setSearchResults] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searchLoading, setSearchLoading] = useState(false);
  const [chartData, setChartData] = useState([]);
  const [recommendations, setRecommendations] = useState([]);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    setSearchLoading(true);
    try {
      const response = await stockService.searchStocks(searchQuery, 10);
      if (response.success && response.results) {
        setSearchResults(response.results);
      }
    } catch (error) {
      console.error('Search failed:', error);
      alert('Failed to search stocks: ' + error.message);
    } finally {
      setSearchLoading(false);
    }
  };

  const generateRecommendations = (analysisData, symbol) => {
    if (!analysisData?.analysis_results?.finbert_sentiment) return [];

    const sentiment = analysisData.analysis_results.finbert_sentiment;
    const avgScore = sentiment.metadata.individual_sentiments.reduce((sum, s) => sum + s.score, 0) / sentiment.metadata.num_articles;
    const confidence = sentiment.confidence;

    const recommendations = [];

    // Bullish strategies
    if (avgScore > 0.2 && confidence > 0.6) {
      recommendations.push({
        name: `${symbol} Momentum Long`,
        type: 'ema_crossover',
        description: 'EMA Crossover for bullish momentum',
        reason: 'Strong positive sentiment detected',
        confidence: 'High',
        timeframe: '1h',
        icon: '📈'
      });

      recommendations.push({
        name: `${symbol} Trend Following`,
        type: 'macd_momentum',
        description: 'MACD momentum strategy',
        reason: 'Positive news trend',
        confidence: 'High',
        timeframe: '15m',
        icon: '🚀'
      });
    }

    // Bearish strategies
    if (avgScore < -0.2 && confidence > 0.6) {
      recommendations.push({
        name: `${symbol} Short Setup`,
        type: 'rsi_reversal',
        description: 'RSI reversal for downtrend',
        reason: 'Negative sentiment detected',
        confidence: 'High',
        timeframe: '1h',
        icon: '📉'
      });
    }

    // Neutral/Range-bound strategies
    if (Math.abs(avgScore) < 0.2 || confidence < 0.6) {
      recommendations.push({
        name: `${symbol} Range Trading`,
        type: 'rsi_reversal',
        description: 'RSI mean reversion strategy',
        reason: 'Neutral sentiment, good for range trading',
        confidence: 'Medium',
        timeframe: '1h',
        icon: '↔️'
      });

      recommendations.push({
        name: `${symbol} Volatility Play`,
        type: 'ema_crossover',
        description: 'Capture short-term volatility',
        reason: 'Mixed signals, trade breakouts',
        confidence: 'Medium',
        timeframe: '5m',
        icon: '⚡'
      });
    }

    return recommendations;
  };

  const handleCreateStrategy = (recommendation) => {
    // Get the template based on strategy type
    const templateKey = recommendation.type;
    const template = strategyTemplates[templateKey];

    if (!template) {
      alert('Strategy template not found');
      return;
    }

    // Build complete strategy with all required fields
    const strategy = {
      name: recommendation.name,
      description: recommendation.description,
      type: recommendation.type,
      symbol: selectedStock.symbol,
      exchange: 'NSE',
      quantity: 10,

      // Broker configuration
      broker: {
        type: 'paper',
        trading_mode: 'paper',
        initial_capital: 100000.0,
        enable_real_orders: false,
        max_daily_loss: 5000.0,
        max_position_size: 10000.0
      },

      // Settings
      settings: {
        max_open_positions: 6,
        risk_per_trade: 0.02,
        default_quantity: 120
      },

      // Indicators from template
      indicators: template.indicators,

      // Entry/Exit conditions from template
      entryCondition: template.entryCondition,
      exitCondition: template.exitCondition,

      // Status fields
      status: 'draft',
      winRate: 0,
      totalReturn: 0,
      trades: 0
    };

    saveStrategy(strategy);
    alert(`Strategy "${recommendation.name}" created successfully! Go to Strategies page to view it.`);
  };

  const handleSelectStock = async (stock) => {
    setSelectedStock(stock);
    setSearchResults([]); // Clear search results
    setLoading(true);

    // Generate sample chart data
    const basePrice = stock.price || 100;
    const data = [];
    const now = new Date();

    for (let i = 30; i >= 0; i--) {
      const date = new Date(now);
      date.setDate(date.getDate() - i);
      data.push({
        date: date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        price: basePrice + (Math.random() * 20 - 10)
      });
    }
    setChartData(data);

    try {
      // Get news analysis
      const analysisResponse = await aiService.analyzeNews(stock.symbol, 10);
      setAnalysis(analysisResponse);

      // Generate strategy recommendations
      const recs = generateRecommendations(analysisResponse, stock.symbol);
      setRecommendations(recs);
    } catch (error) {
      console.error('Analysis failed:', error);
      alert('Failed to analyze stock: ' + error.message);
    } finally {
      setLoading(false);
    }
  };


  return (
    <div className="space-y-6">
      {/* Search Section */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-center space-x-4">
          <div className="flex-1 relative">
            <Search className="w-5 h-5 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="Search by name or symbol (e.g., Apple, AAPL, Tesla, TSLA)"
              className="w-full pl-11 pr-4 py-3 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          <button
            onClick={handleSearch}
            disabled={searchLoading}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 font-medium"
          >
            {searchLoading ? 'Searching...' : 'Search'}
          </button>
        </div>

        {/* Search Results */}
        {searchResults.length > 0 && (
          <div className="mt-4 space-y-2 max-h-96 overflow-y-auto">
            {searchResults.map((stock, index) => (
              <button
                key={index}
                onClick={() => handleSelectStock(stock)}
                className="w-full flex items-start justify-between p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors text-left"
              >
                <div className="flex items-start space-x-4 flex-1 mr-4">
                  <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center flex-shrink-0">
                    <span className="text-sm font-bold text-blue-600">{stock.symbol}</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-1">
                      <h4 className="text-sm font-semibold text-gray-900">{stock.name}</h4>
                      <span className="text-xs text-gray-400">({stock.symbol})</span>
                    </div>
                    <p className="text-xs text-gray-500 mb-1">{stock.sector} • {stock.exchange}</p>
                    {stock.description && (
                      <p className="text-xs text-gray-600 line-clamp-2">{stock.description}</p>
                    )}
                  </div>
                </div>
                {stock.price && (
                  <div className="text-right flex-shrink-0">
                    <p className="text-sm font-semibold text-gray-900">${stock.price.toFixed(2)}</p>
                    {stock.change_percent && (
                      <p className={`text-xs font-medium ${stock.change_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {stock.change_percent >= 0 ? '+' : ''}{stock.change_percent.toFixed(2)}%
                      </p>
                    )}
                  </div>
                )}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Selected Stock Analysis */}
      {selectedStock && (
        <div className="space-y-6">
          {/* Stock Header & Overview */}
          <div className="bg-gradient-to-br from-white to-blue-50 rounded-lg border border-gray-200 p-6">
            <div className="flex items-start justify-between mb-6">
              <div className="flex items-start space-x-4">
                <div className="w-16 h-16 bg-blue-600 rounded-xl flex items-center justify-center shadow-lg">
                  <span className="text-xl font-bold text-white">{selectedStock.symbol}</span>
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-1">{selectedStock.name}</h2>
                  <div className="flex items-center space-x-3 text-sm">
                    <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded-md font-medium">{selectedStock.sector}</span>
                    <span className="text-gray-500">•</span>
                    <span className="text-gray-600">{selectedStock.exchange}</span>
                    {selectedStock.market_cap && (
                      <>
                        <span className="text-gray-500">•</span>
                        <span className="text-gray-600">Market Cap: ${(selectedStock.market_cap / 1e9).toFixed(2)}B</span>
                      </>
                    )}
                  </div>
                </div>
              </div>
              {selectedStock.price && (
                <div className="text-right">
                  <p className="text-3xl font-bold text-gray-900">${selectedStock.price.toFixed(2)}</p>
                  {selectedStock.change_percent && (
                    <div className="flex items-center justify-end space-x-1 mt-1">
                      <TrendingUp className={`w-4 h-4 ${selectedStock.change_percent >= 0 ? 'text-green-600' : 'text-red-600 rotate-180'}`} />
                      <span className={`text-sm font-medium ${selectedStock.change_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {selectedStock.change_percent >= 0 ? '+' : ''}{selectedStock.change_percent.toFixed(2)}%
                      </span>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Company Description & Metadata */}
            <div className="space-y-4 pt-4 border-t border-gray-200">
              {/* Description */}
              {selectedStock.description && (
                <div>
                  <h3 className="text-sm font-semibold text-gray-700 mb-2">About</h3>
                  <p className="text-sm text-gray-600 leading-relaxed">{selectedStock.description}</p>
                </div>
              )}

              {/* Key Metrics Grid */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
                {selectedStock.pe_ratio && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">P/E Ratio</p>
                    <p className="text-lg font-bold text-gray-900">{selectedStock.pe_ratio.toFixed(2)}</p>
                  </div>
                )}
                {selectedStock.volume && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">Volume</p>
                    <p className="text-lg font-bold text-gray-900">{(selectedStock.volume / 1e6).toFixed(2)}M</p>
                  </div>
                )}
                {selectedStock.day_high && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">Day High</p>
                    <p className="text-lg font-bold text-gray-900">${selectedStock.day_high.toFixed(2)}</p>
                  </div>
                )}
                {selectedStock.day_low && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">Day Low</p>
                    <p className="text-lg font-bold text-gray-900">${selectedStock.day_low.toFixed(2)}</p>
                  </div>
                )}
                {selectedStock.week_52_high && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">52W High</p>
                    <p className="text-lg font-bold text-gray-900">${selectedStock.week_52_high.toFixed(2)}</p>
                  </div>
                )}
                {selectedStock.week_52_low && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">52W Low</p>
                    <p className="text-lg font-bold text-gray-900">${selectedStock.week_52_low.toFixed(2)}</p>
                  </div>
                )}
                {selectedStock.dividend_yield && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">Dividend Yield</p>
                    <p className="text-lg font-bold text-gray-900">{selectedStock.dividend_yield.toFixed(2)}%</p>
                  </div>
                )}
                {selectedStock.beta && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">Beta</p>
                    <p className="text-lg font-bold text-gray-900">{selectedStock.beta.toFixed(2)}</p>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Chart */}
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Price Chart (30 Days)</h3>
              <div className="flex items-center space-x-2">
                <button className="px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50 rounded-lg transition-colors">1D</button>
                <button className="px-3 py-1.5 text-xs font-medium text-white bg-blue-600 rounded-lg">1M</button>
                <button className="px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50 rounded-lg transition-colors">3M</button>
                <button className="px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50 rounded-lg transition-colors">1Y</button>
              </div>
            </div>
            <div className="w-full h-80">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis
                    dataKey="date"
                    tick={{ fontSize: 12 }}
                    stroke="#6b7280"
                  />
                  <YAxis
                    tick={{ fontSize: 12 }}
                    stroke="#6b7280"
                    domain={['auto', 'auto']}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'white',
                      border: '1px solid #e5e7eb',
                      borderRadius: '8px',
                      fontSize: '12px'
                    }}
                    formatter={(value) => [`$${value.toFixed(2)}`, 'Price']}
                  />
                  <Line
                    type="monotone"
                    dataKey="price"
                    stroke="#2563eb"
                    strokeWidth={2}
                    dot={false}
                    activeDot={{ r: 6 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Analysis Results */}
          {loading ? (
            <div className="bg-white rounded-lg border border-gray-200 p-12 flex items-center justify-center">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                <p className="text-sm text-gray-600">Analyzing {selectedStock.symbol}...</p>
              </div>
            </div>
          ) : analysis && analysis.success && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Sentiment Analysis */}
              <div className="bg-white rounded-lg border border-gray-200 p-6">
                <div className="flex items-center space-x-2 mb-4">
                  <Brain className="w-5 h-5 text-blue-600" />
                  <h3 className="text-lg font-semibold text-gray-900">AI Sentiment (FinBERT)</h3>
                </div>
                <div className="space-y-4">
                  {analysis.analysis_results?.finbert_sentiment && (
                    <>
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-gray-600">Overall Sentiment</span>
                        <span className={`text-sm font-semibold ${
                          analysis.analysis_results.finbert_sentiment.metadata.individual_sentiments.reduce((sum, s) => sum + s.score, 0) > 0
                            ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {analysis.analysis_results.finbert_sentiment.metadata.individual_sentiments.reduce((sum, s) => sum + s.score, 0) > 0
                            ? 'Positive' : 'Negative'}
                        </span>
                      </div>
                      <div className="space-y-2">
                        <div className="flex items-center justify-between text-xs text-gray-600">
                          <span>Average Confidence</span>
                          <span>{(analysis.analysis_results.finbert_sentiment.confidence * 100).toFixed(0)}%</span>
                        </div>
                        <div className="w-full bg-gray-100 rounded-full h-2">
                          <div className="bg-blue-600 h-2 rounded-full"
                               style={{ width: `${analysis.analysis_results.finbert_sentiment.confidence * 100}%` }}>
                          </div>
                        </div>
                      </div>
                      <div className="pt-2 border-t border-gray-100">
                        <p className="text-xs text-gray-500 mb-2">Articles Analyzed</p>
                        <p className="text-sm font-semibold text-gray-900">
                          {analysis.analysis_results.finbert_sentiment.metadata.num_articles}
                        </p>
                      </div>
                      <div className="pt-2 border-t border-gray-100">
                        <p className="text-xs text-gray-500 mb-2">Model</p>
                        <p className="text-sm font-semibold text-gray-900">
                          {analysis.analysis_results.finbert_sentiment.metadata.model_used}
                        </p>
                      </div>
                    </>
                  )}
                </div>
              </div>

              {/* News Summary */}
              <div className="bg-white rounded-lg border border-gray-200 p-6">
                <div className="flex items-center space-x-2 mb-4">
                  <Newspaper className="w-5 h-5 text-blue-600" />
                  <h3 className="text-lg font-semibold text-gray-900">Recent News</h3>
                </div>
                <div className="space-y-3 max-h-80 overflow-y-auto">
                  {analysis.analysis_results?.finbert_sentiment?.metadata?.individual_sentiments &&
                   analysis.analysis_results.finbert_sentiment.metadata.individual_sentiments.length > 0 ? (
                    analysis.analysis_results.finbert_sentiment.metadata.individual_sentiments.map((article, idx) => (
                      <div key={idx} className="pb-3 border-b border-gray-100 last:border-0">
                        <p className="text-sm font-medium text-gray-900 mb-1 line-clamp-2">{article.title}</p>
                        <div className="flex items-center justify-between">
                          <span className={`text-xs font-medium ${
                            article.score > 0 ? 'text-green-600' :
                            article.score < 0 ? 'text-red-600' :
                            'text-gray-600'
                          }`}>
                            {article.score > 0 ? 'Positive' : article.score < 0 ? 'Negative' : 'Neutral'}
                            {' '}({article.score.toFixed(2)})
                          </span>
                          <span className="text-xs text-gray-500">
                            {(article.confidence * 100).toFixed(0)}% conf
                          </span>
                        </div>
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-gray-500">No news articles found</p>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Strategy Recommendations */}
          {!loading && recommendations.length > 0 && (
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-2">
                  <Zap className="w-5 h-5 text-blue-600" />
                  <h3 className="text-lg font-semibold text-gray-900">Recommended Strategies</h3>
                </div>
                <button
                  onClick={() => navigate('/strategies')}
                  className="flex items-center space-x-2 text-sm text-blue-600 hover:text-blue-700 font-medium"
                >
                  <span>View All Strategies</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
              <p className="text-sm text-gray-600 mb-4">
                Based on AI sentiment analysis, here are the best trading strategies for {selectedStock.symbol}
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {recommendations.map((rec, idx) => (
                  <div key={idx} className="border border-gray-200 rounded-lg p-4 hover:border-blue-300 hover:shadow-sm transition-all">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex items-center space-x-2">
                        <span className="text-2xl">{rec.icon}</span>
                        <div>
                          <h4 className="text-sm font-semibold text-gray-900">{rec.name}</h4>
                          <p className="text-xs text-gray-500">{rec.timeframe} timeframe</p>
                        </div>
                      </div>
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                        rec.confidence === 'High' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'
                      }`}>
                        {rec.confidence}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">{rec.description}</p>
                    <div className="flex items-center text-xs text-gray-500 mb-3">
                      <span className="font-medium">Reason:</span>
                      <span className="ml-1">{rec.reason}</span>
                    </div>
                    <button
                      onClick={() => handleCreateStrategy(rec)}
                      className="w-full px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
                    >
                      Create Strategy
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default StockAnalysis;