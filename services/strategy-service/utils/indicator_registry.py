"""
Indicator Registry - Loads and manages indicator metadata from YAML
Single source of truth for all supported indicators
"""

import yaml
import os
from typing import List, Dict, Optional, Any
from pathlib import Path


class IndicatorRegistry:
    """Registry for managing indicator metadata"""

    def __init__(self, yaml_file: str = None):
        """
        Initialize indicator registry

        Args:
            yaml_file: Path to indicators_registry.yaml
        """
        if yaml_file is None:
            # Default to indicators_registry.yaml in strategy-service directory
            current_dir = Path(__file__).parent.parent
            yaml_file = current_dir / 'indicators_registry.yaml'

        self.yaml_file = yaml_file
        self.data = None
        self.indicators = []
        self.categories = []
        self._load_registry()

    def _load_registry(self):
        """Load indicators from YAML file"""
        try:
            with open(self.yaml_file, 'r') as f:
                self.data = yaml.safe_load(f)
                self.indicators = self.data.get('indicators', [])
                self.categories = self.data.get('categories', [])
        except FileNotFoundError:
            raise FileNotFoundError(f"Indicator registry not found: {self.yaml_file}")
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in indicator registry: {e}")

    def get_all(self,
                category: Optional[str] = None,
                implemented: Optional[bool] = None) -> List[Dict]:
        """
        Get all indicators with optional filtering

        Args:
            category: Filter by category (Trend, Momentum, Volatility, Volume, Options)
            implemented: Filter by C++ implementation status

        Returns:
            List of indicator dictionaries
        """
        filtered = self.indicators

        if category:
            filtered = [ind for ind in filtered if ind.get('category') == category]

        if implemented is not None:
            filtered = [ind for ind in filtered
                       if ind.get('implemented_in_cpp') == implemented]

        return filtered

    def get_by_code(self, code: str) -> Optional[Dict]:
        """
        Get indicator by code

        Args:
            code: Indicator code (e.g., 'RSI', 'EMA')

        Returns:
            Indicator dictionary or None if not found
        """
        for indicator in self.indicators:
            if indicator.get('code') == code:
                return indicator
        return None

    def get_categories(self) -> List[Dict]:
        """Get all indicator categories"""
        return self.categories

    def get_category_indicators(self, category: str) -> List[Dict]:
        """Get all indicators in a specific category"""
        return self.get_all(category=category)

    def get_implemented_indicators(self) -> List[Dict]:
        """Get only C++ implemented indicators"""
        return self.get_all(implemented=True)

    def get_unimplemented_indicators(self) -> List[Dict]:
        """Get indicators not yet implemented in C++"""
        return self.get_all(implemented=False)

    def validate_params(self, code: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate indicator parameters against schema

        Args:
            code: Indicator code
            params: Parameter dictionary to validate

        Returns:
            Dictionary with validation results:
            {
                'valid': bool,
                'errors': List[str],
                'warnings': List[str]
            }
        """
        result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }

        indicator = self.get_by_code(code)
        if not indicator:
            result['valid'] = False
            result['errors'].append(f"Indicator '{code}' not found")
            return result

        # Check if indicator is implemented
        if not indicator.get('implemented_in_cpp'):
            result['warnings'].append(
                f"Indicator '{code}' is not yet implemented in C++"
            )

        # Validate parameters
        schema_params = indicator.get('parameters', [])

        # Check required parameters
        for param_schema in schema_params:
            param_name = param_schema['name']
            if param_schema.get('required', False):
                if param_name not in params:
                    result['valid'] = False
                    result['errors'].append(
                        f"Required parameter '{param_name}' is missing"
                    )

        # Validate parameter values
        for param_name, param_value in params.items():
            # Find parameter schema
            param_schema = next(
                (p for p in schema_params if p['name'] == param_name),
                None
            )

            if not param_schema:
                result['warnings'].append(
                    f"Unknown parameter '{param_name}' for indicator '{code}'"
                )
                continue

            # Type validation
            param_type = param_schema['type']
            if param_type == 'int':
                if not isinstance(param_value, int):
                    result['valid'] = False
                    result['errors'].append(
                        f"Parameter '{param_name}' must be an integer"
                    )
                else:
                    # Range validation
                    if 'min' in param_schema and param_value < param_schema['min']:
                        result['valid'] = False
                        result['errors'].append(
                            f"Parameter '{param_name}' must be >= {param_schema['min']}"
                        )
                    if 'max' in param_schema and param_value > param_schema['max']:
                        result['valid'] = False
                        result['errors'].append(
                            f"Parameter '{param_name}' must be <= {param_schema['max']}"
                        )

            elif param_type == 'float':
                if not isinstance(param_value, (int, float)):
                    result['valid'] = False
                    result['errors'].append(
                        f"Parameter '{param_name}' must be a number"
                    )
                else:
                    # Range validation
                    if 'min' in param_schema and param_value < param_schema['min']:
                        result['valid'] = False
                        result['errors'].append(
                            f"Parameter '{param_name}' must be >= {param_schema['min']}"
                        )
                    if 'max' in param_schema and param_value > param_schema['max']:
                        result['valid'] = False
                        result['errors'].append(
                            f"Parameter '{param_name}' must be <= {param_schema['max']}"
                        )

        return result

    def get_version(self) -> str:
        """Get registry version"""
        return self.data.get('version', 'unknown')

    def get_cpp_indicator_codes(self) -> List[str]:
        """Get list of indicator codes implemented in C++"""
        return [
            ind['code']
            for ind in self.indicators
            if ind.get('implemented_in_cpp')
        ]

    def get_indicator_summary(self) -> Dict[str, Any]:
        """Get summary statistics about indicators"""
        total = len(self.indicators)
        implemented = len(self.get_implemented_indicators())
        by_category = {}

        for indicator in self.indicators:
            cat = indicator.get('category', 'Unknown')
            if cat not in by_category:
                by_category[cat] = {
                    'total': 0,
                    'implemented': 0
                }
            by_category[cat]['total'] += 1
            if indicator.get('implemented_in_cpp'):
                by_category[cat]['implemented'] += 1

        return {
            'version': self.get_version(),
            'total_indicators': total,
            'implemented_indicators': implemented,
            'unimplemented_indicators': total - implemented,
            'implementation_percentage': round((implemented / total * 100), 2) if total > 0 else 0,
            'by_category': by_category,
            'categories': [cat['name'] for cat in self.categories]
        }


# Singleton instance
_registry_instance = None


def get_registry() -> IndicatorRegistry:
    """Get singleton indicator registry instance"""
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = IndicatorRegistry()
    return _registry_instance


if __name__ == '__main__':
    # Test the registry
    registry = IndicatorRegistry()

    print("=" * 60)
    print("INDICATOR REGISTRY TEST")
    print("=" * 60)

    # Summary
    summary = registry.get_indicator_summary()
    print(f"\nVersion: {summary['version']}")
    print(f"Total Indicators: {summary['total_indicators']}")
    print(f"Implemented: {summary['implemented_indicators']}")
    print(f"Unimplemented: {summary['unimplemented_indicators']}")
    print(f"Implementation: {summary['implementation_percentage']}%")

    # By category
    print("\nBy Category:")
    for cat, stats in summary['by_category'].items():
        print(f"  {cat}: {stats['implemented']}/{stats['total']}")

    # Test parameter validation
    print("\n" + "=" * 60)
    print("PARAMETER VALIDATION TEST")
    print("=" * 60)

    # Valid RSI
    result = registry.validate_params('RSI', {'period': 14})
    print(f"\nRSI with period=14: {'✓ Valid' if result['valid'] else '✗ Invalid'}")

    # Invalid RSI (out of range)
    result = registry.validate_params('RSI', {'period': 200})
    print(f"RSI with period=200: {'✓ Valid' if result['valid'] else '✗ Invalid'}")
    if result['errors']:
        print(f"  Errors: {result['errors']}")

    # Missing required param
    result = registry.validate_params('EMA', {})
    print(f"EMA with no params: {'✓ Valid' if result['valid'] else '✗ Invalid'}")
    if result['errors']:
        print(f"  Errors: {result['errors']}")
