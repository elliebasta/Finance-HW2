import streamlit as st
import matplotlib.pyplot as plt

def bond_calc(parval, ann_cp_rate, ann_ytm, years, periods_per_year):
    n = periods_per_year
    N = int(years * n)              # Total number of periods
    C = (ann_cp_rate / n) * parval  # Coupon payment per period
    r = ann_ytm / n                 # Discount rate per period
 
    price = 0
    weighted_time_sum = 0
 
    for t in range(1, N + 1):
        # Bond Coupon payments act as CF each year
        cash_flow = C
 
        if t == N:
            cash_flow += parval  # Add the par value at the final period/maturity
 
        pv = cash_flow / (1 + r) ** t  # Discount the CFs to PV
        price += pv
        weighted_time_sum += t * pv  # Calculate weight of each CF by the period
 
    mac_duration_years = (weighted_time_sum / price) / n
    mod_duration = mac_duration_years / (1 + r)
 
    return price, mac_duration_years, mod_duration
 
# To plot the value/yield graph
def plot_bond_price_yield(parval, ann_cp_rate, years, periods_per_year,
                            ytm_min=0.01, ytm_max=0.19, current_ytm=None): # checking yields 1%-15%
    # Starting from 1% and going up to 15% in steps of 0.1% 
    ytm_range = [ytm_min + i * 0.001 for i in range(int((ytm_max - ytm_min) / 0.001) + 1)]
    prices = []
 
    for y in ytm_range:
        # calculate the bond value at each ytm 
        price, _, _ = bond_calc(parval, ann_cp_rate, y, years, periods_per_year)
        prices.append(price)
 
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot([y * 100 for y in ytm_range], prices, label="Bond Price")
    
    # to plot the current ytm with a pointer
    if current_ytm is not None:
        current_price, _, _ = bond_calc(parval, ann_cp_rate, current_ytm, years, periods_per_year)
        ax.scatter([current_ytm * 100], [current_price], color="red", zorder=5)
    ax.annotate(
            f"YTM = {current_ytm*100:.1f}%",
            xy=(current_ytm * 100, current_price),          # point being labeled
            xytext=(current_ytm * 100 + 1.5, current_price + parval * 0.05),
            arrowprops=dict(facecolor="red", arrowstyle="->", lw=.5),
            fontsize=11,
            color="red"
        )
    
    ax.set_xlabel("Yield to Maturity (%)")
    ax.set_ylabel("Bond Value ($)")
    ax.set_title("Bond Value vs. Yield")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, pos: f"${x:,.0f}"))
    ax.axhline(parval, color="gray", linestyle="--", linewidth=0.8, label="Par Value")
    ax.legend()
    ax.grid(True, alpha=0.3)
    return fig

st.set_page_config(page_title="Bond Valuation & Duration Calculator", page_icon="🤘🏼", layout="centered")
 
st.markdown(
    "<div style='text-align:right; color:#898781; font-size:14px; "
    "font-weight:600; letter-spacing:0.5px;'>Ellie Basta, Ava Thomas, Sofia Carballo</div>",
    unsafe_allow_html=True,
)
st.title("Bond Valuation & Duration Calculator 💵🤘🏼")
st.caption(
    "For this assignment we were tasked with building an elementary python bond calculator "
    "that could help us calculate bond price, Macaulay duration, and modified duration values"
)

st.write("Enter the bond's parameters below to calculate its price, Macaulay duration, and modified duration.")
 
# --- User Inputs ---
ann_cp_rate_pct = st.number_input(
    "Annual Coupon Rate (APR, %)", min_value=0.0, value=4.0, step=0.1,
    help="Annual coupon rate stated as a percent"
)
 
years = st.number_input(
    "Term to Maturity (years)", min_value=0.0, value=6.0, step=0.5
)
 
ann_ytm_pct = st.number_input(
    "Annual Yield to Maturity (APR, %)", min_value=0.0, value=8.0, step=0.1,
    help="Annual YTM stated as a percent"
)
 
parval = st.number_input(
    "Par Value ($)", min_value=0.0, value=1000.0, step=100.0,
    help="Default par value set to $1000"
)
 
compounding_label = st.selectbox(
    "Compounding Frequency",
    options=["Semiannual (default)", "Annual", "Quarterly", "Monthly"],
    index=0,
    help="Default compounding frequency set to Semiannual"
)
compounding_map = {
    "Semiannual (default)": 2,
    "Annual": 1,
    "Quarterly": 4,
    "Monthly": 12,
}
periods_per_year = compounding_map[compounding_label]
 
# ERROR HANDLING for user input
errors = []
 
if parval <= 0:
    errors.append("Par value must be greater than 0.")
 
if years <= 0:
    errors.append("Term to maturity must be greater than 0 years.")
 
if ann_cp_rate_pct < 0:
    errors.append("Coupon rate cannot be negative.")
 
if ann_ytm_pct < 0:
    errors.append("YTM cannot be negative.")
 
# Error to handle zero total number of periods
N_periods = int(years * periods_per_year)
if N_periods <= 0:
    errors.append("Term to maturity and compounding frequency must produce at least 1 period.")
 
# --- Calculate & Display ---
if errors:
    for e in errors:
        st.error(e)
else:
    ann_cp_rate = ann_cp_rate_pct / 100
    ann_ytm = ann_ytm_pct / 100
 
    try:
        price, mac_dur, mod_dur = bond_calc(
            parval, ann_cp_rate, ann_ytm, years, periods_per_year
        )
 
        st.subheader("Results")
        col1, col2, col3 = st.columns(3)
        col1.metric("Bond Price", f"${price:,.2f}")
        col2.metric("Macaulay Duration", f"{mac_dur:.4f} yrs")
        col3.metric("Modified Duration", f"{mod_dur:.4f} yrs")
        st.subheader("Bond Price vs. Yield")
        fig = plot_bond_price_yield(
            parval, ann_cp_rate, years, periods_per_year, current_ytm=ann_ytm
        )
        st.pyplot(fig)

    except ZeroDivisionError:
        st.error("Calculation error: check that YTM and compounding frequency don't result in division by zero.")
    except Exception as e:
        st.error(f"Unexpected error during calculation: {e}")
