#!/usr/bin/env python3
"""
CAC (Customer Acquisition Cost) Calculator

Calculate blended and channel-specific CAC for marketing campaigns.
Supports multiple time periods and channel breakdowns.
"""

import argparse
import json
import sys
from typing import Dict, List

def calculate_cac(total_spend: float, customers_acquired: int) -> float:
    """Calculate basic CAC"""
    if customers_acquired == 0:
        return 0.0
    return round(total_spend / customers_acquired, 2)

def calculate_channel_cac(channel_data: List[Dict]) -> Dict:
    """
    Calculate CAC per channel
    
    Args:
        channel_data: List of dicts with 'channel', 'spend', 'customers' keys
        
    Returns:
        Dict with channel CAC breakdown and blended CAC
    """
    results = {}
    total_spend = 0
    total_customers = 0
    
    for channel in channel_data:
        name = channel['channel']
        spend = channel['spend']
        customers = channel['customers']
        
        cac = calculate_cac(spend, customers)
        results[name] = {
            'spend': spend,
            'customers': customers,
            'cac': cac
        }
        
        total_spend += spend
        total_customers += customers
    
    results['blended'] = {
        'total_spend': total_spend,
        'total_customers': total_customers,
        'blended_cac': calculate_cac(total_spend, total_customers)
    }
    
    return results

def print_results(results: Dict):
    """Pretty print CAC results"""
    print("\n" + "="*60)
    print("CAC CALCULATION RESULTS")
    print("="*60 + "\n")
    
    for channel, data in results.items():
        if channel == 'blended':
            print("-"*60)
            print(f"BLENDED CAC")
            print(f"  Total Spend: ${data['total_spend']:,.2f}")
            print(f"  Total Customers: {data['total_customers']:,}")
            print(f"  Blended CAC: ${data['blended_cac']:,.2f}")
        else:
            print(f"{channel.upper()}")
            print(f"  Spend: ${data['spend']:,.2f}")
            print(f"  Customers: {data['customers']:,}")
            print(f"  CAC: ${data['cac']:,.2f}")
            print()

# Example data used in demo mode (no --file given)
EXAMPLE_DATA = [
    {'channel': 'LinkedIn Ads', 'spend': 15000, 'customers': 10},
    {'channel': 'Google Search', 'spend': 12000, 'customers': 20},
    {'channel': 'SEO/Organic', 'spend': 5000, 'customers': 15},
    {'channel': 'Partnerships', 'spend': 3000, 'customers': 5},
]

def load_channel_data(path: str) -> List[Dict]:
    """
    Load channel data from a JSON file (or stdin when path is '-').

    Expected shape: a list of objects with 'channel' (str), 'spend' (number),
    and 'customers' (number) keys.
    """
    try:
        if path == '-':
            raw = json.load(sys.stdin)
        else:
            with open(path, encoding='utf-8') as f:
                raw = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"Error reading channel data from {path}: {e}")

    if not isinstance(raw, list) or not raw:
        sys.exit("Error: channel data must be a non-empty JSON array of objects")

    for i, entry in enumerate(raw):
        if not isinstance(entry, dict):
            sys.exit(f"Error: entry {i} is not an object: {entry!r}")
        missing = [k for k in ('channel', 'spend', 'customers') if k not in entry]
        if missing:
            sys.exit(f"Error: entry {i} is missing key(s): {', '.join(missing)}")
        if not isinstance(entry['spend'], (int, float)) or entry['spend'] < 0:
            sys.exit(f"Error: entry {i} has invalid 'spend': {entry['spend']!r}")
        if not isinstance(entry['customers'], (int, float)) or entry['customers'] < 0:
            sys.exit(f"Error: entry {i} has invalid 'customers': {entry['customers']!r}")

    return raw

def main():
    parser = argparse.ArgumentParser(
        description="Calculate blended and channel-specific CAC.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Channel data JSON shape:\n'
               '  [{"channel": "LinkedIn Ads", "spend": 15000, "customers": 10}, ...]\n\n'
               'Examples:\n'
               '  calculate_cac.py                       # demo mode with example data\n'
               '  calculate_cac.py --file channels.json  # read channel data from a file\n'
               '  cat channels.json | calculate_cac.py --file -   # read from stdin\n'
               '  calculate_cac.py --file channels.json --json    # machine-readable output')
    parser.add_argument('--file', metavar='PATH',
                        help="JSON file with channel data, or '-' for stdin. "
                             "Omit to run demo mode with example data.")
    parser.add_argument('--json', action='store_true',
                        help='Output results as JSON instead of formatted text')
    args = parser.parse_args()

    if args.file:
        channel_data = load_channel_data(args.file)
    else:
        channel_data = EXAMPLE_DATA
        if not args.json:
            print("Marketing CAC Calculator")
            print("Demo mode: using example data (pass --file <json> for your own)\n")

    results = calculate_channel_cac(channel_data)

    if args.json:
        print(json.dumps(results, indent=2))
        return

    print_results(results)

    # CAC benchmarks
    print("\n" + "="*60)
    print("B2B SAAS BENCHMARKS (Series A)")
    print("="*60)
    print("LinkedIn Ads:   $150-$400")
    print("Google Search:  $80-$250")
    print("SEO/Organic:    $50-$150")
    print("Partnerships:   $100-$300")
    print("Blended Target: <$300")

if __name__ == "__main__":
    main()
