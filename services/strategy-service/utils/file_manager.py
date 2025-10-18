"""
File Manager for Options Strategy Service
Handles saving/loading strategies as JSON and YAML files
"""

import os
import json
from datetime import datetime
from .yaml_generator import generate_strategy_yaml


class StrategyFileManager:
    def __init__(self, base_dir='strategies/options'):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def _get_safe_filename(self, strategy_name, strategy_id):
        """Generate safe filename from strategy name and ID"""
        safe_name = ''.join(c if c.isalnum() else '_' for c in strategy_name).lower()
        return f"{safe_name}_{strategy_id}"

    def save_strategy(self, strategy):
        """
        Save strategy as both JSON and YAML files

        Args:
            strategy: Dict containing strategy configuration

        Returns:
            dict: Paths to saved files
        """
        strategy_id = strategy.get('id', str(int(datetime.now().timestamp())))
        strategy_name = strategy.get('name', 'unnamed_strategy')

        filename_base = self._get_safe_filename(strategy_name, strategy_id)
        json_path = os.path.join(self.base_dir, f"{filename_base}.json")
        yaml_path = os.path.join(self.base_dir, f"{filename_base}.yaml")

        # Save JSON
        with open(json_path, 'w') as f:
            json.dump(strategy, f, indent=2)

        # Generate and save YAML
        yaml_content = generate_strategy_yaml(strategy)
        with open(yaml_path, 'w') as f:
            f.write(yaml_content)

        return {
            'json': json_path,
            'yaml': yaml_path,
            'id': strategy_id
        }

    def load_strategy(self, strategy_id):
        """
        Load strategy from JSON file

        Args:
            strategy_id: Strategy ID to load

        Returns:
            dict: Strategy configuration or None if not found
        """
        # Find file with matching ID
        for filename in os.listdir(self.base_dir):
            if filename.endswith('.json') and strategy_id in filename:
                file_path = os.path.join(self.base_dir, filename)
                with open(file_path, 'r') as f:
                    return json.load(f)
        return None

    def load_all_strategies(self):
        """
        Load all strategies from JSON files

        Returns:
            list: List of strategy configurations
        """
        strategies = []
        if not os.path.exists(self.base_dir):
            return strategies

        for filename in os.listdir(self.base_dir):
            if filename.endswith('.json'):
                file_path = os.path.join(self.base_dir, filename)
                try:
                    with open(file_path, 'r') as f:
                        strategy = json.load(f)
                        strategies.append(strategy)
                except Exception as e:
                    print(f"Error loading strategy {filename}: {e}")

        # Sort by updated_at descending
        strategies.sort(key=lambda x: x.get('updatedAt', ''), reverse=True)
        return strategies

    def delete_strategy(self, strategy_id):
        """
        Delete strategy files (JSON and YAML)

        Args:
            strategy_id: Strategy ID to delete

        Returns:
            bool: True if deleted successfully
        """
        deleted = False
        for filename in os.listdir(self.base_dir):
            if strategy_id in filename and (filename.endswith('.json') or filename.endswith('.yaml')):
                file_path = os.path.join(self.base_dir, filename)
                os.remove(file_path)
                deleted = True
        return deleted

    def update_strategy(self, strategy_id, updated_strategy):
        """
        Update existing strategy

        Args:
            strategy_id: Strategy ID to update
            updated_strategy: Updated strategy configuration

        Returns:
            dict: Paths to saved files or None if not found
        """
        # First delete old files
        self.delete_strategy(strategy_id)

        # Save with new data
        updated_strategy['id'] = strategy_id
        updated_strategy['updatedAt'] = datetime.now().isoformat()

        return self.save_strategy(updated_strategy)
