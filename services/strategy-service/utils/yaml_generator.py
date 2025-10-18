"""
YAML Generator for Trading Strategies (Options and Equity)
Converts strategy JSON from UI to YAML format with 3-level hierarchy
"""

import yaml


def generate_condition_yaml(condition):
    """Generate YAML for a single condition"""
    return {
        'watch_instrument': condition.get('watchInstrument', ''),
        'indicator': condition.get('indicator', ''),
        'operator': condition.get('operator', '>'),
        'value': condition.get('value', '')
    }


def generate_inner_group_yaml(inner_group):
    """Generate YAML for inner condition group"""
    return {
        'condition_logic': inner_group.get('conditionLogic', 'AND'),
        'conditions': [
            generate_condition_yaml(cond)
            for cond in inner_group.get('conditions', [])
        ]
    }


def generate_outer_group_yaml(outer_group):
    """Generate YAML for outer condition group"""
    return {
        'inner_logic': outer_group.get('innerLogic', 'OR'),
        'inner_condition_groups': [
            generate_inner_group_yaml(ig)
            for ig in outer_group.get('innerConditionGroups', [])
        ]
    }


def generate_instrument_group_yaml(inst_group):
    """Generate YAML for instrument group"""
    return {
        'trade_instrument': inst_group.get('tradeInstrument', ''),
        'outer_logic': inst_group.get('outerLogic', 'OR'),
        'outer_condition_groups': [
            generate_outer_group_yaml(og)
            for og in inst_group.get('outerConditionGroups', [])
        ]
    }


def generate_entry_rule_yaml(entry_condition):
    """Generate YAML for entry rule with 3-level hierarchy"""
    return {
        'global_logic': entry_condition.get('globalLogicOperator', 'OR'),
        'instrument_groups': [
            generate_instrument_group_yaml(ig)
            for ig in entry_condition.get('instrumentGroups', [])
        ]
    }


def generate_exit_rule_yaml(exit_condition):
    """Generate YAML for exit rule"""
    exit_type = exit_condition.get('type', 'target')

    if exit_type == 'target':
        return {
            'type': 'target',
            'value': exit_condition.get('value', '')
        }
    elif exit_type == 'stoploss':
        return {
            'type': 'stoploss',
            'value': exit_condition.get('value', '')
        }
    elif exit_type == 'trailing':
        return {
            'type': 'trailing',
            'value': exit_condition.get('value', '')
        }
    elif exit_type == 'condition':
        return {
            'type': 'condition',
            'global_logic': exit_condition.get('globalLogicOperator', 'OR'),
            'instrument_groups': [
                generate_instrument_group_yaml(ig)
                for ig in exit_condition.get('instrumentGroups', [])
            ]
        }

    return {'type': 'target', 'value': ''}


def generate_equity_strategy_yaml(strategy):
    """
    Generate complete YAML configuration for equity strategy

    Args:
        strategy: Dict containing equity strategy configuration from UI

    Returns:
        str: YAML formatted string
    """

    yaml_config = {
        'strategy': {
            'name': strategy.get('name', ''),
            'description': strategy.get('description', ''),
            'type': strategy.get('strategyType', 'equity'),
            'symbol': strategy.get('symbol', ''),
            'timeframe': strategy.get('timeframe', '1h'),
            'status': strategy.get('status', 'draft')
        },

        'parameters': strategy.get('parameters', {}),

        'entry_rule': strategy.get('entryCondition', {}),

        'exit_rule': strategy.get('exitCondition', {}),

        'position_sizing': {
            'position_type': strategy.get('positionSizing', {}).get('positionType', 'fixed'),
            'quantity': strategy.get('positionSizing', {}).get('quantity', 1),
            'capital_per_trade': strategy.get('positionSizing', {}).get('capitalPerTrade', 10000)
        },

        'risk_management': {
            'max_position_size': strategy.get('riskManagement', {}).get('maxPositionSize', 1000),
            'stop_loss_pct': strategy.get('riskManagement', {}).get('stopLossPct', 2.0),
            'take_profit_pct': strategy.get('riskManagement', {}).get('takeProfitPct', 5.0),
            'trailing_stop': strategy.get('riskManagement', {}).get('trailingStop', False)
        },

        'metadata': {
            'created_at': strategy.get('createdAt', ''),
            'updated_at': strategy.get('updatedAt', ''),
            'id': strategy.get('id', '')
        }
    }

    return yaml.dump(yaml_config, default_flow_style=False, sort_keys=False, allow_unicode=True)


def generate_options_strategy_yaml(strategy):
    """
    Generate complete YAML configuration for options strategy

    Args:
        strategy: Dict containing strategy configuration from UI

    Returns:
        str: YAML formatted string
    """

    # Build YAML structure
    yaml_config = {
        'strategy': {
            'name': strategy.get('name', ''),
            'description': strategy.get('description', ''),
            'type': strategy.get('strategyType', 'options'),
            'status': strategy.get('status', 'draft')
        },

        'options': {
            'selected_options': [
                {
                    'spot': opt.get('spot', ''),
                    'strike': opt.get('strike', ''),
                    'type': opt.get('type', ''),
                    'premium': opt.get('premium', 0)
                }
                for opt in strategy.get('selectedOptions', [])
            ]
        },

        'entry_rule': generate_entry_rule_yaml(strategy.get('entryCondition', {})),

        'exit_rule': generate_exit_rule_yaml(strategy.get('exitCondition', {})),

        'position_sizing': {
            'position_type': strategy.get('positionSizing', {}).get('positionType', 'fixed'),
            'quantity': strategy.get('positionSizing', {}).get('quantity', 1),
            'capital_per_trade': strategy.get('positionSizing', {}).get('capitalPerTrade', 10000)
        },

        'risk_management': {
            'max_loss_per_trade': strategy.get('riskManagement', {}).get('maxLossPerTrade', 1000),
            'max_profit_per_trade': strategy.get('riskManagement', {}).get('maxProfitPerTrade', 2000),
            'trailing_stoploss': strategy.get('riskManagement', {}).get('trailingStoploss', False),
            'trailing_stoploss_percentage': strategy.get('riskManagement', {}).get('trailingStoplossPercentage', 0)
        },

        'metadata': {
            'created_at': strategy.get('createdAt', ''),
            'updated_at': strategy.get('updatedAt', ''),
            'id': strategy.get('id', '')
        }
    }

    # Convert to YAML with proper formatting
    return yaml.dump(yaml_config, default_flow_style=False, sort_keys=False, allow_unicode=True)


def generate_strategy_yaml(strategy):
    """
    Generate complete YAML configuration for any strategy type

    Args:
        strategy: Dict containing strategy configuration from UI

    Returns:
        str: YAML formatted string
    """
    strategy_type = strategy.get('strategyType', 'equity')

    if strategy_type == 'options':
        return generate_options_strategy_yaml(strategy)
    else:
        return generate_equity_strategy_yaml(strategy)


if __name__ == '__main__':
    # Test with sample strategy
    sample_strategy = {
        'name': 'Test Strategy',
        'description': 'Sample options strategy',
        'strategyType': 'options',
        'selectedOptions': [
            {'spot': 'NIFTY', 'strike': '50000', 'type': 'CE', 'premium': 100}
        ],
        'entryCondition': {
            'globalLogicOperator': 'OR',
            'instrumentGroups': [
                {
                    'tradeInstrument': 'NIFTY_50000_CE',
                    'outerLogic': 'OR',
                    'outerConditionGroups': [
                        {
                            'innerLogic': 'OR',
                            'innerConditionGroups': [
                                {
                                    'conditionLogic': 'AND',
                                    'conditions': [
                                        {
                                            'watchInstrument': 'NIFTY',
                                            'indicator': 'RSI',
                                            'operator': '>',
                                            'value': '70'
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                }
            ]
        },
        'exitCondition': {
            'type': 'target',
            'value': '200'
        },
        'positionSizing': {
            'positionType': 'fixed',
            'quantity': 1,
            'capitalPerTrade': 10000
        },
        'riskManagement': {
            'maxLossPerTrade': 1000,
            'maxProfitPerTrade': 2000,
            'trailingStoploss': False,
            'trailingStoplossPercentage': 0
        }
    }

    print(generate_strategy_yaml(sample_strategy))
