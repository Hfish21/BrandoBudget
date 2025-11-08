#!/usr/bin/env python3
"""
YNAB to Google Sheets Sync

Single script that syncs your YNAB budget data to Google Sheets.
Reads credentials from .env file.

Usage:
    python sync_ynab.py
    or
    ./sync_ynab.py
"""

import os
import sys
import json
import requests
from datetime import datetime
from typing import Dict, List, Optional

# Try to load .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# YNAB API base URL
YNAB_API_BASE = "https://api.ynab.com/v1"

# Google Sheets imports
try:
    import gspread
    from google.oauth2.service_account import Credentials as ServiceAccountCredentials
except ImportError:
    print("Error: Missing required packages. Run: pip install -r requirements.txt")
    sys.exit(1)


def format_currency(amount_millidollars: int) -> float:
    """Convert YNAB millidollars to dollars."""
    return amount_millidollars / 1000.0


class YNABClient:
    """Client for YNAB API."""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    
    def _make_request(self, endpoint: str) -> Dict:
        """Make a request to the YNAB API."""
        url = f"{YNAB_API_BASE}{endpoint}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_budgets(self) -> List[Dict]:
        """Get all budgets."""
        data = self._make_request("/budgets")
        return data.get("data", {}).get("budgets", [])
    
    def get_budget_id_by_name(self, budget_name: str) -> Optional[str]:
        """Get budget ID by name."""
        budgets = self.get_budgets()
        for budget in budgets:
            if budget.get("name") == budget_name:
                return budget.get("id")
        return None
    
    def get_budget(self, budget_id: str) -> Dict:
        """Get a specific budget."""
        data = self._make_request(f"/budgets/{budget_id}")
        return data.get("data", {}).get("budget", {})
    
    def get_accounts(self, budget_id: str) -> List[Dict]:
        """Get all accounts for a budget."""
        data = self._make_request(f"/budgets/{budget_id}/accounts")
        return data.get("data", {}).get("accounts", [])
    
    def get_categories(self, budget_id: str) -> List[Dict]:
        """Get all categories for a budget."""
        data = self._make_request(f"/budgets/{budget_id}/categories")
        return data.get("data", {}).get("category_groups", [])


def authenticate_google_sheets():
    """Authenticate with Google Sheets using service account."""
    SERVICE_ACCOUNT_FILE = 'service_account.json'
    
    if not os.path.exists(SERVICE_ACCOUNT_FILE):
        print(f"✗ Error: {SERVICE_ACCOUNT_FILE} not found")
        print("You need a Google service account JSON file.")
        print("See README.md for setup instructions.")
        return None
    
    try:
        # Check if it's a service account file
        with open(SERVICE_ACCOUNT_FILE, 'r') as f:
            data = json.load(f)
            if data.get('type') != 'service_account':
                print("✗ Error: Invalid service account file")
                return None
            
            sa_email = data.get('client_email', 'unknown')
        
        creds = ServiceAccountCredentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE,
            scopes=[
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
        )
        client = gspread.authorize(creds)
        
        print(f"✓ Authenticated with service account: {sa_email}")
        print(f"\n⚠ IMPORTANT: Share your Google Sheet with this email:")
        print(f"   {sa_email}")
        
        return client
    except Exception as e:
        print(f"✗ Error authenticating: {e}")
        return None


def get_sheet_by_name(client, sheet_name: str):
    """Open a Google Sheet by name."""
    try:
        sheet = client.open(sheet_name)
        print(f"✓ Opened sheet: {sheet_name}")
        return sheet
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"✗ Error: Sheet '{sheet_name}' not found")
        print("Make sure the sheet exists and is shared with the service account email.")
        return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None


def sync_ynab_to_sheets():
    """Main sync function."""
    print("=" * 70)
    print("YNAB to Google Sheets Sync")
    print("=" * 70)
    
    # Get YNAB token from .env
    ynab_token = os.getenv("YNAB_ACCESS_TOKEN")
    if not ynab_token:
        print("\n✗ Error: YNAB_ACCESS_TOKEN not found in .env file")
        print("\nPlease add it to your .env file:")
        print("  YNAB_ACCESS_TOKEN=your_token_here")
        print("\nGet your token at: https://app.youneedabudget.com/settings/developer")
        sys.exit(1)
    
    # Get sheet name from .env
    sheet_name = os.getenv("GOOGLE_SHEET_NAME", "brando-budget-test")
    budget_name = os.getenv("YNAB_BUDGET_NAME")  # Optional
    
    # Initialize YNAB client
    print("\n1. Connecting to YNAB...")
    try:
        ynab = YNABClient(ynab_token)
        print("   ✓ Connected to YNAB API")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        sys.exit(1)
    
    # Get budgets
    print("\n2. Fetching budgets...")
    try:
        budgets = ynab.get_budgets()
        if not budgets:
            print("   ✗ No budgets found")
            sys.exit(1)
        
        print(f"   ✓ Found {len(budgets)} budget(s)")
        
        # Get budget ID
        if budget_name:
            budget_id = ynab.get_budget_id_by_name(budget_name)
            if not budget_id:
                print(f"   ✗ Budget '{budget_name}' not found")
                print(f"   Available: {[b.get('name') for b in budgets]}")
                sys.exit(1)
        else:
            budget_id = budgets[0].get("id")
            budget_name = budgets[0].get("name")
        
        print(f"   Using budget: {budget_name}")
        
    except Exception as e:
        print(f"   ✗ Error: {e}")
        sys.exit(1)
    
    # Get budget details
    print("\n3. Fetching budget details...")
    try:
        budget = ynab.get_budget(budget_id)
        print("   ✓ Budget details retrieved")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        sys.exit(1)
    
    # Authenticate with Google Sheets
    print("\n4. Authenticating with Google Sheets...")
    gs_client = authenticate_google_sheets()
    if not gs_client:
        sys.exit(1)
    
    # Open sheet
    print(f"\n5. Opening Google Sheet: {sheet_name}...")
    spreadsheet = get_sheet_by_name(gs_client, sheet_name)
    if not spreadsheet:
        sys.exit(1)
    
    worksheet = spreadsheet.sheet1
    
    # Write budget summary
    print("\n6. Writing budget data...")
    try:
        summary_data = [
            ["YNAB Budget Data", ""],
            ["Last Updated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            ["Budget Name", budget_name],
            ["Last Modified", budget.get("last_modified_on", "N/A")],
            ["First Month", budget.get("first_month", "N/A")],
            ["Last Month", budget.get("last_month", "N/A")],
            ["", ""],
        ]
        worksheet.update(range_name="A1", values=summary_data)
        print("   ✓ Budget summary written")
    except Exception as e:
        print(f"   ✗ Error writing summary: {e}")
        sys.exit(1)
    
    # Write accounts
    try:
        print("\n7. Writing accounts...")
        accounts = ynab.get_accounts(budget_id)
        
        accounts_data = [
            ["Accounts", "", "", ""],
            ["Name", "Type", "Balance", "On Budget"]
        ]
        
        for account in accounts:
            balance = format_currency(account.get("balance", 0))
            accounts_data.append([
                account.get("name", ""),
                account.get("type", ""),
                f"${balance:,.2f}",
                "Yes" if account.get("on_budget", False) else "No"
            ])
        
        worksheet.update(range_name="A9", values=accounts_data)
        print(f"   ✓ Wrote {len(accounts)} accounts")
    except Exception as e:
        print(f"   ✗ Error writing accounts: {e}")
        sys.exit(1)
    
    # Write categories
    try:
        print("\n8. Writing categories...")
        category_groups = ynab.get_categories(budget_id)
        
        start_row = 9 + len(accounts) + 3
        
        categories_data = [
            ["Categories", "", "", "", ""],
            ["Category Group", "Category", "Target Amount", "Activity", "Available"]
        ]
        
        for group in category_groups:
            group_name = group.get("name", "")
            if group_name.startswith("Hidden"):
                continue
            
            for category in group.get("categories", []):
                target_amount = category.get("goal_target", 0)
                target = format_currency(target_amount)
                activity = format_currency(category.get("activity", 0))
                available = format_currency(category.get("balance", 0))
                
                categories_data.append([
                    group_name,
                    category.get("name", ""),
                    f"${target:,.2f}" if target_amount > 0 else "",
                    f"${activity:,.2f}",
                    f"${available:,.2f}"
                ])
        
        worksheet.update(range_name=f"A{start_row}", values=categories_data)
        print(f"   ✓ Wrote {len(categories_data) - 2} categories")
    except Exception as e:
        print(f"   ✗ Error writing categories: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 70)
    print("✓ Sync complete! Check your Google Sheet.")
    print("=" * 70)


if __name__ == "__main__":
    sync_ynab_to_sheets()
