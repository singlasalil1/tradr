"""
Strategy File API Server
Handles saving strategy files (JSON and YAML) to filesystem
Runs on port 8003
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import yaml
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Base directory for strategies
BASE_DIR = Path(__file__).parent.parent / "hftbot" / "config"

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'strategy-file-api',
        'port': 8003
    })

@app.route('/api/strategies/save', methods=['POST'])
def save_strategy():
    """
    Save strategy files to filesystem
    Expected payload:
    {
        "strategy": { ... strategy object ... },
        "paths": {
            "json": "strategies/options/strategy_name_123.json",
            "yaml": "strategies/options/strategy_name_123.yaml"
        }
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400

        strategy = data.get('strategy')
        paths = data.get('paths')

        if not strategy or not paths:
            return jsonify({'success': False, 'error': 'Missing strategy or paths'}), 400

        json_path = paths.get('json')
        yaml_path = paths.get('yaml')

        if not json_path or not yaml_path:
            return jsonify({'success': False, 'error': 'Missing json or yaml path'}), 400

        # Create full paths
        json_full_path = BASE_DIR / json_path
        yaml_full_path = BASE_DIR / yaml_path

        # Create directories if they don't exist
        json_full_path.parent.mkdir(parents=True, exist_ok=True)
        yaml_full_path.parent.mkdir(parents=True, exist_ok=True)

        # Save JSON file
        with open(json_full_path, 'w') as f:
            json.dump(strategy, f, indent=2)
        logger.info(f"Saved JSON strategy to: {json_full_path}")

        # Generate and save YAML file
        yaml_content = strategy.get('yaml', '')
        if yaml_content:
            with open(yaml_full_path, 'w') as f:
                f.write(yaml_content)
            logger.info(f"Saved YAML strategy to: {yaml_full_path}")
        else:
            # If no YAML content, generate it from strategy object
            yaml_data = generate_yaml_from_strategy(strategy)
            with open(yaml_full_path, 'w') as f:
                yaml.dump(yaml_data, f, default_flow_style=False, sort_keys=False)
            logger.info(f"Generated and saved YAML strategy to: {yaml_full_path}")

        return jsonify({
            'success': True,
            'message': 'Strategy files saved successfully',
            'files': {
                'json': str(json_full_path),
                'yaml': str(yaml_full_path)
            }
        })

    except Exception as e:
        logger.error(f"Error saving strategy: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def generate_yaml_from_strategy(strategy):
    """Generate YAML structure from strategy object"""
    yaml_data = {
        'name': strategy.get('name', 'Untitled Strategy'),
        'strategy_type': strategy.get('strategyType', 'options'),
    }

    # Add broker config if present
    if 'broker' in strategy:
        yaml_data['broker'] = strategy['broker']

    # Add settings if present
    if 'settings' in strategy:
        yaml_data['settings'] = strategy['settings']

    # Add spot instruments
    if 'selectedSpots' in strategy and strategy['selectedSpots']:
        yaml_data['spot_instruments'] = [
            {'symbol': spot, 'exchange': 'NSE'}
            for spot in strategy['selectedSpots']
        ]

    # Add options instruments
    if 'selectedOptions' in strategy and strategy['selectedOptions']:
        yaml_data['options_instruments'] = [
            {
                'symbol': opt.get('spot', ''),
                'strike': opt.get('strike', 0),
                'option_type': opt.get('type', 'CE'),
                'premium': opt.get('premium', 0),
                'exchange': 'NFO'
            }
            for opt in strategy['selectedOptions']
        ]

    # Add indicators
    if 'indicators' in strategy and strategy['indicators']:
        yaml_data['indicators'] = {}
        for idx, ind in enumerate(strategy['indicators']):
            yaml_data['indicators'][f"indicator_{idx+1}"] = {
                'type': ind.get('name', ''),
                'params': ind.get('params', {})
            }

    # Add go zone
    if 'goZone' in strategy and strategy['goZone'].get('enabled'):
        yaml_data['go_zone'] = {
            'enabled': True,
            'min': strategy['goZone'].get('min', 0),
            'max': strategy['goZone'].get('max', 0)
        }

    # Add basic conditions
    if 'basicConditions' in strategy and strategy['basicConditions']:
        yaml_data['basic_conditions'] = [
            {
                'instrument': cond.get('instrument', 'NIFTY'),
                'indicator': cond.get('indicator', 'RSI'),
                'operator': cond.get('comparison', '>'),
                'value': cond.get('value', 0)
            }
            for cond in strategy['basicConditions']
        ]

    # Add target logic
    if 'targetLogic' in strategy and strategy['targetLogic'].get('type'):
        yaml_data['target_logic'] = {
            'type': strategy['targetLogic'].get('type'),
            'value': strategy['targetLogic'].get('value', 0)
        }

    return yaml_data

if __name__ == '__main__':
    port = 8003
    logger.info(f"Starting Strategy File API server on port {port}")
    app.run(host='0.0.0.0', port=port, debug=True)
