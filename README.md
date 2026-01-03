# Amazon Affiliate Report Analyzer

A powerful web application that analyzes Amazon affiliate sales data and creates comprehensive reports with intelligent product name normalization to group variations together.

## Features

- **Intelligent Product Normalization**: Automatically groups product variations by removing colors, sizes, flavors, shades, specifications, and other attributes
- **Comprehensive Reporting**: Year overview plus 12 monthly breakdowns
- **Easy-to-Use Interface**: Simple drag-and-drop file upload, no coding required
- **Detailed Statistics**: View total orders, revenue, unique products, and normalization success rate
- **Excel Export**: Download analyzed reports in Excel format with multiple tabs

## How It Works

1. Upload your Amazon affiliate Excel file (Fee-Orders sheet)
2. The app automatically normalizes product names to group variations
3. Generate reports showing top products by category
4. Download the analyzed Excel file with Year Overview and monthly tabs

### Product Normalization Examples

**Before:**
- "L'Oréal True Match Lumi Glotion, Shade: Deep, 1.35 fl. Oz"
- "L'Oréal True Match Lumi Glotion, Shade: Light"

**After:**
- "L'Oréal True Match Lumi Glotion" (grouped together)

**More Examples:**
- "Amazon eGift Card - Candy Canes (Animated)" → "Amazon eGift Card"
- "Nike Running Shoes US10 Black" → "Nike Running Shoes"
- "TCL 55-Inch Q6 QLED 4K Smart TV" → "TCL 55-Inch Q6"

## Input File Requirements

Your Excel file should have a sheet named **"Fee-Orders"** with these columns:
- Category
- Name
- ASIN
- Date
- Qty
- Price($)

## Output

The generated Excel file contains:
- **Year Overview**: Top 60 products per category for the entire year
- **Monthly Tabs**: 12 tabs (one per month) with top 60 products per category
- **Columns**: Rank, Category, Normalized Product Name, Example Original Name, Example ASIN, Total Quantity, Total Revenue ($)

## Deployment

This app is deployed on Streamlit Community Cloud and is free to use.

## Local Installation

If you want to run this locally:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Technologies Used

- Python 3.9+
- Streamlit
- Pandas
- OpenPyXL

## License

Free to use and modify for personal and commercial purposes.

---

**Created with Claude Code**
