// Chat message types
export const MESSAGE_TYPES = {
  USER: 'user',
  ASSISTANT: 'assistant',
  SYSTEM: 'system',
  ERROR: 'error'
};

// Chat response types
export const RESPONSE_TYPES = {
  TEXT: 'text',
  ANALYSIS: 'analysis',
  STOCKS: 'stocks',
  SIGNALS: 'signals',
  MARKET_DATA: 'market_data',
  ERROR: 'error'
};

// Create a new message
export const createMessage = (content, type = MESSAGE_TYPES.USER, data = null, responseType = RESPONSE_TYPES.TEXT) => ({
  id: Date.now() + Math.random(),
  content,
  type,
  data,
  responseType,
  timestamp: new Date().toISOString(),
});

// Process natural language commands
export const processCommand = (message) => {
  const lowerMessage = message.toLowerCase();

  // Extract symbols
  const symbols = extractSymbols(message);

  // Determine command type
  if (lowerMessage.includes('analyze') || lowerMessage.includes('sentiment') || lowerMessage.includes('news')) {
    return {
      type: 'analyze',
      symbols,
      originalMessage: message
    };
  }

  if (lowerMessage.includes('search') || lowerMessage.includes('find')) {
    const searchQuery = extractSearchQuery(message);
    return {
      type: 'search',
      query: searchQuery,
      originalMessage: message
    };
  }

  if (lowerMessage.includes('trending') || lowerMessage.includes('hot') || lowerMessage.includes('movers')) {
    return {
      type: 'trending',
      originalMessage: message
    };
  }

  if (lowerMessage.includes('screen') || lowerMessage.includes('filter')) {
    return {
      type: 'screen',
      criteria: extractScreeningCriteria(message),
      originalMessage: message
    };
  }

  if (lowerMessage.includes('comprehensive') || lowerMessage.includes('full analysis')) {
    return {
      type: 'comprehensive',
      symbols,
      originalMessage: message
    };
  }

  // Default to NLP processing
  return {
    type: 'nlp',
    originalMessage: message
  };
};

// Extract stock symbols from text
export const extractSymbols = (text) => {
  const words = text.toUpperCase().split(/\s+/);
  const symbols = [];

  // Common stock symbols
  const commonSymbols = ['AAPL', 'TSLA', 'GOOGL', 'MSFT', 'AMZN', 'NVDA', 'META', 'NFLX', 'CRM', 'ORCL'];

  for (const word of words) {
    // Check if it's a known symbol or looks like a stock symbol
    if (commonSymbols.includes(word) || (word.length <= 5 && /^[A-Z]+$/.test(word) && word.length >= 2)) {
      symbols.push(word);
    }
  }

  return symbols;
};

// Extract search query from natural language
export const extractSearchQuery = (text) => {
  const lowerText = text.toLowerCase();

  // Look for patterns like "search for X" or "find X"
  const patterns = [
    /search\s+for\s+(.+)/,
    /find\s+(.+)/,
    /look\s+for\s+(.+)/,
    /get\s+(.+)/
  ];

  for (const pattern of patterns) {
    const match = lowerText.match(pattern);
    if (match) {
      return match[1].trim();
    }
  }

  // If no pattern found, return the whole text minus command words
  return text.replace(/\b(search|find|look|get|for)\b/gi, '').trim();
};

// Extract screening criteria from natural language
export const extractScreeningCriteria = (text) => {
  const criteria = { limit: 50 };
  const lowerText = text.toLowerCase();

  // Sector detection
  const sectors = {
    'tech': 'Technology',
    'technology': 'Technology',
    'health': 'Healthcare',
    'healthcare': 'Healthcare',
    'finance': 'Financial Services',
    'financial': 'Financial Services',
    'energy': 'Energy',
    'consumer': 'Consumer Cyclical',
    'retail': 'Consumer Cyclical'
  };

  for (const [key, value] of Object.entries(sectors)) {
    if (lowerText.includes(key)) {
      criteria.sectors = [value];
      break;
    }
  }

  // Price range detection
  const priceMatch = lowerText.match(/(\$?)(\d+)\s*-\s*(\$?)(\d+)/);
  if (priceMatch) {
    criteria.min_price = parseFloat(priceMatch[2]);
    criteria.max_price = parseFloat(priceMatch[4]);
  }

  // Market cap detection
  if (lowerText.includes('large cap') || lowerText.includes('big')) {
    criteria.min_market_cap = 10000000000; // 10B+
  } else if (lowerText.includes('small cap') || lowerText.includes('small')) {
    criteria.max_market_cap = 2000000000; // Under 2B
  } else if (lowerText.includes('mid cap') || lowerText.includes('medium')) {
    criteria.min_market_cap = 2000000000;
    criteria.max_market_cap = 10000000000;
  }

  return criteria;
};

// Format response based on type
export const formatResponse = (data, responseType) => {
  switch (responseType) {
    case RESPONSE_TYPES.ANALYSIS:
      return formatAnalysisResponse(data);
    case RESPONSE_TYPES.STOCKS:
      return formatStocksResponse(data);
    case RESPONSE_TYPES.SIGNALS:
      return formatSignalsResponse(data);
    case RESPONSE_TYPES.MARKET_DATA:
      return formatMarketDataResponse(data);
    default:
      return data;
  }
};

const formatAnalysisResponse = (data) => {
  if (!data.success) {
    return `Analysis failed: ${data.error || 'Unknown error'}`;
  }

  const { symbol, analysis_results, total_articles } = data;
  let response = `📊 **Analysis Results for ${symbol}**\n\n`;

  response += `📰 Analyzed ${total_articles} news articles\n\n`;

  if (analysis_results?.finbert_sentiment) {
    const sentiment = analysis_results.finbert_sentiment;
    const score = sentiment.metadata?.sentiment_score || 0;
    const label = sentiment.metadata?.sentiment_label || 'neutral';
    const confidence = sentiment.confidence || 0;

    response += `💭 **Sentiment Analysis:**\n`;
    response += `- Label: ${label.toUpperCase()}\n`;
    response += `- Score: ${score.toFixed(3)}\n`;
    response += `- Confidence: ${(confidence * 100).toFixed(1)}%\n`;
  }

  return response;
};

const formatStocksResponse = (data) => {
  if (!data.success) {
    return `Stock search failed: ${data.error || 'Unknown error'}`;
  }

  const stocks = data.stocks || data.results || [];
  if (stocks.length === 0) {
    return 'No stocks found matching your criteria.';
  }

  let response = `📈 **Found ${stocks.length} stocks:**\n\n`;

  stocks.slice(0, 10).forEach((stock, index) => {
    response += `${index + 1}. **${stock.symbol}** - ${stock.name}\n`;
    if (stock.price) response += `   💰 $${stock.price.toFixed(2)}`;
    if (stock.change_percent) {
      const changeIcon = stock.change_percent >= 0 ? '📈' : '📉';
      response += ` ${changeIcon} ${stock.change_percent >= 0 ? '+' : ''}${stock.change_percent.toFixed(2)}%`;
    }
    if (stock.sector) response += `\n   🏢 ${stock.sector}`;
    response += '\n\n';
  });

  return response;
};

const formatSignalsResponse = (data) => {
  if (!data.success) {
    return `Signal generation failed: ${data.error || 'Unknown error'}`;
  }

  const signals = data.signals || [];
  if (signals.length === 0) {
    return 'No trading signals generated.';
  }

  let response = `🎯 **Trading Signals for ${data.symbol}:**\n\n`;

  signals.forEach((signal, index) => {
    const signalIcon = signal.signal_type.includes('BUY') ? '🟢' :
                       signal.signal_type.includes('SELL') ? '🔴' : '🟡';

    response += `${index + 1}. ${signalIcon} **${signal.signal_type}**\n`;
    response += `   📊 Confidence: ${(signal.confidence * 100).toFixed(1)}%\n`;
    response += `   💹 Expected Return: ${(signal.expected_return * 100).toFixed(2)}%\n`;
    response += `   ⚠️ Risk Score: ${(signal.risk_score * 100).toFixed(1)}%\n`;
    if (signal.rationale) response += `   💡 ${signal.rationale}\n`;
    response += '\n';
  });

  return response;
};

const formatMarketDataResponse = (data) => {
  if (!data.success) {
    return `Market data retrieval failed: ${data.error || 'Unknown error'}`;
  }

  const { symbol, data: marketData } = data;
  let response = `📊 **Market Data for ${symbol}:**\n\n`;

  if (marketData.price) response += `💰 Price: $${marketData.price.toFixed(2)}\n`;
  if (marketData.change_percent !== undefined) {
    const changeIcon = marketData.change_percent >= 0 ? '📈' : '📉';
    response += `${changeIcon} Change: ${marketData.change_percent >= 0 ? '+' : ''}${marketData.change_percent.toFixed(2)}%\n`;
  }
  if (marketData.volume) response += `📊 Volume: ${formatLargeNumber(marketData.volume)}\n`;
  if (marketData.market_cap) response += `🏢 Market Cap: $${formatLargeNumber(marketData.market_cap)}\n`;

  return response;
};

// Helper function to format large numbers
const formatLargeNumber = (num) => {
  if (num >= 1e12) return (num / 1e12).toFixed(1) + 'T';
  if (num >= 1e9) return (num / 1e9).toFixed(1) + 'B';
  if (num >= 1e6) return (num / 1e6).toFixed(1) + 'M';
  if (num >= 1e3) return (num / 1e3).toFixed(1) + 'K';
  return num.toString();
};

// Suggested prompts for users
export const SUGGESTED_PROMPTS = [
  "analyze AAPL news sentiment",
  "find trending technology stocks",
  "search for Tesla",
  "screen healthcare stocks",
  "comprehensive analysis of MSFT",
  "get market data for NVDA",
  "find stocks with high volume"
];

export default {
  MESSAGE_TYPES,
  RESPONSE_TYPES,
  createMessage,
  processCommand,
  extractSymbols,
  extractSearchQuery,
  extractScreeningCriteria,
  formatResponse,
  SUGGESTED_PROMPTS
};