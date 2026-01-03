"""
Amazon Affiliate Report Analyzer - Web Application
===================================================

A simple web interface for analyzing Amazon affiliate sales data.
Upload your report, and get a comprehensive analysis with product normalization.

Built with Streamlit
"""

import streamlit as st
import pandas as pd
import re
from datetime import datetime
import io

# Set page config
st.set_page_config(
    page_title="Amazon Affiliate Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Reuse the normalization function from the standalone script
def normalize_product_name(name):
    """Normalize product names by removing color, size, and other attribute variations."""
    if pd.isna(name):
        return name

    normalized = str(name)

    # Size patterns
    size_patterns = [
        r'\b(Small|Medium|Large|X-Large|XX-Large|XXX-Large|XL|XXL|XXXL|XS|S|M|L)\b',
        r'\b(Twin|Full|Queen|King|California King)\b',
        r'\b(Size:?\s*\w+)',
        r'\b\d+(\.\d+)?\s*(oz|ounce|ounces|ml|mL|milliliter|liter|L|lb|pound|g|gram|kg|kilogram|inch|inches|in|ft|feet|cm|centimeter|meter|m)\b',
        r'\bUS\d+(\.\d+)?\b',
        r'\b\d+(\.\d+)?\s*Wide\b',
        r'\b\d+\s*x\s*\d+\s*gr\b',
        r'\.\s*Bag\b',
    ]

    quantity_patterns = [
        r'\b\d+\s*(pack|Pack|PACK|pcs|piece|pieces|count|Count|ct|camera|cameras|item|items|system)\b',
        r'\b(Single|Double|Triple|Quad)\s*(pack|Pack)\b',
        r'\b\d+\s*-\s*(camera|pack|piece|item)',
        r'—\s*\d+\s*(camera|pack|piece|item)',
    ]

    shade_patterns = [
        r'Shade:\s*\w+',
        r'\bShade\s+\d+[A-Z]*\b',
        r'\b(Fair|Light|Medium|Deep|Dark|Tan|Nude|Natural|Warm|Cool|Neutral)\b',
        r'\b(Sheer|Matte|Satin|Glossy|Shimmer|Glitter|Metallic)\b',
    ]

    color_patterns = [
        r'\b(Black|White|Red|Blue|Green|Yellow|Orange|Purple|Pink|Brown|Gray|Grey|Silver|Gold|Beige|Navy|Maroon|Teal|Turquoise|Violet|Indigo|Cream|Ivory|Tan|Khaki|Charcoal|Burgundy|Rose|Coral|Mint|Lavender|Peach|Aqua|Magenta|Crimson|Emerald|Sapphire|Ruby|Bronze|Copper|Platinum|Clear|Transparent)\b',
        r'\b(Multicolor|Multi-color|Multicolored|Multi-colored|Rainbow)\b',
    ]

    # Gift cards
    if 'gift card' in normalized.lower() or 'egift' in normalized.lower():
        normalized = re.sub(r'\s+-\s+.*$', '', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'for any amount.*$', '', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'\s+Balance Reload.*$', '', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'in a \d{4}.*$', '', normalized, flags=re.IGNORECASE)

    # Food/beverage
    food_keywords = ['protein powder', 'edamame', 'snack', 'salt', 'candy', 'chocolate', 'packets']
    if any(keyword in normalized.lower() for keyword in food_keywords):
        flavor_patterns = [
            r'\b(Lightly Salted|Dill Pickle|Nachos|Salt & Vinegar|Sriracha|BBQ|Barbecue)\b',
            r'\b(Chocolate|Vanilla|Strawberry|Mocha|Peanut|Caramel|Coffee|Mint)\b',
            r'\b(Mango Passion Fruit|Strawberry Hibiscus|Berry|Citrus|Lemon|Lime)\b',
            r'\b(Fine Grind|Natural Grain Crystals|Coarse|Medium)\b',
            r'\bTasty\b',
            r'\bPrepared in (Canada|USA|Mexico)\b',
        ]
        for flavor in flavor_patterns:
            normalized = re.sub(flavor, '', normalized, flags=re.IGNORECASE)

        food_descriptors = [
            r'\b(High Protein|Low Calorie|Low Sodium|Low Sugar|Sugar-Free|No Added Sugar)\b',
            r'\b(Healthy|Crunchy|Roasted|Plant Based?|Plant-Based?)\b',
            r'\b(For Adults & Kids|Vegan|Non-GMO|Dairy-free|Gluten-free|Soy-free)\b',
            r'\b(100% Natural|Nothing Artificial|Organic|Pure & Organic|Authentic)\b',
            r'\b(Single Serve Packs?|Resealable bag|Party Size)\b',
            r'\bwith Apple Cider Vinegar\b',
            r'\b\d+-Year War\w*\b',
        ]
        for descriptor in food_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        parts = normalized.split(',')
        if len(parts) > 1:
            normalized = parts[0].strip()

    # Furniture
    furniture_keywords = ['table', 'chair', 'sofa', 'couch', 'desk', 'bed', 'mattress', 'furniture', 'patio']
    if any(keyword in normalized.lower() for keyword in furniture_keywords):
        furniture_descriptors = [
            r'\b(Outdoor|Indoor|Patio|Porch|Garden)\b',
            r'\b(Umbrella Hole|with Umbrella Hole)\b',
            r'\b(Durable|Modern|Contemporary|Traditional|Rustic)\b',
            r'\b(Plastic-Concrete|Plastic-Stone|Composite|PE Rattan|Wicker)\s*(Material)?\b',
            r'\b(Easy Assembly|Tool-Free)\b',
            r'\b(Coffee|Side|End|Dining)\s*(Table)?\b',
            r'\b(Tea|Gel|Foam|Memory Foam|Cooling)\s*(Infused)?\b',
            r'\b(Tea Cooling Gel Memory Foam|Tea Infused Memory Foam|Memory Foam)\b',
            r'\b(CertiPUR-US Certified|Pressure Relief|Cool Sleep)\b',
            r'\bfor (Porch/Patio|Cool Sleep)\b',
            r'\bMattress in a Box\b',
            r'\b(Washable Cushions?|Tempered Glass Tabletop|Bistro Set|Conversation Set)\b',
        ]
        for descriptor in furniture_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        for sep in [' - ', ' | ', ',']:
            parts = normalized.split(sep)
            if len(parts) > 1:
                normalized = parts[0].strip()
                break

    # Home goods
    home_goods_keywords = ['rug', 'rugs', 'carpet', 'mat', 'runner', 'pillow', 'cushion', 'curtain',
                          'blanket', 'throw', 'duvet', 'comforter', 'sheet', 'rug pad']
    if any(keyword in normalized.lower() for keyword in home_goods_keywords):
        home_descriptors = [
            r'\b\d+x\d+\b', r'\b\d+X\d+\b',
            r'\b(Washable|Machine Washable|Non Slip|Non-Slip|Soft|Plush|Fluffy)\b',
            r'\b(Vintage|Boho|Retro|Modern|Contemporary|Traditional|Farmhouse|Rustic|Distressed)\b',
            r'\b(Thin|Thick|Accent|Foldable|3D)\b',
            r'\b(Floral|Geometric|Abstract|Solid|Striped|Taupe|Beige)\s*(Print|Pattern)?\b',
            r'\bfor (Living Room|Bedroom|Kitchen|Dining Room|Bedrooms|Home|Hardwood Floors)\b',
            r'\b(Indoor|Outdoor|Under|Anti Curling)\b',
            r'\b(Area|Living Room|Bedroom|Kitchen|Dining Room)\s+(Rug|Carpet|Mat)\b',
            r'\b(Floor Cover|Room Decor|No Damage|Carpet Tape)\b',
            r'\b(Gripper|Grippers)\s*(for (Hardwood Floors|Rug))?\b',
            r'"Vacuum TECH"', r'- New Materials to', r': Keep Your Rug\s*\w*$',
        ]
        for descriptor in home_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        normalized = re.sub(r'\b(\w+)(\s+\1)+\b', r'\1', normalized, flags=re.IGNORECASE)

        for product_type in ['Rug', 'Rugs', 'Carpet', 'Mat', 'Runner', 'Pillow', 'Cushion', 'Stair-Treads']:
            if product_type.lower() in normalized.lower():
                match = re.search(rf'\b{product_type}\b', normalized, re.IGNORECASE)
                if match:
                    normalized = normalized[:match.end()]
                    break

        normalized = re.sub(r'\b(Rug|Carpet|Mat)\s+(Rug|Carpet|Mat).*$', r'\1', normalized, flags=re.IGNORECASE)

        parts = normalized.split(',')
        if len(parts) > 1:
            normalized = parts[0].strip()

        parts = normalized.split('-')
        if len(parts) > 2:
            normalized = '-'.join(parts[:2]).strip()

    # Electronics
    electronics_keywords = ['tv', 'smart tv', 'television', 'monitor', 'display']
    if any(keyword in normalized.lower() for keyword in electronics_keywords):
        electronics_descriptors = [
            r'\b\d+-Inch (Class|Screen)?\b',
            r'\b(4K|UHD|HD|Full HD|QLED|OLED|LED|LCD|Plasma)\b',
            r'\b(Dolby Vision|Dolby Atmos|HDR|HDR10|HDR PRO\+|Vision HDR)\b',
            r'\b(with )?(Fire TV|Google TV|Roku TV|Apple TV)\b',
            r'\b(Smart TV|Smart)\b',
            r'\b(Alexa Built-in|Apple Airplay|Voice Remote|with Voice Remote)\b',
            r'\b(Compatibility|Streaming|Enhanced Gaming|Game Accelerator)\b',
            r'\b\(\d+[A-Z]\d+[A-Z\-]+,?\s*\d{4}\s*Model\)\b',
            r'\b\d{4}\s*Model\b',
            r',\s*\d{4}\s*Model',
        ]
        for descriptor in electronics_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        tv_pattern = r'(\w+\s+\d+-Inch\s+[A-Z]\d+[A-Z]?)\s+.*'
        match = re.match(tv_pattern, normalized, re.IGNORECASE)
        if match:
            normalized = match.group(1)

        parts = normalized.split(',')
        if len(parts) > 1:
            normalized = parts[0].strip()

    # Appliances
    appliance_keywords = ['vacuum', 'cleaner', 'blender', 'mixer', 'toaster', 'coffee maker',
                         'air fryer', 'microwave', 'fan', 'heater', 'humidifier', 'purifier']
    if any(keyword in normalized.lower() for keyword in appliance_keywords):
        appliance_descriptors = [
            r'\b\d+[,\.]?\d*\s*(PRM|RPM|Motor)\b',
            r'\b\d+\s*(mAh|mAH|MAH)\s*(Battery)?\b',
            r'\b(Max|Up to)\s+\d+\s*(Mins|Minutes|Hours|Hrs)\s*(Runtime|Run Time)?\b',
            r'\b\d+\s*(Modes?|Speeds?|Settings?)\b',
            r'\b(Adjustable|Cordless|Rechargeable|Wireless)\b',
            r'\b(Stick|Handheld|Upright|Canister)\b',
            r'\b(Multi-Heads?|Multi Heads?|Washable Parts?)\b',
            r'\bfor Home\b',
        ]
        for descriptor in appliance_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        parts = normalized.split(',')
        if len(parts) > 1:
            normalized = parts[0].strip()

    # Jewelry
    jewelry_keywords = ['earrings', 'necklace', 'bracelet', 'ring', 'pendant', 'anklet', 'chain',
                       'hoops', 'studs', 'jewelry', 'jewellery']
    if any(keyword in normalized.lower() for keyword in jewelry_keywords):
        jewelry_descriptors = [
            r'\b(14K|18K|24K|10K|Sterling|Gold|Silver|Rose Gold|White Gold|Yellow Gold)\s*(Plated|Filled|Vermeil)?\b',
            r'\b(Steling)\b',
            r'\b\d+/\d+/\d+/\d+\s*MM\b',
            r'\b\d+\s*MM\b',
            r'\b(Hypoallergenic|Lightweight|Delicate|Chunky|Thick|Hollow|Tube)\b',
            r'\b(Post|Hoop|Stud)\b',
            r'\b(Ocean|Beach|Summer|Spring|Winter)\s*(Inspired|Themed|Style)?\b',
            r'\band Tone\b',
            r'\bwith\s+(Imitati\w*|Imitation|Faux|Simulated)',
            r'\b(Adjustable|Twisted)\b',
        ]
        for descriptor in jewelry_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        parts = normalized.split(',')
        if len(parts) > 1:
            normalized = parts[0].strip()

    # Clothing
    clothing_keywords = ['boots', 'shoes', 'sneakers', 'sandals', 'heels', 'flats', 'slippers', 'pumps',
                        'dress', 'shirt', 'blouse', 'top', 'sweater', 'hoodie', 'jacket', 'coat',
                        'pants', 'jeans', 'leggings', 'shorts', 'skirt', 'shapewear', 'bra', 'underwear',
                        'sunglasses', 'shades', 'slingback']
    if any(keyword in normalized.lower() for keyword in clothing_keywords):
        clothing_descriptors = [
            r'\b(Knee High|Knee-High|Tall|Long|Short|Ankle|Mid-Calf)\b',
            r'\b(Chunky|Block|Stiletto|Kitten|Wedge|Platform|Flat|Low)\s+(Heel|Heels)\b',
            r'\b(Square|Pointed|Round|Open|Closed)\s+Toe\b',
            r'\b(Faux|Genuine|Real|Vegan)\s+(Leather|Suede|Fur)\b',
            r'\b(Side|Back|Front)\s+(Zipper|Zip|Lace|Button)\b',
            r'\b(Winter|Summer|Spring|Fall|Fashion|Dress|Dressy|Casual|Formal|Party|Work|Office)\b',
            r'\bfor Women\b', r'\bfor Men\b', r'\bfor Woman\b', r'\bBooties\b',
            r'\b(Sleeveless|Long Sleeve|Short Sleeve)\b',
            r'\b(High Waisted|Low Waisted|Mid Rise|High Rise)\b',
            r'\b(Tummy Control|Body Shaper|Control Top)\b',
            r'\b(Seamless|Comfy|Comfortable)\b',
            r'\b(Girdle|Slimmer|Under Dress)\b',
            r'\b(Non Slip|Lightweight|Slip On|T-strap|Thong)\b',
            r'\b(Running|Walking|Tennis|Jogging|Sports|Workout|Fitness|Gym)\b',
            r'\b(Retro|Vintage|Oversized|70s|80s|90s|Trendy|Rectangle Style)\b',
            r'\b(UV400|Gradient)\b',
            r'\b202[0-9]\b',
            r'\b(Beach|Sandal for)\b',
            r'\b(Buffalo|Watch|Tartan|Gingham|Houndstooth|Herringbone)\s*Plaid\b',
            r'\b/(Buffalo|Watch|Tartan)\s+Plaid\b',
            r'\b(French Terry|Hooded|Tunic)\b',
            r'\b(Heather|Charcoal|Marl)\b',
            r'\b(Flannel|Fleece|Cotton|Polyester)\b',
            r'\b(Pajama|Sleepwear|Loungewear)\s+(Pant|Pants|Top|Set)\b',
        ]
        for descriptor in clothing_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        parts = normalized.split(',')
        if len(parts) > 1:
            normalized = parts[0].strip()

    # Beauty
    beauty_keywords = ['lotion', 'cream', 'serum', 'moisturizer', 'cleanser', 'shampoo', 'conditioner',
                       'foundation', 'concealer', 'mascara', 'lipstick', 'lip balm', 'gloss', 'primer', 'powder',
                       'highlighter', 'bronzer', 'blush', 'eyeshadow', 'eyeliner', 'brow', 'lip mask', 'lip treatment']
    if any(keyword in normalized.lower() for keyword in beauty_keywords):
        beauty_descriptors = [
            r'\bAward Winning\b', r'\bBest Selling\b',
            r'\b(Natural|Organic|Vegan|Cruelty-Free|Hypoallergenic|Dermatologist Tested|Clinically Proven)\b',
            r'\b(Glow|Glowing|Radiant|Luminous|Brightening|Nourishing|Hydrating|Moisturizing)\s+(Enhancer|Booster|Formula|Effect)',
            r'\bfor (Very\s+)?Dry (Lips|Skin)\b',
            r'\bfor Face & Body\b',
            r'\b(Instantly|Immediately)\s+(Hydrates|Illuminates|Brightens|Nourishes)',
            r'\bIlluminates Skin\b',
            r'\b(Tinted|Illuminating)\s+(Moisturizer|Formula)\b',
            r'\band Lotion for Face and Body\b',
            r'\bOvernight\s+(Treatment|Lip Treatment)\b',
            r'\bLip Sleeping\b',
            r'\b(Lip Mask|Lip Moisturizer)\b',
        ]
        for descriptor in beauty_descriptors:
            normalized = re.sub(descriptor, '', normalized, flags=re.IGNORECASE)

        normalized = re.sub(r'\s+-\s+.*$', '', normalized)

        parts = normalized.split(',')
        if len(parts) > 1:
            normalized = parts[0].strip()

        normalized = re.sub(r'\s+(and|&)\s+$', '', normalized)

    # Design patterns
    design_patterns = [
        r'\(Animated\)', r'\(Unwrap\)', r'\(.*?design\)', r'\(.*?pattern\)',
        r'-\s*(Candy Canes|Snowflake|Balloons|Bright Balloons|Amazon Logo|Hearts|Stars|Flowers|Floral|Stripes|Striped|Polka Dot|Plaid|Checkered|Animal Print|Leopard|Zebra|Camo|Camouflage)',
        r'in a (Gift Box|Mini Envelope|Greeting Card|Premium Box)',
        r'\b(Festive|Holiday|Christmas|Halloween|Easter|Valentine|Birthday|Celebration)\s+(Trees|Design|Pattern|Theme|Style)',
    ]

    # Variant patterns
    variant_patterns = [
        r'\([A-Z]{2,}\)',
        r'\s+[A-Z]\d{2,}$',
        r',\s*\d+(\.\d+)?\s*,',
        r',\s*[A-Z]{2}[A-Z0-9]+\s*$',
        r',\s*Pu\s*,',
        r',\s*[A-Z][a-z]?\s*,',
    ]

    # Apply all patterns
    all_patterns = size_patterns + quantity_patterns + shade_patterns + color_patterns + design_patterns + variant_patterns
    for pattern in all_patterns:
        normalized = re.sub(pattern, '', normalized, flags=re.IGNORECASE)

    # Cleanup
    normalized = re.sub(r'\s+', ' ', normalized)
    normalized = re.sub(r'\s*-\s*$', '', normalized)
    normalized = re.sub(r'^\s*-\s*', '', normalized)
    normalized = re.sub(r'\s*,\s*$', '', normalized)
    normalized = normalized.strip()

    normalized = re.sub(r'[,\-]\s*[,\-]+', ',', normalized)
    normalized = re.sub(r'\(\s*\)', '', normalized)
    normalized = re.sub(r'\[\s*\]', '', normalized)
    normalized = re.sub(r'\(\s*\w+\s*\)', '', normalized)
    normalized = re.sub(r'\bwith\s+\w+\b', '', normalized, flags=re.IGNORECASE)

    normalized = re.sub(r'\s+', ' ', normalized)
    normalized = re.sub(r'\s*([,\-])\s*([,\-])', r'\1', normalized)
    normalized = re.sub(r'\s*,\s*$', '', normalized)
    normalized = re.sub(r'\s*-\s*$', '', normalized)
    normalized = normalized.strip()

    normalized = normalized.title()

    return normalized


def create_top_products_report(data, top_n=60):
    """Create top products report grouped by category."""
    grouped = data.groupby(['Category', 'Normalized_Name']).agg({
        'Qty': 'sum',
        'Revenue': 'sum',
        'Name': 'first',
        'ASIN': 'first'
    }).reset_index()

    grouped.columns = ['Category', 'Normalized Product Name', 'Total Quantity',
                      'Total Revenue ($)', 'Example Original Name', 'Example ASIN']

    grouped = grouped.sort_values(['Category', 'Total Revenue ($)'], ascending=[True, False])
    top_products = grouped.groupby('Category').head(top_n).reset_index(drop=True)
    top_products['Rank'] = top_products.groupby('Category').cumcount() + 1

    top_products = top_products[['Rank', 'Category', 'Normalized Product Name',
                                'Example Original Name', 'Example ASIN',
                                'Total Quantity', 'Total Revenue ($)']]

    return top_products


def process_report(uploaded_file, top_n=60):
    """Process the uploaded Amazon affiliate report."""
    try:
        # Read the data
        df = pd.read_excel(uploaded_file, sheet_name='Fee-Orders', header=1)

        # Convert Date and extract month
        df['Date'] = pd.to_datetime(df['Date'])
        df['Month'] = df['Date'].dt.to_period('M')

        # Normalize product names
        df['Normalized_Name'] = df['Name'].apply(normalize_product_name)

        # Calculate revenue
        df['Revenue'] = df['Qty'] * df['Price($)']

        # Create year overview
        year_overview = create_top_products_report(df, top_n=top_n)

        # Create monthly reports
        monthly_reports = {}
        months = sorted(df['Month'].unique())

        for month in months:
            month_data = df[df['Month'] == month]
            month_name = month.strftime('%Y-%m')
            monthly_reports[month_name] = create_top_products_report(month_data, top_n=top_n)

        # Create Excel file in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            year_overview.to_excel(writer, sheet_name='Year Overview', index=False)
            for month_name, report in monthly_reports.items():
                report.to_excel(writer, sheet_name=month_name, index=False)

        output.seek(0)

        # Stats
        stats = {
            'total_orders': len(df),
            'total_products': df['Normalized_Name'].nunique(),
            'total_categories': df['Category'].nunique(),
            'total_revenue': df['Revenue'].sum(),
            'original_products': df['Name'].nunique(),
            'grouped_variations': df['Name'].nunique() - df['Normalized_Name'].nunique()
        }

        return output, stats, year_overview.head(10)

    except Exception as e:
        raise Exception(f"Error processing file: {str(e)}")


# Main App UI
def main():
    # Header
    st.title("📊 Amazon Affiliate Report Analyzer")
    st.markdown("""
    Upload your Amazon affiliate report and get a comprehensive analysis with intelligent
    product normalization that groups variations (colors, sizes, flavors, etc.) together.
    """)

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        top_n = st.slider(
            "Top products per category",
            min_value=10,
            max_value=100,
            value=60,
            step=10,
            help="Number of top products to show for each category"
        )

        st.markdown("---")
        st.header("ℹ️ About")
        st.markdown("""
        This tool analyzes Amazon affiliate sales data and automatically groups product
        variations to give you accurate insights into your top-selling items.

        **What it normalizes:**
        - Colors, sizes, quantities
        - Flavors (food/beverages)
        - Shades (beauty products)
        - Metal types (jewelry)
        - Tech specs (electronics)
        - And much more!
        """)

        st.markdown("---")
        st.markdown("**Version:** 1.0")
        st.markdown("**Built with:** Streamlit")

    # Main content
    st.header("📤 Upload Your Report")

    uploaded_file = st.file_uploader(
        "Choose your Amazon Affiliate Excel file",
        type=['xlsx', 'xls'],
        help="Upload your Amazon affiliate report (Bounty export with 'Fee-Orders' sheet)"
    )

    if uploaded_file is not None:
        with st.spinner('🔄 Processing your report... This may take a minute.'):
            try:
                output, stats, preview = process_report(uploaded_file, top_n=top_n)

                # Success message
                st.success("✅ Report processed successfully!")

                # Display stats
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Orders", f"{stats['total_orders']:,}")
                with col2:
                    st.metric("Unique Products", f"{stats['total_products']:,}")
                with col3:
                    st.metric("Categories", stats['total_categories'])
                with col4:
                    st.metric("Total Revenue", f"${stats['total_revenue']:,.2f}")

                col5, col6 = st.columns(2)
                with col5:
                    st.metric("Variations Grouped", f"{stats['grouped_variations']:,}")
                with col6:
                    improvement = (stats['grouped_variations'] / stats['original_products'] * 100)
                    st.metric("Improvement", f"{improvement:.1f}%")

                # Preview
                st.header("👀 Preview - Top 10 Products")
                st.dataframe(preview, use_container_width=True)

                # Download button
                st.header("📥 Download Your Analysis")
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"Amazon_Affiliate_Analysis_{timestamp}.xlsx"

                st.download_button(
                    label="⬇️ Download Excel Report",
                    data=output,
                    file_name=filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    help="Click to download your complete analysis"
                )

                st.info(f"""
                **Your report includes:**
                - **Year Overview** tab with top {top_n} products per category
                - **12 Monthly tabs** (one for each month)
                - Columns: Rank, Category, Normalized Product Name, Example Original Name, Example ASIN, Total Quantity, Total Revenue
                """)

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("""
                **Make sure your file:**
                - Is an Excel file (.xlsx or .xls)
                - Has a sheet named 'Fee-Orders'
                - Contains columns: Category, Name, ASIN, Date, Qty, Price($)
                """)

    else:
        # Instructions when no file is uploaded
        st.info("""
        **📝 How to use this tool:**

        1. **Export** your Amazon affiliate report (Bounty report)
        2. **Upload** the Excel file using the button above
        3. **Wait** for processing (usually takes 30-60 seconds)
        4. **Download** your analyzed report

        **File Requirements:**
        - Excel format (.xlsx or .xls)
        - Must have a 'Fee-Orders' sheet
        - Should contain: Category, Name, ASIN, Date, Qty, Price($)
        """)

        # Example
        with st.expander("📄 See example of product normalization"):
            st.markdown("""
            **Before normalization** (separate products):
            - Amazon eGift Card - Candy Canes (Animated)
            - Amazon eGift Card - Bright Balloons (Animated)
            - Amazon eGift Card - Amazon Logo (Animated)

            **After normalization** (grouped together):
            - Amazon eGift Card

            ---

            **Before:**
            - L'Oréal Lumi Glotion, Shade Deep, 1.35 oz
            - L'Oréal Lumi Glotion, Shade Light

            **After:**
            - L'Oréal Lumi Glotion

            This gives you accurate totals across all variations!
            """)


if __name__ == "__main__":
    main()
