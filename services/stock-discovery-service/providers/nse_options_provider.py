"""
NSE Options Data Provider
Fetches option chain data from NSE India
"""

import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys

# Add database path
sys.path.insert(0, str(Path(__file__).parent.parent))
from database.options_db_helper import (
    insert_option_contract,
    add_expiry,
    update_option_chain_metadata
)

class NSEOptionsProvider:
    """NSE Options Data Provider"""

    BASE_URL = "https://www.nseindia.com/api"

    # NSE Headers to avoid blocking
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
    }

    # Symbol mappings
    SYMBOL_MAP = {
        'NIFTY': 'NIFTY',
        'BANKNIFTY': 'BANKNIFTY',
        'FINNIFTY': 'FINNIFTY',
        'MIDCPNIFTY': 'MIDCPNIFTY'
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

        # Initialize session by visiting homepage
        try:
            self.session.get("https://www.nseindia.com", timeout=10)
        except:
            pass

    def fetch_option_chain(self, underlying: str) -> Optional[Dict]:
        """
        Fetch option chain from NSE

        Args:
            underlying: Symbol like NIFTY, BANKNIFTY, etc.

        Returns:
            Option chain data
        """
        try:
            symbol = self.SYMBOL_MAP.get(underlying.upper(), underlying.upper())

            url = f"{self.BASE_URL}/option-chain-indices?symbol={symbol}"

            response = self.session.get(url, timeout=15)
            response.raise_for_status()

            data = response.json()

            if 'records' not in data:
                print(f"No option chain data for {underlying}")
                return None

            return self._parse_nse_chain(data, underlying)

        except requests.exceptions.RequestException as e:
            print(f"Error fetching NSE option chain for {underlying}: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None

    def _parse_nse_chain(self, nse_data: Dict, underlying: str) -> Dict:
        """Parse NSE option chain response"""

        records = nse_data.get('records', {})
        data_list = records.get('data', [])
        underlying_value = records.get('underlyingValue', 0.0)

        # Get expiry dates
        expiry_dates = records.get('expiryDates', [])

        # Process first expiry (nearest)
        if not expiry_dates:
            return None

        nearest_expiry = expiry_dates[0]

        calls = []
        puts = []

        for item in data_list:
            if 'expiryDate' not in item or item['expiryDate'] != nearest_expiry:
                continue

            strike = item.get('strikePrice', 0)

            # Process Call option
            if 'CE' in item:
                ce_data = item['CE']
                call_contract = {
                    'symbol': ce_data.get('identifier', f"{underlying}{strike}CE"),
                    'underlying': underlying.upper(),
                    'option_type': 'CE',
                    'strike_price': strike,
                    'expiry_date': self._format_expiry_date(nearest_expiry),
                    'exchange': 'NSE',
                    'lot_size': item.get('marketLot', 1),
                    'last_price': ce_data.get('lastPrice', 0.0),
                    'bid_price': ce_data.get('bidprice', 0.0),
                    'ask_price': ce_data.get('askPrice', 0.0),
                    'bid_qty': ce_data.get('bidQty', 0),
                    'ask_qty': ce_data.get('askQty', 0),
                    'volume': ce_data.get('totalTradedVolume', 0),
                    'open_interest': ce_data.get('openInterest', 0),
                    'delta': ce_data.get('delta', 0.0),
                    'gamma': ce_data.get('gamma', 0.0),
                    'theta': ce_data.get('theta', 0.0),
                    'vega': ce_data.get('vega', 0.0),
                    'iv': ce_data.get('impliedVolatility', 0.0)
                }
                calls.append(call_contract)

            # Process Put option
            if 'PE' in item:
                pe_data = item['PE']
                put_contract = {
                    'symbol': pe_data.get('identifier', f"{underlying}{strike}PE"),
                    'underlying': underlying.upper(),
                    'option_type': 'PE',
                    'strike_price': strike,
                    'expiry_date': self._format_expiry_date(nearest_expiry),
                    'exchange': 'NSE',
                    'lot_size': item.get('marketLot', 1),
                    'last_price': pe_data.get('lastPrice', 0.0),
                    'bid_price': pe_data.get('bidprice', 0.0),
                    'ask_price': pe_data.get('askPrice', 0.0),
                    'bid_qty': pe_data.get('bidQty', 0),
                    'ask_qty': pe_data.get('askQty', 0),
                    'volume': pe_data.get('totalTradedVolume', 0),
                    'open_interest': pe_data.get('openInterest', 0),
                    'delta': pe_data.get('delta', 0.0),
                    'gamma': pe_data.get('gamma', 0.0),
                    'theta': pe_data.get('theta', 0.0),
                    'vega': pe_data.get('vega', 0.0),
                    'iv': pe_data.get('impliedVolatility', 0.0)
                }
                puts.append(put_contract)

        # Calculate PCR
        total_call_oi = sum(c['open_interest'] for c in calls)
        total_put_oi = sum(p['open_interest'] for p in puts)
        pcr_oi = total_put_oi / total_call_oi if total_call_oi > 0 else 0.0

        total_call_volume = sum(c['volume'] for c in calls)
        total_put_volume = sum(p['volume'] for p in puts)
        pcr_volume = total_put_volume / total_call_volume if total_call_volume > 0 else 0.0

        # Find ATM strike
        atm_strike = min(calls, key=lambda x: abs(x['strike_price'] - underlying_value))['strike_price'] if calls else 0

        return {
            'underlying': underlying.upper(),
            'expiry_date': self._format_expiry_date(nearest_expiry),
            'underlying_price': underlying_value,
            'atm_strike': atm_strike,
            'pcr_oi': pcr_oi,
            'pcr_volume': pcr_volume,
            'calls': calls,
            'puts': puts
        }

    def _format_expiry_date(self, nse_date: str) -> str:
        """Convert NSE date format to YYYY-MM-DD"""
        try:
            # NSE format: "28-Dec-2024" or similar
            dt = datetime.strptime(nse_date, "%d-%b-%Y")
            return dt.strftime("%Y-%m-%d")
        except:
            return nse_date

    def fetch_and_store_chain(self, underlying: str) -> bool:
        """Fetch option chain from NSE and store in database"""
        try:
            chain_data = self.fetch_option_chain(underlying)

            if not chain_data:
                return False

            # Store calls
            for call in chain_data['calls']:
                insert_option_contract(call)

            # Store puts
            for put in chain_data['puts']:
                insert_option_contract(put)

            # Add expiry
            add_expiry(
                chain_data['underlying'],
                chain_data['expiry_date'],
                'weekly' if 'FIN' in underlying or 'BANK' in underlying else 'monthly'
            )

            # Update chain metadata
            update_option_chain_metadata(
                chain_data['underlying'],
                chain_data['expiry_date'],
                chain_data['underlying_price'],
                chain_data['atm_strike'],
                chain_data['pcr_oi'],
                chain_data['pcr_volume']
            )

            print(f"✅ Stored {len(chain_data['calls'])} calls and {len(chain_data['puts'])} puts for {underlying}")
            return True

        except Exception as e:
            print(f"Error storing chain data: {e}")
            return False

    def get_indices_list(self) -> List[str]:
        """Get list of available indices with options"""
        return list(self.SYMBOL_MAP.keys())


# ==================== Mock Provider (for testing) ====================

class MockOptionsProvider:
    """Mock options provider for testing"""

    def fetch_option_chain(self, underlying: str, expiry_date: str = None) -> Dict:
        """Generate mock option chain"""

        if expiry_date is None:
            expiry_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")

        # Mock underlying price
        underlying_prices = {
            'NIFTY': 21500.0,
            'BANKNIFTY': 46500.0,
            'FINNIFTY': 20000.0
        }

        underlying_price = underlying_prices.get(underlying.upper(), 20000.0)

        # Generate strikes (15 above and below ATM)
        atm_strike = round(underlying_price / 100) * 100
        strikes = [atm_strike + (i * 100) for i in range(-15, 16)]

        calls = []
        puts = []

        for strike in strikes:
            # Mock call data
            distance = strike - underlying_price
            call_price = max(5, underlying_price - strike + 50) if strike < underlying_price else max(5, 100 / (1 + abs(distance)/100))

            call = {
                'symbol': f"{underlying}{expiry_date.replace('-', '')}{strike}CE",
                'underlying': underlying.upper(),
                'option_type': 'CE',
                'strike_price': strike,
                'expiry_date': expiry_date,
                'exchange': 'NSE',
                'lot_size': 50 if underlying.upper() == 'NIFTY' else 25,
                'last_price': call_price,
                'bid_price': call_price - 2,
                'ask_price': call_price + 2,
                'bid_qty': 500,
                'ask_qty': 500,
                'volume': int(10000 * (1 - abs(distance) / 1000)),
                'open_interest': int(50000 * (1 - abs(distance) / 1500)),
                'delta': max(0, min(1, (underlying_price - strike) / 500 + 0.5)),
                'gamma': 0.001,
                'theta': -5.0,
                'vega': 15.0,
                'iv': 15.0 + abs(distance) / 100
            }
            calls.append(call)

            # Mock put data
            put_price = max(5, strike - underlying_price + 50) if strike > underlying_price else max(5, 100 / (1 + abs(distance)/100))

            put = {
                'symbol': f"{underlying}{expiry_date.replace('-', '')}{strike}PE",
                'underlying': underlying.upper(),
                'option_type': 'PE',
                'strike_price': strike,
                'expiry_date': expiry_date,
                'exchange': 'NSE',
                'lot_size': 50 if underlying.upper() == 'NIFTY' else 25,
                'last_price': put_price,
                'bid_price': put_price - 2,
                'ask_price': put_price + 2,
                'bid_qty': 500,
                'ask_qty': 500,
                'volume': int(10000 * (1 - abs(distance) / 1000)),
                'open_interest': int(50000 * (1 - abs(distance) / 1500)),
                'delta': max(-1, min(0, -(strike - underlying_price) / 500 - 0.5)),
                'gamma': 0.001,
                'theta': -5.0,
                'vega': 15.0,
                'iv': 15.0 + abs(distance) / 100
            }
            puts.append(put)

        total_call_oi = sum(c['open_interest'] for c in calls)
        total_put_oi = sum(p['open_interest'] for p in puts)
        pcr_oi = total_put_oi / total_call_oi if total_call_oi > 0 else 1.0

        return {
            'underlying': underlying.upper(),
            'expiry_date': expiry_date,
            'underlying_price': underlying_price,
            'atm_strike': atm_strike,
            'pcr_oi': pcr_oi,
            'pcr_volume': 1.1,
            'calls': calls,
            'puts': puts
        }

    def fetch_and_store_chain(self, underlying: str, expiry_date: str = None) -> bool:
        """Fetch mock chain and store"""
        try:
            chain_data = self.fetch_option_chain(underlying, expiry_date)

            # Store calls
            for call in chain_data['calls']:
                insert_option_contract(call)

            # Store puts
            for put in chain_data['puts']:
                insert_option_contract(put)

            # Add expiry
            add_expiry(chain_data['underlying'], chain_data['expiry_date'], 'weekly')

            # Update chain metadata
            update_option_chain_metadata(
                chain_data['underlying'],
                chain_data['expiry_date'],
                chain_data['underlying_price'],
                chain_data['atm_strike'],
                chain_data['pcr_oi'],
                chain_data['pcr_volume']
            )

            print(f"✅ Stored mock {len(chain_data['calls'])} calls and {len(chain_data['puts'])} puts for {underlying}")
            return True

        except Exception as e:
            print(f"Error storing mock chain: {e}")
            return False


if __name__ == "__main__":
    # Test with mock provider
    print("Testing Mock Options Provider...")
    mock = MockOptionsProvider()

    # Fetch and store NIFTY options
    mock.fetch_and_store_chain('NIFTY')
    mock.fetch_and_store_chain('BANKNIFTY')

    print("\n✅ Mock option chains stored successfully!")
