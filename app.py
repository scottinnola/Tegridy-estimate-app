import streamlit as st
import random
import time

# --- APP CONFIGURATION ---
st.set_page_config(page_title="Tegridy Air Estimate", page_icon="❄️", layout="wide")

# --- CSS: CARD STYLING ---
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Card Design */
    .price-card {
        border: 1px solid #e5e7eb;
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        background-color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        transition: transform 0.2s;
        height: 100%;
    }
    .price-card:hover {
        transform: scale(1.02);
        box-shadow: 0 10px 15px rgba(0,0,0,0.1);
    }
    
    /* Best Value Highlight */
    .best-value {
        border: 2px solid #22c55e;
        background-color: #f0fdf4;
        position: relative;
    }
    .badge {
        background-color: #22c55e;
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
        position: absolute;
        top: -12px;
        left: 50%;
        transform: translateX(-50%);
        text-transform: uppercase;
    }
    
    /* Button Styling */
    .book-btn {
        background-color: #ef4444; 
        color: white; 
        padding: 10px; 
        border-radius: 8px; 
        text-decoration: none; 
        display: block; 
        font-weight: bold;
        margin-top: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# --- INTERNAL SETTINGS ---
LABOR_DAILY = 2600      
MARGIN_MULTIPLIER = 2.0 
TAX_RATE = 1.0945       
VALID_ZIPS = ["700", "701"] # Loose check for NO/Metairie/Kenner

# --- HEADER ---
st.markdown("<h2 style='text-align: center;'>❄️ Tegridy Air</h2>", unsafe_allow_html=True)
st.caption("<p style='text-align: center;'>Instant 1-Day Replacement Quote</p>", unsafe_allow_html=True)

# --- INPUTS (SIDEBAR ON DESKTOP, TOP ON MOBILE) ---
# We use an expander so the inputs don't clutter the result view
with st.expander("📝 **Step 1: Enter Home Details**", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        zip_code = st.text_input("Zip Code", value="70065", max_chars=5)
        sq_ft = st.number_input("Square Footage", value=1800, step=100)
    with col2:
        heat_type = st.radio("Heat Source", ["Electric (Air Handler)", "Gas (Furnace)"])
        ducts = st.selectbox("Ductwork Status", ["Good (No repairs)", "Minor (Strap/Seal)", "Major Replacement"])

    promo = st.text_input("Promo Code (Optional)", placeholder="e.g. NEXTDOOR")

# --- CALCULATION FUNCTION ---
def calculate_price(tier_name, tons, heat, duct_status, promo_code):
    # Base Equipment Cost
    if tier_name == "Silver":
        base = 2200 + (tons * 350)
    elif tier_name == "Gold":
        base = 3200 + (tons * 450)
    else: # Platinum
        base = 4800 + (tons * 750)

    # Adders
    if "Gas" in heat: base += 400
    
    # Duct Logic
    if "Minor" in duct_status: duct_cost = 300
    elif "Major" in duct_status: duct_cost = 1400
    else: duct_cost = 0

    # Total & Margin
    total_cost = base + duct_cost + LABOR_DAILY
    final_price = (total_cost * MARGIN_MULTIPLIER) * TAX_RATE
    
    # Discount Logic
    discount = 0
    if promo_code.upper() == "NEXTDOOR":
        discount = 250
    elif promo_code.upper() == "TEGRIDY":
        discount = 500
        
    return final_price - discount

# --- MAIN LOGIC ---
if st.button("🚀 See My Options", type="primary", use_container_width=True):
    
    if not zip_code.startswith(("700", "701")):
        st.error("Currently servicing Greater New Orleans only.")
    else:
        # Spinner
        with st.spinner('Analyzing home requirements...'):
            time.sleep(0.8)
            
        # Tonnage
        tons = round((sq_ft / 500) * 2) / 2
        if tons < 2.0: tons = 2.0
        if tons > 5.0: tons = 5.0
        
        # Calculate ALL 3 Prices
        price_silver = calculate_price("Silver", tons, heat_type, ducts, promo)
        price_gold = calculate_price("Gold", tons, heat_type, ducts, promo)
        price_plat = calculate_price("Platinum", tons, heat_type, ducts, promo)

        # Monthly Payments
        pay_silver = price_silver * 0.013
        pay_gold = price_gold * 0.013
        pay_plat = price_plat * 0.013

        st.divider()
        st.subheader(f"Recommended System Size: {tons} Tons")
        
        # --- THE 3 CARDS DISPLAY ---
        col_s, col_g, col_p = st.columns(3)
        
        # SILVER CARD
        with col_s:
            st.markdown(f"""
            <div class="price-card">
                <h3 style="color: #6b7280; margin:0;">🥈 SILVER</h3>
                <p style="font-size: 12px; color: #666;">Budget Friendly</p>
                <h2 style="color: #374151;">${price_silver:,.0f}</h2>
                <p style="color: #2563eb; font-weight:bold;">${pay_silver:,.0f}/mo</p>
                <hr>
                <div style="text-align:left; font-size:13px; color:#4b5563;">
                ✅ 14.3 SEER2 Efficiency<br>
                ✅ 10-Year Parts Warranty<br>
                ✅ 1-Year Labor Warranty<br>
                ❌ Standard Noise Level
                </div>
                <a href="sms:5044148655?body=I want the SILVER system quote for ${price_silver:,.0f}" class="book-btn">Text Me This Quote</a>
            </div>
            """, unsafe_allow_html=True)

        # GOLD CARD (Highlighted)
        with col_g:
            st.markdown(f"""
            <div class="price-card best-value">
                <div class="badge">MOST POPULAR</div>
                <h3 style="color: #15803d; margin:0;">🥇 GOLD</h3>
                <p style="font-size: 12px; color: #666;">Best Value & Efficiency</p>
                <h2 style="color: #166534;">${price_gold:,.0f}</h2>
                <p style="color: #2563eb; font-weight:bold;">${pay_gold:,.0f}/mo</p>
                <hr>
                <div style="text-align:left; font-size:13px; color:#4b5563;">
                ✅ <b>16+ SEER2 High Eff.</b><br>
                ✅ 10-Year Parts Warranty<br>
                ✅ <b>2-Year Labor Warranty</b><br>
                ✅ <b>Quieter Operation</b>
                </div>
                <a href="sms:5044148655?body=I want the GOLD system quote for ${price_gold:,.0f}" class="book-btn">Text Me This Quote</a>
            </div>
            """, unsafe_allow_html=True)

        # PLATINUM CARD
        with col_p:
            st.markdown(f"""
            <div class="price-card">
                <h3 style="color: #3b82f6; margin:0;">💎 PLATINUM</h3>
                <p style="font-size: 12px; color: #666;">Ultimate Comfort</p>
                <h2 style="color: #1e40af;">${price_plat:,.0f}</h2>
                <p style="color: #2563eb; font-weight:bold;">${pay_plat:,.0f}/mo</p>
                <hr>
                <div style="text-align:left; font-size:13px; color:#4b5563;">
                ✅ <b>18+ SEER2 Variable</b><br>
                ✅ 10-Year Parts Warranty<br>
                ✅ <b>3-Year Labor Warranty</b><br>
                ✅ <b>Whisper Quiet</b>
                </div>
                <a href="sms:5044148655?body=I want the PLATINUM system quote for ${price_plat:,.0f}" class="book-btn">Text Me This Quote</a>
            </div>
            """, unsafe_allow_html=True)

        st.warning("⚠️ Prices are estimates. Site visit required for final electrical verification.")
        
        # --- CALL TO ACTION ---
        st.markdown("### Ready to book?")
        st.markdown(
            """
            <a href="tel:5044148655" style="text-decoration:none;">
                <div style="background-color: #ef4444; color: white; padding: 15px; border-radius: 10px; text-align: center; font-weight: bold; font-size: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.2);">
                    📞 CALL TEGRIDY AIR (504) 414-8655
                </div>
            </a>
            """, 
            unsafe_allow_html=True
        )
