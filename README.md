# YNAB to Google Sheets Sync

This tool automatically syncs your YNAB (You Need A Budget) budget data to a Google Sheet. Perfect for tracking your budget in a spreadsheet!

## What You Need

1. A YNAB account
2. A Google account
3. A Google Sheet (we'll create one or use an existing one)

## Setup (One-Time)

### Step 1: Get Your YNAB Token

1. Go to https://app.youneedabudget.com/settings/developer
2. Sign in to your YNAB account
3. Click **"New Token"**
4. Give it a name (like "Budget Sync")
5. Click **"Generate Token"**
6. **Copy the token immediately** - you won't be able to see it again!

### Step 2: Set Up Google Sheets Access

1. Go to https://console.cloud.google.com/
2. Sign in with your Google account
3. Click the project dropdown at the top and create a new project (or select an existing one)
4. Go to **"APIs & Services"** → **"Library"**
5. Search for **"Google Sheets API"** and click **"Enable"**
6. Go to **"APIs & Services"** → **"Credentials"**
7. Click **"+ CREATE CREDENTIALS"** → **"Service account"**
8. Enter a name (like "budget-sync") and click **"CREATE AND CONTINUE"**
9. Click **"CONTINUE"** (skip role assignment)
10. Click **"DONE"** (skip user access)
11. Click on the service account you just created
12. Go to the **"KEYS"** tab
13. Click **"ADD KEY"** → **"Create new key"**
14. Select **"JSON"** and click **"CREATE"**
15. The file will download - **save it as `service_account.json`** in this folder

### Step 3: Create Your Google Sheet

1. Go to https://sheets.google.com
2. Create a new spreadsheet (or use an existing one)
3. Name it something like "My Budget" (remember this name!)
4. **Important:** Click the **"Share"** button (top right)
5. Find the email address in your `service_account.json` file (look for `"client_email"`)
6. Add that email address and give it **"Editor"** permissions
7. Click **"Send"** (you can uncheck "Notify people" if you want)

### Step 4: Configure the Script

1. Open the `.env` file in this folder
2. Add your YNAB token:
   ```
   YNAB_ACCESS_TOKEN=paste_your_token_here
   ```
3. Add your Google Sheet name:
   ```
   GOOGLE_SHEET_NAME=My Budget
   ```
   (Use the exact name of your Google Sheet)

### Step 5: Install Dependencies

Open Terminal (or Command Prompt) and run:

```bash
pip install -r requirements.txt
```

Or if that doesn't work:

```bash
python3 -m pip install -r requirements.txt
```

## Using the Script

Once everything is set up, just run:

```bash
python sync_ynab.py
```

Or if you made it executable:

```bash
./sync_ynab.py
```

The script will:
1. Connect to your YNAB account
2. Get your budget data
3. Write it to your Google Sheet

You'll see progress messages as it works. When it's done, check your Google Sheet - your budget data will be there!

## What Gets Synced

- **Budget Summary**: Budget name, dates, last modified time
- **Accounts**: All your accounts with current balances
- **Categories**: All your budget categories with:
  - Target amounts (your goals)
  - Activity (money spent/earned)
  - Available balance

## Troubleshooting

### "YNAB_ACCESS_TOKEN not found"
- Make sure you created a `.env` file
- Make sure it has `YNAB_ACCESS_TOKEN=your_token` in it
- Make sure there are no spaces around the `=` sign

### "service_account.json not found"
- Make sure you downloaded the JSON file from Google Cloud Console
- Make sure it's named exactly `service_account.json`
- Make sure it's in the same folder as `sync_ynab.py`

### "Sheet not found"
- Make sure the sheet name in `.env` matches exactly (case-sensitive)
- Make sure you shared the sheet with the service account email
- The email is shown when you run the script

### "Permission denied"
- Make sure you shared your Google Sheet with the service account email
- Make sure you gave it "Editor" permissions (not just "Viewer")

### "Module not found" errors
- Run: `pip install -r requirements.txt`
- Or: `python3 -m pip install -r requirements.txt`

## Running on Another Computer

1. Copy this entire folder to the other computer
2. Make sure Python 3 is installed
3. Run `pip install -r requirements.txt`
4. Copy your `.env` file and `service_account.json` file
5. Run `python sync_ynab.py`

That's it! The script will work the same way.

## Questions?

If you run into issues:
1. Check that all the setup steps were completed
2. Make sure your `.env` file has the correct values
3. Make sure `service_account.json` is in the folder
4. Make sure your Google Sheet is shared with the service account
