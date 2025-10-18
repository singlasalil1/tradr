"""
Clean API Server for AI Analyzer Bot
Provides REST endpoints for news analysis and sentiment analysis
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import logging
from datetime import datetime
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.analyzer import NewsAnalyzer
from src.news_sources.factory import NewsSourceFactory
from src.analysis.finbert_sentiment import FinBERTSentimentModule
from src.strategies.hft_config_generator import HFTConfigGenerator
from src.interfaces.base_types import TradingSignal, SignalType, TimeHorizon, NewsArticle

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Analyzer Bot API",
    description="News sentiment analysis and trading signal generation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
analyzer_instance: Optional[NewsAnalyzer] = None
config_generator = HFTConfigGenerator()

# Pydantic models for request/response
class AnalysisRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol to analyze")
    limit: int = Field(default=10, description="Number of articles to fetch")

class SelectedArticlesRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    selected_articles: List[Dict[str, Any]] = Field(..., description="Selected articles data")

class SignalGenerationRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    analysis_results: Dict[str, Any] = Field(..., description="Analysis results")

class HFTConfigRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    analysis_results: Dict[str, Any] = Field(..., description="Analysis results")
    signals: List[Dict[str, Any]] = Field(..., description="Trading signals")
    exchange: str = Field(default="NSE", description="Exchange name")

class AnalysisResponse(BaseModel):
    success: bool
    symbol: str
    total_articles: int
    analysis_results: Dict[str, Any]
    all_articles: List[Dict[str, Any]]
    timestamp: str

class SignalResponse(BaseModel):
    success: bool
    symbol: str
    signals: List[Dict[str, Any]]
    total_signals: int

class HFTConfigResponse(BaseModel):
    success: bool
    config: Dict[str, Any]

class BacktestRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol to backtest")
    strategy_type: str = Field(..., description="Strategy type (ema_crossover, rsi_reversal, macd_momentum)")
    timeframe: str = Field(..., description="Timeframe (5m, 15m, 1h, 1d)")
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")
    initial_capital: float = Field(default=10000.0, description="Initial capital")
    commission: float = Field(default=0.001, description="Commission percentage")
    strategy_params: Optional[Dict[str, Any]] = Field(default=None, description="Strategy parameters")

class BacktestResponse(BaseModel):
    success: bool
    symbol: str
    strategy_type: str
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    profit_factor: float
    avg_win: float
    avg_loss: float
    final_value: float
    trades: List[Dict[str, Any]]
    equity_curve: List[Dict[str, Any]]
    timestamp: str

class BatchBacktestRequest(BaseModel):
    symbols: List[str] = Field(..., description="List of stock symbols to backtest")
    strategies: List[str] = Field(..., description="List of strategy types")
    timeframe: str = Field(default="1d", description="Timeframe (5m, 15m, 1h, 1d)")
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")
    initial_capital: float = Field(default=10000.0, description="Initial capital")
    commission: float = Field(default=0.001, description="Commission percentage")

class BatchBacktestResult(BaseModel):
    symbol: str
    strategy_type: str
    total_trades: int
    total_return: float
    sharpe_ratio: float
    win_rate: float
    max_drawdown: float
    profit_factor: float
    final_value: float
    status: str  # "success" or "error"
    error_message: Optional[str] = None

class BatchBacktestResponse(BaseModel):
    success: bool
    total_combinations: int
    completed: int
    results: List[BatchBacktestResult]
    timestamp: str

class StatusResponse(BaseModel):
    initialized: bool
    status: str
    available_sources: List[str]
    available_modules: List[str]
    performance: Optional[Dict[str, Any]] = None

# API Endpoints

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get analyzer system status"""
    global analyzer_instance

    try:
        if not analyzer_instance:
            return StatusResponse(
                initialized=False,
                status="Not initialized",
                available_sources=[],
                available_modules=[]
            )

        status = analyzer_instance.get_system_status()
        performance = analyzer_instance.get_performance_metrics()

        return StatusResponse(
            initialized=True,
            status=status['status'],
            available_sources=status['news_sources']['names'],
            available_modules=status['analysis_modules']['names'],
            performance=performance
        )

    except Exception as e:
        logger.error(f"Error getting analyzer status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/initialize")
async def initialize_analyzer():
    """Initialize the news analyzer with FinBERT"""
    global analyzer_instance

    try:
        # Create analyzer without LLM provider (FinBERT is local)
        analyzer_instance = NewsAnalyzer(llm_provider=None)

        # Add real news sources
        sources_added = 0

        # Add Yahoo Finance source
        try:
            yahoo_source = NewsSourceFactory.create_source('yahoo')
            analyzer_instance.add_news_source('yahoo', yahoo_source)
            sources_added += 1
            logger.info("Yahoo Finance source added successfully")
        except Exception as e:
            logger.warning(f"Could not add Yahoo source: {e}")

        # Add Google News source
        try:
            google_source = NewsSourceFactory.create_source('google')
            analyzer_instance.add_news_source('google', google_source)
            sources_added += 1
            logger.info("Google News source added successfully")
        except Exception as e:
            logger.warning(f"Could not add Google News source: {e}")

        if sources_added == 0:
            logger.error("No news sources could be added")
            raise HTTPException(
                status_code=500,
                detail="Failed to add any real news sources. Check dependencies."
            )

        # Add FinBERT analysis module
        try:
            finbert_module = FinBERTSentimentModule()
            analyzer_instance.add_analysis_module(finbert_module)
            logger.info("FinBERT sentiment module added successfully")
        except Exception as e:
            logger.error(f"Could not add FinBERT module: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to initialize FinBERT: {str(e)}"
            )

        status = analyzer_instance.get_system_status()

        return {
            "success": True,
            "message": f"Analyzer initialized successfully with FinBERT and {sources_added} real news source(s)",
            "status": status,
            "sources_added": sources_added
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error initializing analyzer: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_news(request: AnalysisRequest):
    """Run news analysis for a given symbol"""
    global analyzer_instance

    try:
        if not analyzer_instance:
            raise HTTPException(status_code=400, detail="Analyzer not initialized")

        symbol = request.symbol.strip().upper()
        limit = request.limit

        if not symbol:
            raise HTTPException(status_code=400, detail="Symbol is required")

        # Fetch news
        logger.info(f"Fetching news for {symbol}")
        news_results = analyzer_instance.fetch_news(symbol, limit=limit)

        # Combine articles from all sources
        all_articles = []
        for articles in news_results.values():
            all_articles.extend(articles)

        if not all_articles:
            raise HTTPException(
                status_code=404,
                detail=f"No news articles found for {symbol}"
            )

        # Perform analysis on all articles
        logger.info(f"Analyzing {len(all_articles)} articles for {symbol}")
        analysis_results = analyzer_instance.analyze_news(symbol, all_articles)

        # Convert results to JSON-serializable format
        serialized_results = {}
        for module_name, result in analysis_results.items():
            serialized_results[module_name] = result.to_dict()

        # Analyze each article individually for sentiment scores
        logger.info(f"Getting individual sentiment scores for {len(all_articles)} articles")
        serialized_articles = []
        for idx, article in enumerate(all_articles):
            article_dict = article.to_dict()
            article_dict['id'] = idx  # Add unique ID for selection

            # Analyze this single article for sentiment
            try:
                single_article_results = analyzer_instance.analyze_news(symbol, [article])
                if 'finbert_sentiment' in single_article_results:
                    sentiment_result = single_article_results['finbert_sentiment']
                    article_dict['sentiment'] = {
                        'score': sentiment_result.sentiment_score,
                        'label': sentiment_result.sentiment_label,
                        'confidence': sentiment_result.confidence
                    }
                else:
                    article_dict['sentiment'] = {
                        'score': 0.0,
                        'label': 'neutral',
                        'confidence': 0.0
                    }
            except Exception as e:
                logger.warning(f"Failed to get sentiment for article {idx}: {e}")
                article_dict['sentiment'] = {
                    'score': 0.0,
                    'label': 'neutral',
                    'confidence': 0.0
                }

            serialized_articles.append(article_dict)

        return AnalysisResponse(
            success=True,
            symbol=symbol,
            total_articles=len(all_articles),
            analysis_results=serialized_results,
            all_articles=serialized_articles,
            timestamp=datetime.now().isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing news: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-selected")
async def analyze_selected_articles(request: SelectedArticlesRequest):
    """Analyze only selected articles for signal generation"""
    global analyzer_instance

    try:
        if not analyzer_instance:
            raise HTTPException(status_code=400, detail="Analyzer not initialized")

        symbol = request.symbol.strip().upper()
        selected_articles = request.selected_articles

        if not symbol:
            raise HTTPException(status_code=400, detail="Symbol is required")

        if not selected_articles:
            raise HTTPException(status_code=400, detail="No articles selected")

        # Convert selected articles back to NewsArticle objects
        articles_to_analyze = []
        for article_data in selected_articles:
            try:
                article = NewsArticle(
                    title=article_data['title'],
                    content=article_data['content'],
                    url=article_data['url'],
                    published_date=datetime.fromisoformat(article_data['published_date'].replace('Z', '+00:00')),
                    source=article_data['source'],
                    metadata=article_data.get('metadata', {})
                )
                articles_to_analyze.append(article)
            except Exception as e:
                logger.warning(f"Skipping invalid article data: {e}")
                continue

        if not articles_to_analyze:
            raise HTTPException(status_code=400, detail="No valid articles to analyze")

        # Perform analysis on selected articles
        logger.info(f"Analyzing {len(articles_to_analyze)} selected articles for {symbol}")
        analysis_results = analyzer_instance.analyze_news(symbol, articles_to_analyze)

        # Convert results to JSON-serializable format
        serialized_results = {}
        for module_name, result in analysis_results.items():
            serialized_results[module_name] = result.to_dict()

        return {
            "success": True,
            "symbol": symbol,
            "total_articles": len(articles_to_analyze),
            "analysis_results": serialized_results,
            "timestamp": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing selected articles: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-signals", response_model=SignalResponse)
async def generate_signals(request: SignalGenerationRequest):
    """Generate trading signals from analysis results"""
    try:
        symbol = request.symbol.strip().upper()
        analysis_results = request.analysis_results

        if not symbol or not analysis_results:
            raise HTTPException(
                status_code=400,
                detail="Symbol and analysis results are required"
            )

        # Simple signal generation logic based on FinBERT sentiment
        signals = []

        if 'finbert_sentiment' in analysis_results:
            sentiment_data = analysis_results['finbert_sentiment']
            sentiment_score = sentiment_data.get('metadata', {}).get('sentiment_score', 0)
            confidence = sentiment_data.get('confidence', 0.5)

            # Generate signals based on sentiment
            if sentiment_score > 0.3:
                signal_type = SignalType.STRONG_BUY if sentiment_score > 0.6 else SignalType.BUY
                expected_return = min(0.05, sentiment_score * 0.08)
                risk_score = max(0.2, (1 - confidence) * 0.8)
            elif sentiment_score < -0.3:
                signal_type = SignalType.STRONG_SELL if sentiment_score < -0.6 else SignalType.SELL
                expected_return = max(-0.05, sentiment_score * 0.08)
                risk_score = max(0.2, (1 - confidence) * 0.8)
            else:
                signal_type = SignalType.HOLD
                expected_return = 0.005
                risk_score = 0.3

            signal = TradingSignal(
                symbol=symbol,
                signal_type=signal_type,
                confidence=confidence,
                time_horizon=TimeHorizon.SHORT_TERM,
                expected_return=expected_return,
                risk_score=risk_score,
                rationale=f"Based on sentiment analysis (score: {sentiment_score:.2f})"
            )
            signals.append(signal)

        # Convert signals to JSON-serializable format
        serialized_signals = [signal.to_dict() for signal in signals]

        return SignalResponse(
            success=True,
            symbol=symbol,
            signals=serialized_signals,
            total_signals=len(signals)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-hft-config", response_model=HFTConfigResponse)
async def generate_hft_config(request: HFTConfigRequest):
    """Generate HFT strategy configuration"""
    try:
        symbol = request.symbol.strip().upper()
        analysis_results_data = request.analysis_results
        signals_data = request.signals
        exchange = request.exchange

        if not symbol:
            raise HTTPException(status_code=400, detail="Symbol is required")

        # Reconstruct analysis results (simplified for demo)
        from src.interfaces.base_types import SentimentResult
        analysis_results = {}

        if 'finbert_sentiment' in analysis_results_data:
            sentiment_data = analysis_results_data['finbert_sentiment']
            metadata = sentiment_data.get('metadata', {})

            analysis_results['finbert_sentiment'] = SentimentResult(
                module_name='finbert_sentiment',
                timestamp=datetime.now(),
                confidence=sentiment_data.get('confidence', 0.5),
                processing_time_ms=sentiment_data.get('processing_time_ms', 100.0),
                sentiment_score=metadata.get('sentiment_score', 0.0),
                sentiment_label=metadata.get('sentiment_label', 'neutral')
            )

        # Reconstruct trading signals
        trading_signals = []
        for signal_data in signals_data:
            signal = TradingSignal(
                symbol=signal_data['symbol'],
                signal_type=SignalType(signal_data['signal_type']),
                confidence=signal_data['confidence'],
                time_horizon=TimeHorizon(signal_data['time_horizon']),
                expected_return=signal_data['expected_return'],
                risk_score=signal_data['risk_score'],
                rationale=signal_data.get('rationale', '')
            )
            trading_signals.append(signal)

        # Generate HFT configuration
        hft_config = config_generator.generate_config(
            symbol=symbol,
            analysis_results=analysis_results,
            trading_signals=trading_signals,
            exchange=exchange
        )

        # Generate YAML
        yaml_config = hft_config.to_yaml()

        # Save to HFT bot config directory
        output_path = Path(__file__).parent.parent / "hftbot" / "config" / f"ai_generated_{symbol.lower()}_strategy.yaml"
        with open(output_path, 'w') as f:
            f.write(yaml_config)

        return HFTConfigResponse(
            success=True,
            config={
                "name": hft_config.name,
                "yaml": yaml_config,
                "file_path": str(output_path),
                "metadata": hft_config.metadata
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating HFT config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/backtest", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """Run backtest for a strategy on historical data"""
    try:
        import yfinance as yf
        import pandas as pd
        import numpy as np
        from datetime import datetime as dt

        symbol = request.symbol.strip().upper()
        strategy_type = request.strategy_type

        logger.info(f"Running backtest for {symbol} with {strategy_type} strategy")

        # Fetch historical data
        ticker = yf.Ticker(symbol)
        interval_map = {
            '5m': '5m',
            '15m': '15m',
            '1h': '1h',
            '1d': '1d'
        }
        interval = interval_map.get(request.timeframe, '1h')

        # Download data
        df = ticker.history(start=request.start_date, end=request.end_date, interval=interval)

        if df.empty:
            raise HTTPException(status_code=404, detail=f"No historical data found for {symbol}")

        logger.info(f"Downloaded {len(df)} candles for {symbol}")

        # Calculate indicators based on strategy type
        if strategy_type == 'ema_crossover':
            df['EMA_fast'] = df['Close'].ewm(span=9, adjust=False).mean()
            df['EMA_slow'] = df['Close'].ewm(span=21, adjust=False).mean()
            df['Signal'] = 0
            df.loc[df['EMA_fast'] > df['EMA_slow'], 'Signal'] = 1  # Buy
            df.loc[df['EMA_fast'] < df['EMA_slow'], 'Signal'] = -1  # Sell

        elif strategy_type == 'rsi_reversal':
            # Calculate RSI
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))
            df['Signal'] = 0
            df.loc[df['RSI'] < 30, 'Signal'] = 1  # Oversold - Buy
            df.loc[df['RSI'] > 70, 'Signal'] = -1  # Overbought - Sell

        elif strategy_type == 'macd_momentum':
            # Calculate MACD
            ema_12 = df['Close'].ewm(span=12, adjust=False).mean()
            ema_26 = df['Close'].ewm(span=26, adjust=False).mean()
            df['MACD'] = ema_12 - ema_26
            df['Signal_Line'] = df['MACD'].ewm(span=9, adjust=False).mean()
            df['Signal'] = 0
            df.loc[df['MACD'] > df['Signal_Line'], 'Signal'] = 1  # Buy
            df.loc[df['MACD'] < df['Signal_Line'], 'Signal'] = -1  # Sell
        else:
            raise HTTPException(status_code=400, detail=f"Unknown strategy type: {strategy_type}")

        # Backtest logic
        df['Position'] = df['Signal'].shift(1).fillna(0)
        df['Returns'] = df['Close'].pct_change()
        df['Strategy_Returns'] = df['Position'] * df['Returns']

        # Calculate trades
        df['Trade'] = df['Position'].diff()
        trades = []
        position = None

        for idx, row in df.iterrows():
            if row['Trade'] == 1:  # Buy
                position = {
                    'entry_time': idx.isoformat(),
                    'entry_price': row['Close'],
                    'type': 'LONG'
                }
            elif row['Trade'] == -1 and position:  # Sell
                exit_price = row['Close']
                pnl = (exit_price - position['entry_price']) - (request.commission * position['entry_price'] * 2)
                pnl_pct = (pnl / position['entry_price']) * 100

                trades.append({
                    'entry_time': position['entry_time'],
                    'exit_time': idx.isoformat(),
                    'entry_price': float(position['entry_price']),
                    'exit_price': float(exit_price),
                    'pnl': float(pnl),
                    'pnl_pct': float(pnl_pct),
                    'type': position['type']
                })
                position = None

        # Calculate metrics based on actual trades
        if trades:
            # Calculate total P&L from actual trades
            total_pnl = sum([t['pnl'] for t in trades])
            final_value = request.initial_capital + total_pnl
            total_return = (total_pnl / request.initial_capital) * 100
        else:
            # No trades executed - capital remains unchanged
            total_pnl = 0
            final_value = request.initial_capital
            total_return = 0.0

        strategy_cumulative = (1 + df['Strategy_Returns']).cumprod()

        # Sharpe ratio (annualized) - only if we have returns
        if trades and df['Strategy_Returns'].std() > 0:
            risk_free_rate = 0.02
            excess_returns = df['Strategy_Returns'] - (risk_free_rate / 252)
            sharpe_ratio = np.sqrt(252) * (excess_returns.mean() / excess_returns.std())
        else:
            sharpe_ratio = 0.0

        # Max drawdown
        cumulative = (1 + df['Strategy_Returns']).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min() * 100 if len(cumulative) > 0 else 0.0

        # Trade statistics
        winning_trades = [t for t in trades if t['pnl'] > 0]
        losing_trades = [t for t in trades if t['pnl'] < 0]

        win_rate = (len(winning_trades) / len(trades) * 100) if trades else 0
        avg_win = np.mean([t['pnl'] for t in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([t['pnl'] for t in losing_trades]) if losing_trades else 0

        total_profit = sum([t['pnl'] for t in winning_trades]) if winning_trades else 0
        total_loss = abs(sum([t['pnl'] for t in losing_trades])) if losing_trades else 0
        profit_factor = (total_profit / total_loss) if total_loss > 0 else 0

        # Equity curve
        equity_curve = []
        equity = request.initial_capital
        for idx, row in df.iterrows():
            if pd.notna(row['Strategy_Returns']):
                equity = equity * (1 + row['Strategy_Returns'])
            equity_curve.append({
                'date': idx.isoformat(),
                'value': float(equity) if pd.notna(equity) else float(request.initial_capital)
            })

        return BacktestResponse(
            success=True,
            symbol=symbol,
            strategy_type=strategy_type,
            total_return=float(total_return),
            sharpe_ratio=float(sharpe_ratio),
            max_drawdown=float(max_drawdown),
            win_rate=float(win_rate),
            total_trades=len(trades),
            profit_factor=float(profit_factor),
            avg_win=float(avg_win),
            avg_loss=float(avg_loss),
            final_value=float(final_value),
            trades=trades,  # All trades
            equity_curve=equity_curve[::max(1, len(equity_curve)//100)],  # Downsample to 100 points
            timestamp=datetime.now().isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error running backtest: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")