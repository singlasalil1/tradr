#!/usr/bin/env python3
"""
Indicator Sync Validation Script
Ensures consistency between:
  1. indicators_registry.yaml (Python CRUD source of truth)
  2. C++ implementation in hftbot
"""

import sys
import requests
import yaml
from utils.indicator_registry import get_registry
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)

# Configuration
YAML_REGISTRY_PATH = 'indicators_registry.yaml'
CPP_ENDPOINT = 'http://localhost:8003/api/cpp/indicators'


def print_header(title):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"{Fore.CYAN}{Style.BRIGHT}{title}{Style.RESET_ALL}")
    print("=" * 70)


def print_success(message):
    """Print success message"""
    print(f"{Fore.GREEN}✓ {message}{Style.RESET_ALL}")


def print_error(message):
    """Print error message"""
    print(f"{Fore.RED}✗ {message}{Style.RESET_ALL}")


def print_warning(message):
    """Print warning message"""
    print(f"{Fore.YELLOW}⚠ {message}{Style.RESET_ALL}")


def fetch_cpp_indicators():
    """Fetch list of C++ implemented indicators from hftbot"""
    try:
        response = requests.get(CPP_ENDPOINT, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get('indicators', [])
        else:
            print_error(f"Failed to fetch C++ indicators: HTTP {response.status_code}")
            return None
    except requests.exceptions.ConnectionError:
        print_error(f"Cannot connect to hftbot server at {CPP_ENDPOINT}")
        print_warning("Make sure the hftbot server is running on port 8003")
        return None
    except Exception as e:
        print_error(f"Error fetching C++ indicators: {e}")
        return None


def validate_sync():
    """Main validation function"""
    print_header("Indicator Sync Validation")

    # Load Python registry
    print(f"\n{Fore.CYAN}Loading Python indicator registry...{Style.RESET_ALL}")
    try:
        registry = get_registry()
        yaml_indicators = registry.get_all()
        yaml_implemented = [ind for ind in yaml_indicators if ind.get('implemented_in_cpp')]
        print_success(f"Loaded {len(yaml_indicators)} indicators from YAML")
        print_success(f"  {len(yaml_implemented)} marked as implemented in C++")
    except Exception as e:
        print_error(f"Failed to load YAML registry: {e}")
        return False

    # Fetch C++ indicators
    print(f"\n{Fore.CYAN}Fetching C++ implemented indicators...{Style.RESET_ALL}")
    cpp_indicators = fetch_cpp_indicators()
    if cpp_indicators is None:
        return False

    print_success(f"Fetched {len(cpp_indicators)} indicators from C++ server")

    # Create lookup dictionaries
    yaml_impl_codes = {ind['code'] for ind in yaml_implemented}
    cpp_impl_codes = {ind['code'] for ind in cpp_indicators}

    # Validation checks
    print_header("Validation Results")

    all_valid = True

    # Check 1: All C++ indicators must be in YAML
    print(f"\n{Fore.CYAN}Check 1: All C++ indicators exist in YAML registry{Style.RESET_ALL}")
    cpp_not_in_yaml = cpp_impl_codes - yaml_impl_codes
    if cpp_not_in_yaml:
        all_valid = False
        for code in cpp_not_in_yaml:
            print_error(f"  Indicator '{code}' is in C++ but not marked as implemented in YAML")
    else:
        print_success("  All C++ indicators are in YAML registry")

    # Check 2: All YAML implemented indicators should be in C++
    print(f"\n{Fore.CYAN}Check 2: All YAML implemented indicators exist in C++{Style.RESET_ALL}")
    yaml_not_in_cpp = yaml_impl_codes - cpp_impl_codes
    if yaml_not_in_cpp:
        all_valid = False
        for code in yaml_not_in_cpp:
            print_error(f"  Indicator '{code}' is marked as implemented in YAML but not found in C++")
    else:
        print_success("  All YAML implemented indicators are in C++")

    # Check 3: Verify metadata consistency
    print(f"\n{Fore.CYAN}Check 3: Verify metadata consistency{Style.RESET_ALL}")
    common_codes = yaml_impl_codes & cpp_impl_codes
    for code in common_codes:
        yaml_ind = next(ind for ind in yaml_implemented if ind['code'] == code)
        cpp_ind = next(ind for ind in cpp_indicators if ind['code'] == code)

        # Check name
        if yaml_ind['name'] != cpp_ind['name']:
            all_valid = False
            print_error(f"  Name mismatch for '{code}': YAML='{yaml_ind['name']}', C++='{cpp_ind['name']}'")

        # Check category
        if yaml_ind['category'] != cpp_ind['category']:
            all_valid = False
            print_error(f"  Category mismatch for '{code}': YAML='{yaml_ind['category']}', C++='{cpp_ind['category']}'")

    if not yaml_not_in_cpp and not cpp_not_in_yaml and all_valid:
        print_success("  All metadata is consistent")

    # Summary
    print_header("Summary")
    print(f"\n{Fore.CYAN}Statistics:{Style.RESET_ALL}")
    print(f"  Total indicators in registry:     {len(yaml_indicators)}")
    print(f"  Marked as implemented in YAML:    {len(yaml_implemented)}")
    print(f"  Actually implemented in C++:      {len(cpp_indicators)}")
    print(f"  In sync (both YAML & C++):        {len(common_codes)}")

    if yaml_not_in_cpp:
        print(f"  {Fore.RED}Missing in C++:                   {len(yaml_not_in_cpp)}{Style.RESET_ALL}")
    if cpp_not_in_yaml:
        print(f"  {Fore.RED}Missing in YAML:                  {len(cpp_not_in_yaml)}{Style.RESET_ALL}")

    print(f"\n{Fore.CYAN}Coverage:{Style.RESET_ALL}")
    coverage = (len(common_codes) / len(yaml_indicators) * 100) if yaml_indicators else 0
    print(f"  Implementation coverage:          {coverage:.1f}%")

    if all_valid:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}✓ VALIDATION PASSED{Style.RESET_ALL}")
        print("All indicators are in sync between YAML and C++")
        return True
    else:
        print(f"\n{Fore.RED}{Style.BRIGHT}✗ VALIDATION FAILED{Style.RESET_ALL}")
        print("Indicators are out of sync. Please fix the issues above.")
        return False


def list_unimplemented():
    """List indicators that need C++ implementation"""
    print_header("Unimplemented Indicators")

    registry = get_registry()
    unimplemented = registry.get_unimplemented_indicators()

    if not unimplemented:
        print_success("All indicators are implemented!")
        return

    print(f"\n{Fore.YELLOW}The following {len(unimplemented)} indicators need C++ implementation:{Style.RESET_ALL}\n")

    by_category = {}
    for ind in unimplemented:
        category = ind.get('category', 'Unknown')
        if category not in by_category:
            by_category[category] = []
        by_category[category].append(ind)

    for category, indicators in sorted(by_category.items()):
        print(f"{Fore.CYAN}{category}:{Style.RESET_ALL}")
        for ind in indicators:
            params_str = ""
            if ind.get('parameters'):
                param_names = [p['name'] for p in ind['parameters']]
                params_str = f" ({', '.join(param_names)})"
            print(f"  • {ind['code']:<15} - {ind['name']}{params_str}")
        print()


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Validate indicator sync between YAML and C++')
    parser.add_argument('--list-unimplemented', action='store_true',
                       help='List indicators that need C++ implementation')

    args = parser.parse_args()

    if args.list_unimplemented:
        list_unimplemented()
        sys.exit(0)

    # Run validation
    success = validate_sync()
    sys.exit(0 if success else 1)
