import { mcpService, aiService, stockService } from '../services/api';
import { processCommand, formatResponse, RESPONSE_TYPES } from '../utils/chatHelpers';

class MessageHandler {
  constructor() {
    this.commandHistory = [];
  }

  async handleMessage(message) {
    try {
      // Process the command to understand intent
      const command = processCommand(message);
      this.commandHistory.push({ message, command, timestamp: new Date() });

      // Route to appropriate handler based on command type
      switch (command.type) {
        case 'analyze':
          return await this.handleAnalyzeCommand(command);
        case 'search':
          return await this.handleSearchCommand(command);
        case 'trending':
          return await this.handleTrendingCommand(command);
        case 'screen':
          return await this.handleScreenCommand(command);
        case 'comprehensive':
          return await this.handleComprehensiveCommand(command);
        case 'nlp':
        default:
          return await this.handleNLPCommand(command);
      }
    } catch (error) {
      console.error('Message handling error:', error);
      return {
        content: `❌ Error: ${error.message}`,
        responseType: RESPONSE_TYPES.ERROR,
        data: null
      };
    }
  }

  async handleAnalyzeCommand(command) {
    const { symbols } = command;

    if (!symbols || symbols.length === 0) {
      return {
        content: "Please specify a stock symbol to analyze (e.g., 'analyze AAPL')",
        responseType: RESPONSE_TYPES.TEXT,
        data: null
      };
    }

    const symbol = symbols[0];

    try {
      // Use AI service directly for news analysis
      const analysisResult = await aiService.analyzeNews(symbol, 10);

      if (!analysisResult.success) {
        throw new Error(analysisResult.error || 'Analysis failed');
      }

      // Generate signals if analysis was successful
      let signals = null;
      if (analysisResult.analysis_results) {
        try {
          const signalResult = await aiService.generateSignals(symbol, analysisResult.analysis_results);
          if (signalResult.success) {
            signals = signalResult.signals;
          }
        } catch (error) {
          console.warn('Signal generation failed:', error);
        }
      }

      const content = formatResponse(analysisResult, RESPONSE_TYPES.ANALYSIS);

      return {
        content,
        responseType: RESPONSE_TYPES.ANALYSIS,
        data: {
          ...analysisResult,
          signals
        }
      };
    } catch (error) {
      throw new Error(`Failed to analyze ${symbol}: ${error.message}`);
    }
  }

  async handleSearchCommand(command) {
    const { query } = command;

    if (!query) {
      return {
        content: "Please specify what you want to search for (e.g., 'search for Apple')",
        responseType: RESPONSE_TYPES.TEXT,
        data: null
      };
    }

    try {
      const searchResult = await stockService.searchStocks(query, 10);

      if (!searchResult.success) {
        throw new Error(searchResult.error || 'Search failed');
      }

      const content = formatResponse(searchResult, RESPONSE_TYPES.STOCKS);

      return {
        content,
        responseType: RESPONSE_TYPES.STOCKS,
        data: searchResult
      };
    } catch (error) {
      throw new Error(`Search failed: ${error.message}`);
    }
  }

  async handleTrendingCommand(command) {
    try {
      const trendingResult = await stockService.getTrendingStocks(20, 1000000, 2.0);

      if (!trendingResult.success) {
        throw new Error(trendingResult.error || 'Failed to get trending stocks');
      }

      const content = formatResponse(trendingResult, RESPONSE_TYPES.STOCKS);

      return {
        content,
        responseType: RESPONSE_TYPES.STOCKS,
        data: trendingResult
      };
    } catch (error) {
      throw new Error(`Failed to get trending stocks: ${error.message}`);
    }
  }

  async handleScreenCommand(command) {
    const { criteria } = command;

    try {
      const screenResult = await stockService.screenStocks(criteria);

      if (!screenResult.success) {
        throw new Error(screenResult.error || 'Screening failed');
      }

      const content = formatResponse(screenResult, RESPONSE_TYPES.STOCKS);

      return {
        content,
        responseType: RESPONSE_TYPES.STOCKS,
        data: screenResult
      };
    } catch (error) {
      throw new Error(`Stock screening failed: ${error.message}`);
    }
  }

  async handleComprehensiveCommand(command) {
    const { symbols } = command;

    if (!symbols || symbols.length === 0) {
      return {
        content: "Please specify a stock symbol for comprehensive analysis (e.g., 'comprehensive analysis of AAPL')",
        responseType: RESPONSE_TYPES.TEXT,
        data: null
      };
    }

    const symbol = symbols[0];

    try {
      const result = await mcpService.comprehensiveAnalysis(symbol, true, true);

      if (!result.success) {
        throw new Error(result.error || 'Comprehensive analysis failed');
      }

      let content = `🔍 **Comprehensive Analysis for ${symbol}**\n\n`;

      // Market data
      if (result.market_data) {
        content += `💰 **Current Price:** $${result.market_data.price?.toFixed(2) || 'N/A'}\n`;
        if (result.market_data.change_percent !== undefined) {
          const changeIcon = result.market_data.change_percent >= 0 ? '📈' : '📉';
          content += `${changeIcon} **Change:** ${result.market_data.change_percent >= 0 ? '+' : ''}${result.market_data.change_percent.toFixed(2)}%\n`;
        }
        content += '\n';
      }

      // News analysis
      if (result.analysis?.news_analysis?.success) {
        const newsData = result.analysis.news_analysis;
        content += `📰 **News Analysis:** ${newsData.total_articles} articles analyzed\n`;

        if (newsData.analysis_results?.finbert_sentiment) {
          const sentiment = newsData.analysis_results.finbert_sentiment;
          const score = sentiment.metadata?.sentiment_score || 0;
          const label = sentiment.metadata?.sentiment_label || 'neutral';
          content += `💭 **Sentiment:** ${label.toUpperCase()} (${score.toFixed(3)})\n`;
        }
        content += '\n';
      }

      // Trading signals
      if (result.signals && result.signals.length > 0) {
        content += `🎯 **Trading Signals:**\n`;
        result.signals.forEach((signal, index) => {
          const icon = signal.signal_type.includes('BUY') ? '🟢' : signal.signal_type.includes('SELL') ? '🔴' : '🟡';
          content += `${index + 1}. ${icon} ${signal.signal_type} (${(signal.confidence * 100).toFixed(1)}% confidence)\n`;
        });
        content += '\n';
      }

      // Similar stocks
      if (result.similar_stocks && result.similar_stocks.length > 0) {
        content += `🔗 **Similar Stocks:** ${result.similar_stocks.slice(0, 5).map(s => s.symbol).join(', ')}\n`;
      }

      return {
        content,
        responseType: RESPONSE_TYPES.ANALYSIS,
        data: result
      };
    } catch (error) {
      throw new Error(`Comprehensive analysis failed: ${error.message}`);
    }
  }

  async handleNLPCommand(command) {
    try {
      const nlpResult = await mcpService.processNLP(command.originalMessage);

      if (!nlpResult.success) {
        throw new Error(nlpResult.error || 'Failed to process your request');
      }

      let content = "✨ **AI Response:**\n\n";

      if (nlpResult.commands_executed > 0) {
        content += `Executed ${nlpResult.commands_executed} command(s)\n\n`;

        // Process results from different commands
        const results = nlpResult.results || {};

        for (const [key, result] of Object.entries(results)) {
          if (key.startsWith('analysis_') && result.success) {
            content += formatResponse(result, RESPONSE_TYPES.ANALYSIS) + '\n\n';
          } else if (key.startsWith('search_') && result.success) {
            content += formatResponse(result, RESPONSE_TYPES.STOCKS) + '\n\n';
          } else if (key.startsWith('trending_') && result.success) {
            content += formatResponse(result, RESPONSE_TYPES.STOCKS) + '\n\n';
          } else if (key.startsWith('screening_') && result.success) {
            content += formatResponse(result, RESPONSE_TYPES.STOCKS) + '\n\n';
          } else if (key.startsWith('error_')) {
            content += `❌ Error: ${result.error}\n\n`;
          }
        }
      } else {
        content += nlpResult.error || "I couldn't understand your request. Try being more specific about what you want to do.";

        if (nlpResult.suggestions) {
          content += "\n\n**Suggestions:**\n";
          nlpResult.suggestions.forEach(suggestion => {
            content += `• ${suggestion}\n`;
          });
        }
      }

      return {
        content,
        responseType: RESPONSE_TYPES.TEXT,
        data: nlpResult
      };
    } catch (error) {
      throw new Error(`NLP processing failed: ${error.message}`);
    }
  }

  getCommandHistory() {
    return this.commandHistory;
  }

  clearHistory() {
    this.commandHistory = [];
  }
}

export default MessageHandler;