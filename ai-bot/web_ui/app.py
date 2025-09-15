"""
Flask Web UI for AI Bot News Analysis and HFT Strategy Generation
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.analyzer import NewsAnalyzer
from src.news_sources.factory import NewsSourceFactory
from src.analysis.finbert_sentiment import FinBERTSentimentModule
from src.strategies.hft_config_generator import HFTConfigGenerator
from src.interfaces.base_types import TradingSignal, SignalType, TimeHorizon

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for session management
analyzer_instance = None
config_generator = HFTConfigGenerator()


class ConfigManager:
    """Manages API keys and configuration securely."""
    
    def __init__(self):
        self.config_file = Path(__file__).parent / "config.json"
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Load configuration from file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading config: {e}")
        return {}
    
    def save_config(self, config: Dict):
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            self.config = config
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            raise
    
    def get_api_key(self, service: str) -> Optional[str]:
        """Get API key for a service."""
        return self.config.get('api_keys', {}).get(service)
    
    def set_api_key(self, service: str, key: str):
        """Set API key for a service."""
        if 'api_keys' not in self.config:
            self.config['api_keys'] = {}
        self.config['api_keys'][service] = key
        self.save_config(self.config)


config_manager = ConfigManager()


@app.route('/')
def index():
    """Serve the main UI page."""
    return render_template('index.html')


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration (without exposing API keys)."""
    config = config_manager.config.copy()
    if 'api_keys' in config:
        # Mask API keys for security
        config['api_keys'] = {
            service: f"{'*' * (len(key) - 4)}{key[-4:]}" if len(key) > 4 else "*" * len(key)
            for service, key in config['api_keys'].items()
        }
    return jsonify(config)


@app.route('/api/config/api-keys', methods=['POST'])
def update_api_keys():
    """Update API keys."""
    try:
        data = request.json
        api_keys = data.get('api_keys', {})
        
        for service, key in api_keys.items():
            if key and not key.startswith('*'):  # Only update if not masked
                config_manager.set_api_key(service, key)
        
        return jsonify({"success": True, "message": "API keys updated successfully"})
    
    except Exception as e:
        logger.error(f"Error updating API keys: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyzer/status', methods=['GET'])
def get_analyzer_status():
    """Get analyzer system status."""
    global analyzer_instance
    
    try:
        if not analyzer_instance:
            return jsonify({
                "initialized": False,
                "status": "Not initialized",
                "available_sources": [],
                "available_modules": []
            })
        
        status = analyzer_instance.get_system_status()
        return jsonify({
            "initialized": True,
            "status": status['status'],
            "available_sources": status['news_sources']['names'],
            "available_modules": status['analysis_modules']['names'],
            "performance": analyzer_instance.get_performance_metrics()
        })
    
    except Exception as e:
        logger.error(f"Error getting analyzer status: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/analyzer/initialize', methods=['POST'])
def initialize_analyzer():
    """Initialize the news analyzer with FinBERT (no API keys needed)."""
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
            return jsonify({"success": False, "error": "Failed to add any real news sources. Check dependencies."}), 500
        
        # Add FinBERT analysis module
        try:
            finbert_module = FinBERTSentimentModule()
            analyzer_instance.add_analysis_module(finbert_module)
            logger.info("FinBERT sentiment module added successfully")
        except Exception as e:
            logger.error(f"Could not add FinBERT module: {e}")
            return jsonify({"success": False, "error": f"Failed to initialize FinBERT: {str(e)}"}), 500
        
        return jsonify({
            "success": True,
            "message": f"Analyzer initialized successfully with FinBERT and {sources_added} real news source(s)",
            "status": analyzer_instance.get_system_status(),
            "sources_added": sources_added
        })
    
    except Exception as e:
        logger.error(f"Error initializing analyzer: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze_news():
    """Run news analysis for a given symbol."""
    global analyzer_instance
    
    try:
        if not analyzer_instance:
            return jsonify({"success": False, "error": "Analyzer not initialized"}), 400
        
        data = request.json
        symbol = data.get('symbol', '').strip().upper()
        limit = data.get('limit', 10)
        
        if not symbol:
            return jsonify({"success": False, "error": "Symbol is required"}), 400
        
        # Fetch news
        logger.info(f"Fetching news for {symbol}")
        news_results = analyzer_instance.fetch_news(symbol, limit=limit)
        
        # Combine articles from all sources
        all_articles = []
        for articles in news_results.values():
            all_articles.extend(articles)
        
        if not all_articles:
            return jsonify({
                "success": False, 
                "error": f"No news articles found for {symbol}"
            }), 404
        
        # Perform analysis
        logger.info(f"Analyzing {len(all_articles)} articles for {symbol}")
        analysis_results = analyzer_instance.analyze_news(symbol, all_articles)
        
        # Convert results to JSON-serializable format
        serialized_results = {}
        for module_name, result in analysis_results.items():
            serialized_results[module_name] = result.to_dict()
        
        # Convert articles to JSON-serializable format
        serialized_articles = []
        for article in all_articles[:5]:  # Limit to first 5 for UI
            serialized_articles.append(article.to_dict())
        
        return jsonify({
            "success": True,
            "symbol": symbol,
            "total_articles": len(all_articles),
            "analysis_results": serialized_results,
            "sample_articles": serialized_articles,
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error analyzing news: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/generate-signals', methods=['POST'])
def generate_signals():
    """Generate trading signals from analysis results."""
    try:
        data = request.json
        symbol = data.get('symbol', '').strip().upper()
        analysis_results = data.get('analysis_results', {})
        
        if not symbol or not analysis_results:
            return jsonify({"success": False, "error": "Symbol and analysis results are required"}), 400
        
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
        
        return jsonify({
            "success": True,
            "symbol": symbol,
            "signals": serialized_signals,
            "total_signals": len(signals)
        })
    
    except Exception as e:
        logger.error(f"Error generating signals: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/generate-hft-config', methods=['POST'])
def generate_hft_config():
    """Generate HFT strategy configuration."""
    try:
        data = request.json
        symbol = data.get('symbol', '').strip().upper()
        analysis_results_data = data.get('analysis_results', {})
        signals_data = data.get('signals', [])
        exchange = data.get('exchange', 'NSE')
        
        if not symbol:
            return jsonify({"success": False, "error": "Symbol is required"}), 400
        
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
        output_path = Path(__file__).parent.parent.parent / "hftbot" / "config" / f"ai_generated_{symbol.lower()}_strategy.yaml"
        with open(output_path, 'w') as f:
            f.write(yaml_config)
        
        return jsonify({
            "success": True,
            "config": {
                "name": hft_config.name,
                "yaml": yaml_config,
                "file_path": str(output_path),
                "metadata": hft_config.metadata
            }
        })
    
    except Exception as e:
        logger.error(f"Error generating HFT config: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files."""
    return send_from_directory(app.static_folder, filename)


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5001)