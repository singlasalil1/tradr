"""
Strategy Service API Server
Flask-based REST API for Strategy CRUD operations (Options & Equity)
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import traceback
from utils.file_manager import StrategyFileManager
from utils.indicator_registry import get_registry

app = Flask(__name__)
CORS(app)

# Initialize file managers for both strategy types
options_file_manager = StrategyFileManager(base_dir='strategies/options')
equity_file_manager = StrategyFileManager(base_dir='strategies/equity')

# Initialize indicator registry
indicator_registry = get_registry()


def get_file_manager(strategy_type):
    """Get appropriate file manager based on strategy type"""
    if strategy_type == 'options':
        return options_file_manager
    else:
        return equity_file_manager


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'strategy-service',
        'supports': ['options', 'equity'],
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/strategies', methods=['GET'])
def get_strategies():
    """
    Get all strategies
    Query params:
        - type: Filter by strategy type (options/equity) (optional)
    """
    try:
        strategy_type = request.args.get('type')

        if strategy_type:
            # Get strategies from specific file manager
            file_manager = get_file_manager(strategy_type)
            strategies = file_manager.load_all_strategies()
        else:
            # Get strategies from both managers and merge
            options_strategies = options_file_manager.load_all_strategies()
            equity_strategies = equity_file_manager.load_all_strategies()
            strategies = options_strategies + equity_strategies

            # Sort by updated_at descending
            strategies.sort(key=lambda x: x.get('updatedAt', ''), reverse=True)

        return jsonify({
            'success': True,
            'strategies': strategies,
            'count': len(strategies)
        })
    except Exception as e:
        print(f"Error loading strategies: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/strategies/<strategy_id>', methods=['GET'])
def get_strategy(strategy_id):
    """Get a single strategy by ID"""
    try:
        # Try both file managers
        strategy = options_file_manager.load_strategy(strategy_id)
        if not strategy:
            strategy = equity_file_manager.load_strategy(strategy_id)

        if strategy:
            return jsonify({
                'success': True,
                'strategy': strategy
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Strategy not found'
            }), 404
    except Exception as e:
        print(f"Error loading strategy: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/strategies/save', methods=['POST'])
def save_strategy():
    """
    Save a new strategy or update existing one
    Request body should contain strategy JSON
    """
    try:
        data = request.json
        strategy = data.get('strategy')

        if not strategy:
            return jsonify({
                'success': False,
                'error': 'No strategy data provided'
            }), 400

        # Add timestamps
        if not strategy.get('id'):
            strategy['id'] = str(int(datetime.now().timestamp()))
            strategy['createdAt'] = datetime.now().isoformat()

        strategy['updatedAt'] = datetime.now().isoformat()

        # Get appropriate file manager based on strategy type
        strategy_type = strategy.get('strategyType', 'equity')
        file_manager = get_file_manager(strategy_type)

        # Save strategy
        result = file_manager.save_strategy(strategy)

        return jsonify({
            'success': True,
            'message': 'Strategy saved successfully',
            'paths': result,
            'strategy_id': result['id']
        })

    except Exception as e:
        print(f"Error saving strategy: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/strategies/<strategy_id>', methods=['PUT'])
def update_strategy(strategy_id):
    """Update an existing strategy"""
    try:
        data = request.json

        if not data:
            return jsonify({
                'success': False,
                'error': 'No strategy data provided'
            }), 400

        # Try to find existing strategy in both managers
        existing = options_file_manager.load_strategy(strategy_id)
        file_mgr = options_file_manager
        if not existing:
            existing = equity_file_manager.load_strategy(strategy_id)
            file_mgr = equity_file_manager

        if not existing:
            return jsonify({
                'success': False,
                'error': 'Strategy not found'
            }), 404

        # Update strategy
        data['id'] = strategy_id
        data['createdAt'] = existing.get('createdAt', datetime.now().isoformat())
        result = file_mgr.update_strategy(strategy_id, data)

        return jsonify({
            'success': True,
            'message': 'Strategy updated successfully',
            'paths': result
        })

    except Exception as e:
        print(f"Error updating strategy: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/strategies/<strategy_id>', methods=['DELETE'])
def delete_strategy(strategy_id):
    """Delete a strategy"""
    try:
        # Try both file managers to find and delete the strategy
        success = options_file_manager.delete_strategy(strategy_id)
        if not success:
            success = equity_file_manager.delete_strategy(strategy_id)

        if success:
            return jsonify({
                'success': True,
                'message': 'Strategy deleted successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Strategy not found'
            }), 404

    except Exception as e:
        print(f"Error deleting strategy: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/strategies/yaml/<strategy_id>', methods=['GET'])
def get_strategy_yaml(strategy_id):
    """Get YAML content for a strategy"""
    try:
        # Try to find strategy in both managers
        strategy = options_file_manager.load_strategy(strategy_id)
        if not strategy:
            strategy = equity_file_manager.load_strategy(strategy_id)

        if not strategy:
            return jsonify({
                'success': False,
                'error': 'Strategy not found'
            }), 404

        from utils.yaml_generator import generate_strategy_yaml
        yaml_content = generate_strategy_yaml(strategy)

        return jsonify({
            'success': True,
            'yaml': yaml_content
        })

    except Exception as e:
        print(f"Error generating YAML: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ============================================================
# INDICATOR ENDPOINTS
# ============================================================

@app.route('/api/indicators', methods=['GET'])
def get_indicators():
    """
    Get all supported indicators
    Query params:
        - category: Filter by category (Trend/Momentum/Volatility/Volume/Options)
        - implemented: Filter by cpp implementation status (true/false)
    """
    try:
        category = request.args.get('category')
        implemented_param = request.args.get('implemented')

        # Parse implemented boolean
        implemented = None
        if implemented_param is not None:
            implemented = implemented_param.lower() == 'true'

        indicators = indicator_registry.get_all(
            category=category,
            implemented=implemented
        )

        return jsonify({
            'success': True,
            'indicators': indicators,
            'count': len(indicators)
        })

    except Exception as e:
        print(f"Error fetching indicators: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/indicators/<code>', methods=['GET'])
def get_indicator(code):
    """Get single indicator details by code"""
    try:
        indicator = indicator_registry.get_by_code(code)

        if indicator:
            return jsonify({
                'success': True,
                'indicator': indicator
            })
        else:
            return jsonify({
                'success': False,
                'error': f"Indicator '{code}' not found"
            }), 404

    except Exception as e:
        print(f"Error fetching indicator: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/indicators/categories', methods=['GET'])
def get_indicator_categories():
    """Get all indicator categories"""
    try:
        categories = indicator_registry.get_categories()

        return jsonify({
            'success': True,
            'categories': categories
        })

    except Exception as e:
        print(f"Error fetching categories: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/indicators/summary', methods=['GET'])
def get_indicator_summary():
    """Get indicator summary statistics"""
    try:
        summary = indicator_registry.get_indicator_summary()

        return jsonify({
            'success': True,
            'summary': summary
        })

    except Exception as e:
        print(f"Error fetching summary: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/indicators/validate', methods=['POST'])
def validate_indicator_params():
    """
    Validate indicator parameters against schema
    Request body: { "code": "RSI", "params": { "period": 14 } }
    """
    try:
        data = request.json

        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        code = data.get('code')
        params = data.get('params', {})

        if not code:
            return jsonify({
                'success': False,
                'error': 'Indicator code is required'
            }), 400

        validation_result = indicator_registry.validate_params(code, params)

        return jsonify({
            'success': True,
            'validation': validation_result
        })

    except Exception as e:
        print(f"Error validating parameters: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("🚀 Starting Options Strategy Service on http://localhost:5002")
    print("📂 Strategies directory: strategies/options")
    print("🔗 API Endpoints:")
    print("   GET    /health")
    print("   GET    /api/strategies")
    print("   GET    /api/strategies/<id>")
    print("   POST   /api/strategies/save")
    print("   PUT    /api/strategies/<id>")
    print("   DELETE /api/strategies/<id>")
    print("   GET    /api/strategies/yaml/<id>")
    print()

    app.run(host='0.0.0.0', port=5002, debug=True)
