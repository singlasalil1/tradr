import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { TrendingUp, TrendingDown, Minus, Newspaper as News, Brain, Target } from 'lucide-react';

const AnalysisResults = ({ data }) => {
  if (!data || !data.success) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Analysis data not available</p>
      </div>
    );
  }

  const { symbol, analysis_results, total_articles, all_articles, signals } = data;

  const renderSentimentAnalysis = () => {
    if (!analysis_results?.finbert_sentiment) return null;

    const sentiment = analysis_results.finbert_sentiment;
    const score = sentiment.metadata?.sentiment_score || 0;
    const label = sentiment.metadata?.sentiment_label || 'neutral';
    const confidence = sentiment.confidence || 0;

    const getSentimentIcon = () => {
      if (score > 0.1) return <TrendingUp className="w-5 h-5 text-green-500" />;
      if (score < -0.1) return <TrendingDown className="w-5 h-5 text-red-500" />;
      return <Minus className="w-5 h-5 text-gray-500" />;
    };

    const getSentimentColor = () => {
      if (score > 0.1) return 'text-green-600 bg-green-50 border-green-200';
      if (score < -0.1) return 'text-red-600 bg-red-50 border-red-200';
      return 'text-gray-600 bg-gray-50 border-gray-200';
    };

    // Prepare data for sentiment score visualization
    const sentimentData = [
      { name: 'Positive', value: Math.max(0, score * 100) },
      { name: 'Negative', value: Math.max(0, -score * 100) },
      { name: 'Neutral', value: Math.max(0, 100 - Math.abs(score * 100)) }
    ];

    const COLORS = ['#22c55e', '#ef4444', '#6b7280'];

    return (
      <div className="bg-white border border-gray-200 rounded-lg p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Brain className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold text-gray-900">Sentiment Analysis</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Sentiment Metrics */}
          <div className="space-y-3">
            <div className={`p-3 rounded-lg border ${getSentimentColor()}`}>
              <div className="flex items-center justify-between">
                <span className="font-medium">Overall Sentiment</span>
                {getSentimentIcon()}
              </div>
              <div className="mt-1">
                <span className="text-2xl font-bold">{label.toUpperCase()}</span>
                <div className="text-sm opacity-75">
                  Score: {score.toFixed(3)} | Confidence: {(confidence * 100).toFixed(1)}%
                </div>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-2 text-sm">
              <div className="text-center p-2 bg-green-50 rounded">
                <div className="font-semibold text-green-600">
                  {Math.max(0, score * 100).toFixed(1)}%
                </div>
                <div className="text-green-500">Positive</div>
              </div>
              <div className="text-center p-2 bg-gray-50 rounded">
                <div className="font-semibold text-gray-600">
                  {(100 - Math.abs(score * 100)).toFixed(1)}%
                </div>
                <div className="text-gray-500">Neutral</div>
              </div>
              <div className="text-center p-2 bg-red-50 rounded">
                <div className="font-semibold text-red-600">
                  {Math.max(0, -score * 100).toFixed(1)}%
                </div>
                <div className="text-red-500">Negative</div>
              </div>
            </div>
          </div>

          {/* Sentiment Chart */}
          <div className="h-32">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={sentimentData}
                  cx="50%"
                  cy="50%"
                  innerRadius={30}
                  outerRadius={60}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {sentimentData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `${value.toFixed(1)}%`} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    );
  };

  const renderArticlesSummary = () => {
    if (!all_articles || all_articles.length === 0) return null;

    // Group articles by sentiment
    const sentimentGroups = all_articles.reduce((acc, article) => {
      if (!article.sentiment) return acc;

      const label = article.sentiment.label;
      if (!acc[label]) acc[label] = [];
      acc[label].push(article);
      return acc;
    }, {});

    const chartData = Object.entries(sentimentGroups).map(([label, articles]) => ({
      sentiment: label.charAt(0).toUpperCase() + label.slice(1),
      count: articles.length,
      avgScore: articles.reduce((sum, a) => sum + (a.sentiment?.score || 0), 0) / articles.length
    }));

    return (
      <div className="bg-white border border-gray-200 rounded-lg p-4">
        <div className="flex items-center space-x-2 mb-4">
          <News className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold text-gray-900">Articles Analysis</h3>
          <span className="text-sm text-gray-500">({total_articles} total)</span>
        </div>

        <div className="h-40 mb-4">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="sentiment" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Top articles preview */}
        <div className="space-y-2 max-h-32 overflow-y-auto">
          {all_articles.slice(0, 3).map((article, index) => (
            <div key={index} className="p-2 bg-gray-50 rounded text-sm">
              <div className="font-medium truncate">{article.title}</div>
              <div className="flex items-center justify-between text-xs text-gray-500">
                <span>{article.source}</span>
                {article.sentiment && (
                  <span className={`px-2 py-0.5 rounded ${
                    article.sentiment.label === 'positive' ? 'bg-green-100 text-green-600' :
                    article.sentiment.label === 'negative' ? 'bg-red-100 text-red-600' :
                    'bg-gray-100 text-gray-600'
                  }`}>
                    {article.sentiment.label}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const renderTradingSignals = () => {
    if (!signals || signals.length === 0) return null;

    return (
      <div className="bg-white border border-gray-200 rounded-lg p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Target className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold text-gray-900">Trading Signals</h3>
        </div>

        <div className="space-y-3">
          {signals.map((signal, index) => {
            const isPositive = signal.signal_type.includes('BUY');
            const isNegative = signal.signal_type.includes('SELL');

            return (
              <div key={index} className={`p-3 rounded-lg border ${
                isPositive ? 'bg-green-50 border-green-200' :
                isNegative ? 'bg-red-50 border-red-200' :
                'bg-yellow-50 border-yellow-200'
              }`}>
                <div className="flex items-center justify-between mb-2">
                  <span className={`font-semibold ${
                    isPositive ? 'text-green-700' :
                    isNegative ? 'text-red-700' :
                    'text-yellow-700'
                  }`}>
                    {signal.signal_type}
                  </span>
                  <span className="text-sm text-gray-500">
                    {(signal.confidence * 100).toFixed(1)}% confidence
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-gray-500">Expected Return:</span>
                    <span className={`ml-1 font-medium ${
                      signal.expected_return >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {(signal.expected_return * 100).toFixed(2)}%
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-500">Risk Score:</span>
                    <span className="ml-1 font-medium text-gray-700">
                      {(signal.risk_score * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>

                {signal.rationale && (
                  <div className="mt-2 text-sm text-gray-600">
                    {signal.rationale}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-4">
      {renderSentimentAnalysis()}
      {renderArticlesSummary()}
      {renderTradingSignals()}
    </div>
  );
};

export default AnalysisResults;