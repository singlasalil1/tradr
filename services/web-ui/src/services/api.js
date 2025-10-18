import axios from 'axios';

// Service endpoints - Updated to match microservices architecture
const SERVICES = {
  AUTH: 'http://localhost:8005',
  MARKET_DATA: 'http://localhost:8002',
  ORDER_MANAGEMENT: 'http://localhost:8006',
  RISK_MANAGEMENT: 'http://localhost:8007',
  BACKTEST: 'http://localhost:8008',
  NOTIFICATION: 'http://localhost:8009',
  CONFIG: 'http://localhost:8010',
  NEWS_ANALYSIS: 'http://localhost:8001',
  STRATEGY: 'http://localhost:5002',
  API_GATEWAY: 'http://localhost:8000',  // Optional: if nginx gateway is running

  // Legacy aliases for backward compatibility
  MCP_SERVER: 'http://localhost:8000',
  AI_ANALYZER: 'http://localhost:8001',
  STOCK_DISCOVERY: 'http://localhost:8002',
  HFT_BOT: 'http://localhost:8003'
};

// Create axios instances for each service
const mcpApi = axios.create({
  baseURL: SERVICES.MCP_SERVER,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

const aiApi = axios.create({
  baseURL: SERVICES.AI_ANALYZER,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

const stockApi = axios.create({
  baseURL: SERVICES.STOCK_DISCOVERY,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

const hftApi = axios.create({
  baseURL: SERVICES.HFT_BOT,
  timeout: 60000, // Longer timeout for backtest
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add response interceptors for error handling
const handleApiError = (error) => {
  if (error.response) {
    // Server responded with error status
    console.error('API Error:', error.response.data);
    throw new Error(error.response.data.detail || error.response.data.error || 'API Error');
  } else if (error.request) {
    // Request was made but no response received
    console.error('Network Error:', error.message);
    throw new Error('Network error - service may be unavailable');
  } else {
    // Something else happened
    console.error('Request Error:', error.message);
    throw new Error(error.message);
  }
};

mcpApi.interceptors.response.use(response => response, handleApiError);
aiApi.interceptors.response.use(response => response, handleApiError);
stockApi.interceptors.response.use(response => response, handleApiError);
hftApi.interceptors.response.use(response => response, handleApiError);

// Create axios instances for new microservices
const authApi = axios.create({
  baseURL: SERVICES.AUTH,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

const marketDataApi = axios.create({
  baseURL: SERVICES.MARKET_DATA,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

const orderApi = axios.create({
  baseURL: SERVICES.ORDER_MANAGEMENT,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

const riskApi = axios.create({
  baseURL: SERVICES.RISK_MANAGEMENT,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

const backtestApi = axios.create({
  baseURL: SERVICES.BACKTEST,
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
});

const notificationApi = axios.create({
  baseURL: SERVICES.NOTIFICATION,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

const configApi = axios.create({
  baseURL: SERVICES.CONFIG,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

const newsApi = axios.create({
  baseURL: SERVICES.NEWS_ANALYSIS,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

const strategyApi = axios.create({
  baseURL: SERVICES.STRATEGY,
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
});

// Add interceptors for new services
authApi.interceptors.response.use(response => response, handleApiError);
marketDataApi.interceptors.response.use(response => response, handleApiError);
orderApi.interceptors.response.use(response => response, handleApiError);
riskApi.interceptors.response.use(response => response, handleApiError);
backtestApi.interceptors.response.use(response => response, handleApiError);
notificationApi.interceptors.response.use(response => response, handleApiError);
configApi.interceptors.response.use(response => response, handleApiError);
newsApi.interceptors.response.use(response => response, handleApiError);
strategyApi.interceptors.response.use(response => response, handleApiError);

// MCP Server API functions
export const mcpService = {
  // Health and status
  async getHealth() {
    const response = await mcpApi.get('/health');
    return response.data;
  },

  async getStatus() {
    const response = await mcpApi.get('/status');
    return response.data;
  },

  // Initialize all services
  async initializeServices() {
    const response = await mcpApi.post('/initialize-services');
    return response.data;
  },

  // Natural language processing
  async processNLP(prompt, context = {}) {
    const response = await mcpApi.post('/nlp', {
      prompt,
      context
    });
    return response.data;
  },

  // Comprehensive analysis
  async comprehensiveAnalysis(symbol, includeNews = true, includeScreening = false, screeningCriteria = null) {
    const response = await mcpApi.post('/comprehensive-analysis', {
      symbol,
      include_news: includeNews,
      include_screening: includeScreening,
      screening_criteria: screeningCriteria
    });
    return response.data;
  }
};

// AI Analyzer API functions
export const aiService = {
  async getStatus() {
    const response = await aiApi.get('/status');
    return response.data;
  },

  async initialize() {
    const response = await aiApi.post('/initialize');
    return response.data;
  },

  async analyzeNews(symbol, limit = 10) {
    const response = await aiApi.post('/analyze', {
      symbol,
      limit
    });
    return response.data;
  },

  async analyzeSelectedArticles(symbol, selectedArticles) {
    const response = await aiApi.post('/analyze-selected', {
      symbol,
      selected_articles: selectedArticles
    });
    return response.data;
  },

  async generateSignals(symbol, analysisResults) {
    const response = await aiApi.post('/generate-signals', {
      symbol,
      analysis_results: analysisResults
    });
    return response.data;
  },

  async generateHFTConfig(symbol, analysisResults, signals, exchange = 'NSE') {
    const response = await aiApi.post('/generate-hft-config', {
      symbol,
      analysis_results: analysisResults,
      signals,
      exchange
    });
    return response.data;
  },

  async runBacktest(backtestParams) {
    const response = await aiApi.post('/backtest', backtestParams);
    return response.data;
  }
};

// HFT Bot API functions
export const hftService = {
  async getStatus() {
    const response = await hftApi.get('/status');
    return response.data;
  },

  async getHealth() {
    const response = await hftApi.get('/health');
    return response.data;
  },

  async runBacktest(backtestParams) {
    const response = await hftApi.post('/backtest', backtestParams);
    return response.data;
  }
};

// Market Data Service API functions (Updated to use microservices)
export const stockService = {
  async getStatus() {
    const response = await marketDataApi.get('/health');
    return response.data;
  },

  async initialize() {
    // Market data service doesn't require initialization
    return { success: true, message: 'Market data service ready' };
  },

  async searchStocks(query, limit = 10) {
    const response = await marketDataApi.post('/search', {
      query,
      limit
    });
    return response.data;
  },

  async getTrendingStocks(limit = 25, minVolume = 1000000, minChangePercent = 2.0) {
    const response = await marketDataApi.get('/trending', {
      params: {
        limit,
        min_volume: minVolume,
        min_change_percent: minChangePercent
      }
    });
    return response.data;
  },

  async screenStocks(criteria) {
    const response = await marketDataApi.post('/screen', criteria);
    return response.data;
  },

  async getMarketData(symbol) {
    const response = await marketDataApi.get(`/market-data/${symbol}`);
    return response.data;
  },

  async getInstrumentDetails(symbol) {
    const response = await marketDataApi.get(`/instrument/${symbol}`);
    return response.data;
  }
};

// Utility functions
export const apiUtils = {
  // Check if all services are healthy
  async checkServicesHealth() {
    try {
      const services = [
        { name: 'config', api: configApi },
        { name: 'auth', api: authApi },
        { name: 'marketData', api: marketDataApi },
        { name: 'orderManagement', api: orderApi },
        { name: 'riskManagement', api: riskApi },
        { name: 'backtest', api: backtestApi },
        { name: 'notification', api: notificationApi },
        { name: 'newsAnalysis', api: newsApi },
        { name: 'strategy', api: strategyApi }
      ];

      const results = {};
      let healthyCount = 0;

      for (const service of services) {
        try {
          await service.api.get('/health', { timeout: 3000 });
          results[service.name] = true;
          healthyCount++;
        } catch (error) {
          results[service.name] = false;
        }
      }

      return {
        ...results,
        allHealthy: healthyCount === services.length,
        healthyCount,
        totalCount: services.length
      };
    } catch (error) {
      console.error('Health check failed:', error);
      return {
        allHealthy: false,
        healthyCount: 0,
        totalCount: 9,
        error: error.message
      };
    }
  },

  // Initialize all services
  async initializeAllServices() {
    try {
      console.log('Initializing all microservices...');
      const results = {};

      // Initialize each microservice
      const services = [
        { name: 'config', api: configApi, endpoint: '/health' },
        { name: 'auth', api: authApi, endpoint: '/health' },
        { name: 'marketData', api: marketDataApi, endpoint: '/health' },
        { name: 'orderManagement', api: orderApi, endpoint: '/health' },
        { name: 'riskManagement', api: riskApi, endpoint: '/health' },
        { name: 'backtest', api: backtestApi, endpoint: '/health' },
        { name: 'notification', api: notificationApi, endpoint: '/health' },
        { name: 'newsAnalysis', api: newsApi, endpoint: '/health' },
        { name: 'strategy', api: strategyApi, endpoint: '/health' }
      ];

      for (const service of services) {
        try {
          const response = await service.api.get(service.endpoint);
          results[service.name] = {
            status: 'healthy',
            data: response.data
          };
          console.log(`✓ ${service.name} initialized`);
        } catch (error) {
          results[service.name] = {
            status: 'error',
            error: error.message
          };
          console.warn(`⚠ ${service.name} failed to initialize:`, error.message);
        }
      }

      const healthyCount = Object.values(results).filter(r => r.status === 'healthy').length;
      console.log(`Initialized ${healthyCount}/${services.length} services`);

      return {
        success: healthyCount > 0,
        services: results,
        healthyCount,
        totalCount: services.length
      };
    } catch (error) {
      console.error('Service initialization failed:', error);
      throw error;
    }
  },

  // Parse common stock symbols from text
  parseSymbolFromText(text) {
    const words = text.toUpperCase().split(/\s+/);
    const commonSymbols = ['AAPL', 'TSLA', 'GOOGL', 'MSFT', 'AMZN', 'NVDA', 'META', 'NFLX'];

    for (const word of words) {
      if (commonSymbols.includes(word) || (word.length <= 5 && /^[A-Z]+$/.test(word))) {
        return word;
      }
    }
    return null;
  },

  // Format large numbers
  formatNumber(num) {
    if (num >= 1e12) {
      return (num / 1e12).toFixed(1) + 'T';
    } else if (num >= 1e9) {
      return (num / 1e9).toFixed(1) + 'B';
    } else if (num >= 1e6) {
      return (num / 1e6).toFixed(1) + 'M';
    } else if (num >= 1e3) {
      return (num / 1e3).toFixed(1) + 'K';
    }
    return num.toString();
  },

  // Format percentage
  formatPercent(num) {
    return `${num >= 0 ? '+' : ''}${num.toFixed(2)}%`;
  },

  // Legacy method for backwards compatibility
  async sendNLPPrompt(prompt, context = {}) {
    return mcpService.processNLP(prompt, context);
  }
};

export default {
  mcpService,
  aiService,
  hftService,
  stockService,
  apiUtils,
  SERVICES
};