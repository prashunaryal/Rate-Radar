import streamlit as st
import pandas as pd
from pathlib import Path
from src.models import Item, Assumptions
from src.tariffs import load_tariffs_with_descriptions
from src.calculator import landed_cost, compare_countries
from src.io_csv import write_quotes
from src.countries import get_all_countries, get_country_name, get_country_flag
import streamlit.components.v1 as components
import io
import csv

def create_csv_download(results, include_country=False):
    """Create CSV data in memory for download"""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "HS Code",
        "Description",
        "Quantity",
        "Unit Price (USD)",
        "Product Value (USD)",
        "Freight Cost (USD)",
        "Insurance (USD)",
        "Customs Value (USD)",
        "Import Duty (USD)",
        "Total Landed Cost (USD)"
    ])
    writer.writeheader()
    for row in results:
        description = row.get("description", "")
        # Add country info to description for comparison exports
        if include_country and row.get("country_code"):
            country_name = get_country_name(row.get("country_code"))
            country_flag = get_country_flag(row.get("country_code"))
            description = f"{description} ({country_flag} {country_name})"
        
        writer.writerow({
            "HS Code": row.get("hs_code", ""),
            "Description": description,
            "Quantity": row.get("quantity", ""),
            "Unit Price (USD)": f"${row.get('unit_price', 0):.2f}",
            "Product Value (USD)": f"${row.get('product_value', 0):.2f}",
            "Freight Cost (USD)": f"${row.get('freight', 0):.2f}",
            "Insurance (USD)": f"${row.get('insurance', 0):.2f}",
            "Customs Value (USD)": f"${row.get('customs_value', 0):.2f}",
            "Import Duty (USD)": f"${row.get('duty', 0):.2f}",
            "Total Landed Cost (USD)": f"${row.get('total_landed_cost', 0):.2f}",
        })
    return output.getvalue()

st.set_page_config(page_title="Rate Radar", page_icon="📊", layout="wide")

# Inject GSAP and custom styles
gsap_html = """
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<style>
    /* Custom styling for better visual appeal */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126,234, 0.6);
    }
    
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    .stSuccess {
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }
    
    .stExpander {
        border-radius: 8px;
    }
    
    /* Enhanced card styling */
    .element-container {
        transition: all 0.3s ease;
    }
    
    /* Smooth transitions for all interactive elements */
    * {
        transition: background-color 0.3s ease, color 0.3s ease;
    }
    
    /* Gradient backgrounds for sections */
    [data-testid="stVerticalBlock"] {
        border-radius: 12px;
    }
    
    /* Animation classes */
    .gsap-fade-in {
        opacity: 0;
    }
    
    .gsap-slide-up {
        opacity: 0;
        transform: translateY(30px);
    }
    
    .gsap-scale-in {
        opacity: 0;
        transform: scale(0.9);
    }
</style>

<script>
    // Wait for Streamlit to fully load
    window.addEventListener('load', function() {
        // Initialize GSAP animations
        if (typeof gsap !== 'undefined') {
            // Animate title
            gsap.from('h1', {
                duration: 1,
                opacity: 0,
                y: -30,
                ease: 'power3.out'
            });
            
            // Animate subtitle
            gsap.from('h1 + p, h1 + div', {
                duration: 0.8,
                opacity: 0,
                y: -20,
                delay: 0.2,
                ease: 'power2.out'
            });
            
            // Animate sidebar
            gsap.from('[data-testid="stSidebar"]', {
                duration: 0.8,
                x: -100,
                opacity: 0,
                delay: 0.3,
                ease: 'power3.out'
            });
            
            // Animate form inputs with stagger
            setTimeout(() => {
                const inputs = document.querySelectorAll('.stTextInput, .stNumberInput');
                gsap.from(inputs, {
                    duration: 0.6,
                    opacity: 0,
                    y: 20,
                    stagger: 0.1,
                    delay: 0.4,
                    ease: 'power2.out'
                });
            }, 500);
            
            // Animate buttons
            setTimeout(() => {
                const buttons = document.querySelectorAll('.stButton > button');
                gsap.from(buttons, {
                    duration: 0.5,
                    opacity: 0,
                    scale: 0.8,
                    delay: 0.6,
                    ease: 'back.out(1.7)'
                });
            }, 600);
            
            // Add hover animations to buttons
            document.querySelectorAll('.stButton > button').forEach(button => {
                button.addEventListener('mouseenter', function() {
                    gsap.to(this, {
                        duration: 0.3,
                        scale: 1.05,
                        ease: 'power2.out'
                    });
                });
                
                button.addEventListener('mouseleave', function() {
                    gsap.to(this, {
                        duration: 0.3,
                        scale: 1,
                        ease: 'power2.out'
                    });
                });
                
                button.addEventListener('click', function() {
                    gsap.to(this, {
                        duration: 0.1,
                        scale: 0.95,
                        yoyo: true,
                        repeat: 1,
                        ease: 'power2.inOut'
                    });
                });
            });
            
            // Add focus animations to input fields
            document.querySelectorAll('input').forEach(input => {
                input.addEventListener('focus', function() {
                    gsap.to(this, {
                        duration: 0.3,
                        scale: 1.02,
                        ease: 'power2.out'
                    });
                });
                
                input.addEventListener('blur', function() {
                    gsap.to(this, {
                        duration: 0.3,
                        scale: 1,
                        ease: 'power2.out'
                    });
                });
            });
            
            // Animate success messages and new content
            const observer = new MutationObserver(function(mutations) {
                mutations.forEach(function(mutation) {
                    mutation.addedNodes.forEach(function(node) {
                        if (node.nodeType === 1) {
                            // Check for success messages
                            const successElements = node.querySelectorAll ? node.querySelectorAll('[data-testid="stSuccess"]') : [];
                            successElements.forEach(function(el) {
                                gsap.from(el, {
                                    duration: 0.6,
                                    opacity: 0,
                                    y: -20,
                                    scale: 0.9,
                                    ease: 'back.out(1.7)'
                                });
                            });
                            
                            // Animate dataframes
                            const dataframes = node.querySelectorAll ? node.querySelectorAll('[data-testid="stDataFrame"]') : [];
                            dataframes.forEach(function(df, index) {
                                gsap.from(df, {
                                    duration: 0.8,
                                    opacity: 0,
                                    y: 30,
                                    delay: index * 0.1,
                                    ease: 'power3.out'
                                });
                            });
                            
                            // Animate tables
                            const tables = node.querySelectorAll ? node.querySelectorAll('table') : [];
                            tables.forEach(function(table, index) {
                                gsap.from(table, {
                                    duration: 0.6,
                                    opacity: 0,
                                    scale: 0.95,
                                    delay: index * 0.1,
                                    ease: 'power2.out'
                                });
                            });
                            
                            // Animate total cost cards with pulse effect
                            const totalCards = node.querySelectorAll ? node.querySelectorAll('div[style*="Total Landed Cost"]') : [];
                            totalCards.forEach(function(card) {
                                gsap.from(card, {
                                    duration: 0.8,
                                    opacity: 0,
                                    scale: 0.8,
                                    ease: 'back.out(1.7)'
                                });
                                
                                // Add a subtle pulse animation
                                gsap.to(card, {
                                    duration: 2,
                                    scale: 1.02,
                                    repeat: -1,
                                    yoyo: true,
                                    ease: 'power1.inOut',
                                    delay: 1
                                });
                            });
                            
                            // Animate country comparison cards
                            const countryCards = node.querySelectorAll ? node.querySelectorAll('div[style*="Country Cost Cards"]') : [];
                            if (countryCards.length > 0) {
                                const cards = node.querySelectorAll ? node.querySelectorAll('div[style*="border-radius: 12px"]') : [];
                                cards.forEach(function(card, index) {
                                    if (card.textContent && (card.textContent.includes('🇨🇳') || card.textContent.includes('🇻🇳') || card.textContent.includes('🇮🇳'))) {
                                        gsap.from(card, {
                                            duration: 0.6,
                                            opacity: 0,
                                            y: 30,
                                            scale: 0.9,
                                            delay: index * 0.1,
                                            ease: 'back.out(1.7)'
                                        });
                                    }
                                });
                            }
                            
                            // Animate best deal card with special effect
                            const bestDealCards = node.querySelectorAll ? node.querySelectorAll('div[style*="Best Deal"]') : [];
                            bestDealCards.forEach(function(card) {
                                gsap.from(card, {
                                    duration: 1,
                                    opacity: 0,
                                    scale: 0.5,
                                    rotation: -10,
                                    ease: 'back.out(2)'
                                });
                                
                                // Add a celebratory pulse
                                gsap.to(card, {
                                    duration: 1.5,
                                    scale: 1.05,
                                    repeat: -1,
                                    yoyo: true,
                                    ease: 'power1.inOut',
                                    delay: 1
                                });
                            });
                        }
                    });
                });
            });
            
            observer.observe(document.body, {
                childList: true,
                subtree: true
            });
            
            // Animate expander
            setTimeout(() => {
                const expanders = document.querySelectorAll('[data-testid="stExpander"]');
                gsap.from(expanders, {
                    duration: 0.6,
                    opacity: 0,
                    y: 20,
                    delay: 0.7,
                    ease: 'power2.out'
                });
            }, 700);
        }
    });
    
    // Re-run animations when Streamlit reruns
    document.addEventListener('DOMContentLoaded', function() {
        if (typeof gsap !== 'undefined') {
            // Animate new content
            setTimeout(() => {
                const newContent = document.querySelectorAll('.element-container:not(.animated)');
                newContent.forEach(function(el, index) {
                    el.classList.add('animated');
                    gsap.from(el, {
                        duration: 0.5,
                        opacity: 0,
                        y: 20,
                        delay: index * 0.05,
                        ease: 'power2.out'
                    });
                });
            }, 100);
        }
    });
</script>
"""

components.html(gsap_html, height=0)

st.title("Rate Radar - Landed Cost Calculator")
st.markdown("Calculate the total landed cost for imported items including freight, insurance, and duties. Compare costs across different countries to find the best deal! 🌍")

# Add tabs for single calculation vs country comparison
tab1, tab2 = st.tabs(["📊 Single Calculation", "🌍 Country Comparison"])

# Load tariffs
base_dir = Path(__file__).resolve().parent
hs_path = base_dir / "data" / "hs_reference.csv"

if not hs_path.exists():
    st.error(f"Missing HS data file: {hs_path}")
    st.stop()

try:
    tariffs, descriptions = load_tariffs_with_descriptions(str(hs_path))
except Exception as e:
    st.error(f"Error loading tariffs: {e}")
    st.stop()

# Sidebar for assumptions
with st.sidebar:
    st.markdown("""
    <style>
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f8f9fa 0%, #ffffff 100%);
        }
        [data-testid="stSidebar"] h2 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-weight: 700;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.header("⚙️ Assumptions")
    freight_flat = st.number_input("Freight Cost (USD)", min_value=0.0, value=1200.0, step=100.0)
    insurance_rate = st.number_input("Insurance Rate", min_value=0.0, max_value=1.0, value=0.005, step=0.001, format="%.3f")
    assumptions = Assumptions(freight_flat=freight_flat, insurance_rate=insurance_rate)

# Tab 1: Single Calculation
with tab1:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📦 Item Details")
        hs_code = st.text_input("HS Code", value="", placeholder="e.g., 85171200", key="hs_code_input")
        
        # Auto-fill description if HS code exists in database
        if "last_hs_code" not in st.session_state:
            st.session_state.last_hs_code = ""
            st.session_state.current_description = ""
        
        # Update description when HS code changes
        if hs_code != st.session_state.last_hs_code:
            st.session_state.last_hs_code = hs_code
            if hs_code and hs_code in descriptions:
                st.session_state.current_description = descriptions[hs_code]
            else:
                # Only clear if it was auto-filled (matches a known description)
                if st.session_state.current_description in descriptions.values():
                    st.session_state.current_description = ""
        
        description = st.text_input("Description", value=st.session_state.current_description, placeholder="Item description", key="description_input")
        
        # Update session state with current description
        st.session_state.current_description = description
        unit_price = st.number_input("Unit Price (USD)", min_value=0.0, value=0.0, step=0.01)
        quantity = st.number_input("Quantity", min_value=1, value=1, step=1)

    with col2:
        st.markdown("### 💰 Cost Breakdown")
        
        if st.button("Calculate", type="primary", key="calc_btn"):
            if not hs_code:
                st.error("Please enter an HS code")
            elif hs_code not in tariffs:
                st.error(f"HS code {hs_code} not found in tariff database")
            elif not description:
                st.error("Please enter a description")
            elif unit_price <= 0:
                st.error("Please enter a valid unit price")
            else:
                item = Item(
                    hs_code=hs_code,
                    description=description,
                    unit_price=unit_price,
                    quantity=quantity,
                )
                
                result = landed_cost(item, tariffs[hs_code], assumptions)
                
                # Display results with enhanced styling
                st.markdown("""
                <div style='padding: 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            border-radius: 8px; color: white; margin: 1rem 0;'>
                    <h3 style='color: white; margin: 0;'>✅ Calculation Complete!</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # Create cost breakdown table
                st.markdown("### 📋 Cost Breakdown Table")
                
                breakdown_data = {
                    "Cost Component": [
                        "Product Value",
                        "Freight Cost",
                        "Insurance",
                        "Customs Value",
                        "Import Duty",
                        "Total Landed Cost"
                    ],
                    "Amount (USD)": [
                        result['product_value'],
                        result['freight'],
                        result['insurance'],
                        result['customs_value'],
                        result['duty'],
                        result['total_landed_cost']
                    ],
                    "Calculation Details": [
                        f"{result['quantity']} units × ${result['unit_price']:,.2f}",
                        "Flat rate",
                        f"({result['product_value']:,.2f} + {result['freight']:,.2f}) × {assumptions.insurance_rate:.3%}",
                        f"{result['product_value']:,.2f} + {result['freight']:,.2f} + {result['insurance']:,.2f}",
                        f"{result['customs_value']:,.2f} × {tariffs[hs_code].ad_valorem}%",
                        "Sum of all components"
                    ]
                }
                
                df = pd.DataFrame(breakdown_data)
                
                # Format the Amount column for display
                df_display = df.copy()
                df_display['Amount (USD)'] = df_display['Amount (USD)'].apply(lambda x: f"${x:,.2f}")
                
                # Enhanced dataframe with custom styling
                st.markdown("""
                <style>
                    .stDataFrame {
                        border-radius: 12px;
                        overflow: hidden;
                        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
                    }
                    .stDataFrame table {
                        border-collapse: separate;
                        border-spacing: 0;
                    }
                    .stDataFrame thead th {
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        font-weight: 600;
                        padding: 1rem;
                    }
                    .stDataFrame tbody tr {
                        transition: background-color 0.3s ease;
                    }
                    .stDataFrame tbody tr:hover {
                        background-color: rgba(102, 126, 234, 0.1);
                    }
                    .stDataFrame tbody tr:last-child {
                        font-weight: 700;
                        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
                    }
                </style>
                """, unsafe_allow_html=True)
                
                st.dataframe(
                    df_display,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Cost Component": st.column_config.TextColumn("Cost Component", width="medium"),
                        "Amount (USD)": st.column_config.TextColumn("Amount (USD)", width="small"),
                        "Calculation Details": st.column_config.TextColumn("Calculation Details", width="large")
                    }
                )
                
                # Add summary card with total
                st.markdown(f"""
                <div style='margin-top: 2rem; padding: 1.5rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            border-radius: 12px; color: white; text-align: center; box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);'>
                    <h2 style='color: white; margin: 0.5rem 0; font-size: 2rem;'>Total Landed Cost</h2>
                    <h1 style='color: white; margin: 0; font-size: 3rem; font-weight: 700;'>${result['total_landed_cost']:,.2f}</h1>
                </div>
                """, unsafe_allow_html=True)
                
                # Add CSV download button
                st.markdown("---")
                csv_data = create_csv_download([result])
                filename = f"quote_{hs_code}_{description.replace(' ', '_')[:20]}.csv"
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv_data,
                    file_name=filename,
                    mime="text/csv",
                    type="primary",
                    key="download_single"
                )

# Tab 2: Country Comparison
with tab2:
    st.markdown("### 🌍 Compare Import Costs Across Countries")
    st.markdown("Select multiple countries to compare landed costs and find the cheapest import source!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📦 Item Details")
        comp_hs_code = st.text_input("HS Code", value="", placeholder="e.g., 85171200", key="comp_hs_code")
        
        # Auto-fill description for comparison
        if comp_hs_code and comp_hs_code in descriptions:
            comp_description = descriptions[comp_hs_code]
        else:
            comp_description = ""
        
        comp_description_input = st.text_input("Description", value=comp_description, placeholder="Item description", key="comp_description")
        comp_unit_price = st.number_input("Unit Price (USD)", min_value=0.0, value=0.0, step=0.01, key="comp_unit_price")
        comp_quantity = st.number_input("Quantity", min_value=1, value=1, step=1, key="comp_quantity")
    
    with col2:
        st.markdown("#### 🌎 Select Countries to Compare")
        all_countries = get_all_countries()
        country_options = {f"{flag} {name}": code for code, name, flag in all_countries}
        
        selected_countries = st.multiselect(
            "Choose countries to compare",
            options=list(country_options.keys()),
            default=["🇨🇳 China", "🇻🇳 Vietnam", "🇮🇳 India", "🇰🇷 South Korea", "🇲🇽 Mexico"],
            key="country_selection"
        )
        
        if st.button("🔍 Compare Countries", type="primary", key="compare_btn"):
            if not comp_hs_code:
                st.error("Please enter an HS code")
            elif comp_hs_code not in tariffs:
                st.error(f"HS code {comp_hs_code} not found in tariff database")
            elif not comp_description_input:
                st.error("Please enter a description")
            elif comp_unit_price <= 0:
                st.error("Please enter a valid unit price")
            elif not selected_countries:
                st.error("Please select at least one country to compare")
            else:
                # Get country codes from selected options
                country_codes = [country_options[country] for country in selected_countries]
                
                item = Item(
                    hs_code=comp_hs_code,
                    description=comp_description_input,
                    unit_price=comp_unit_price,
                    quantity=comp_quantity,
                )
                
                # Compare countries
                comparison_results = compare_countries(item, tariffs[comp_hs_code], assumptions, country_codes)
                
                # Display comparison results
                st.markdown("""
                <div style='padding: 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            border-radius: 8px; color: white; margin: 2rem 0 1rem 0;'>
                    <h3 style='color: white; margin: 0;'>✅ Comparison Complete!</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # Find cheapest option
                cheapest = comparison_results[0]
                cheapest_country_name = get_country_name(cheapest['country_code'])
                cheapest_flag = get_country_flag(cheapest['country_code'])
                
                # Display winner card
                st.markdown(f"""
                <div style='padding: 2rem; background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                            border-radius: 16px; color: white; text-align: center; margin: 2rem 0;
                            box-shadow: 0 10px 30px rgba(17, 153, 142, 0.4);'>
                    <h2 style='color: white; margin: 0.5rem 0; font-size: 1.5rem;'>🏆 Best Deal!</h2>
                    <h1 style='color: white; margin: 0.5rem 0; font-size: 2.5rem; font-weight: 700;'>
                        {cheapest_flag} {cheapest_country_name}
                    </h1>
                    <h2 style='color: white; margin: 1rem 0 0.5rem 0; font-size: 1.2rem;'>Total Landed Cost</h2>
                    <h1 style='color: white; margin: 0; font-size: 3.5rem; font-weight: 700;'>
                        ${cheapest['total_landed_cost']:,.2f}
                    </h1>
                </div>
                """, unsafe_allow_html=True)
                
                # Create comparison table
                st.markdown("### 📊 Detailed Comparison")
                
                comparison_data = []
                for idx, result in enumerate(comparison_results):
                    country_name = get_country_name(result['country_code'])
                    country_flag = get_country_flag(result['country_code'])
                    is_cheapest = idx == 0
                    
                    comparison_data.append({
                        "Rank": f"{idx + 1}",
                        "Country": f"{country_flag} {country_name}",
                        "Product Value": f"${result['product_value']:,.2f}",
                        "Freight": f"${result['freight']:,.2f}",
                        "Insurance": f"${result['insurance']:,.2f}",
                        "Duty": f"${result['duty']:,.2f}",
                        "Total Cost": f"${result['total_landed_cost']:,.2f}",
                        "Savings vs Most Expensive": f"${comparison_results[-1]['total_landed_cost'] - result['total_landed_cost']:,.2f}" if idx < len(comparison_results) - 1 else "$0.00"
                    })
                
                comp_df = pd.DataFrame(comparison_data)
                
                # Enhanced styling for comparison table
                st.markdown("""
                <style>
                    .comparison-table {
                        border-radius: 12px;
                        overflow: hidden;
                        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
                    }
                </style>
                """, unsafe_allow_html=True)
                
                st.dataframe(
                    comp_df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Rank": st.column_config.TextColumn("Rank", width="small"),
                        "Country": st.column_config.TextColumn("Country", width="medium"),
                        "Product Value": st.column_config.TextColumn("Product Value", width="small"),
                        "Freight": st.column_config.TextColumn("Freight", width="small"),
                        "Insurance": st.column_config.TextColumn("Insurance", width="small"),
                        "Duty": st.column_config.TextColumn("Duty", width="small"),
                        "Total Cost": st.column_config.TextColumn("Total Cost", width="medium"),
                        "Savings vs Most Expensive": st.column_config.TextColumn("Savings", width="medium"),
                    }
                )
                
                # Create visual comparison cards
                st.markdown("### 💳 Country Cost Cards")
                cols = st.columns(min(len(comparison_results), 3))
                
                for idx, result in enumerate(comparison_results):
                    col_idx = idx % 3
                    country_name = get_country_name(result['country_code'])
                    country_flag = get_country_flag(result['country_code'])
                    is_cheapest = idx == 0
                    
                    with cols[col_idx]:
                        card_color = "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)" if is_cheapest else "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
                        border_style = "4px solid #38ef7d" if is_cheapest else "2px solid #667eea"
                        
                        st.markdown(f"""
                        <div style='padding: 1.5rem; background: {card_color}; 
                                    border-radius: 12px; color: white; margin: 1rem 0;
                                    border: {border_style}; box-shadow: 0 6px 20px rgba(0,0,0,0.15);'>
                            <h3 style='color: white; margin: 0 0 0.5rem 0; font-size: 1.2rem;'>
                                {country_flag} {country_name}
                            </h3>
                            <div style='font-size: 0.9rem; opacity: 0.9; margin-bottom: 1rem;'>
                                Freight: ${result['freight']:,.2f}<br>
                                Duty: ${result['duty']:,.2f}
                            </div>
                            <h2 style='color: white; margin: 0.5rem 0 0 0; font-size: 2rem; font-weight: 700;'>
                                ${result['total_landed_cost']:,.2f}
                            </h2>
                            {'<div style="margin-top: 0.5rem; font-size: 0.8rem; opacity: 0.9;">🏆 Best Price!</div>' if is_cheapest else ''}
                        </div>
                        """, unsafe_allow_html=True)
                
                # Add CSV download button for comparison
                st.markdown("---")
                csv_data = create_csv_download(comparison_results, include_country=True)
                filename = f"comparison_{comp_hs_code}_{comp_description_input.replace(' ', '_')[:20]}.csv"
                st.download_button(
                    label="📥 Download Comparison as CSV",
                    data=csv_data,
                    file_name=filename,
                    mime="text/csv",
                    type="primary",
                    key="download_comparison"
                )

# Show available HS codes
with st.expander("🔍 Browse Available HS Codes", expanded=False):
    if tariffs:
        hs_codes_list = sorted(list(tariffs.keys()))
        st.markdown(f"""
        <div style='padding: 0.5rem; background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
                    border-radius: 8px; margin-bottom: 1rem;'>
            <strong>Found {len(hs_codes_list)} HS codes in database</strong>
        </div>
        """, unsafe_allow_html=True)
        
        search_term = st.text_input("🔎 Search HS codes", "", key="hs_search")
        if search_term:
            filtered = [code for code in hs_codes_list 
                       if search_term.lower() in code.lower() 
                       or (code in descriptions and search_term.lower() in descriptions[code].lower())]
            st.markdown(f"""
            <div style='padding: 0.5rem; background: rgba(102, 126, 234, 0.1);
                        border-radius: 8px; margin: 1rem 0;'>
                <strong>Showing {len(filtered)} matching codes</strong>
            </div>
            """, unsafe_allow_html=True)
            
            # Display filtered codes in a more visually appealing way
            for code in filtered[:50]:  # Limit display
                tariff = tariffs[code]
                desc = descriptions.get(code, "N/A")
                st.markdown(f"""
                <div style='padding: 0.75rem; margin: 0.5rem 0; background: white; 
                            border-left: 4px solid #667eea; border-radius: 4px;
                            box-shadow: 0 2px 5px rgba(0,0,0,0.05);'>
                    <strong style='color: #667eea;'>{code}</strong>: {desc} - 
                    <span style='color: #764ba2; font-weight: 600;'>{tariff.ad_valorem}%</span> ad valorem
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("💡 Enter a search term to filter HS codes")

