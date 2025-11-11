import pandas as pd
import yfinance as yf
import pandas_ta as ta
import matplotlib.pyplot as plt
import mplfinance as mpf

# --- 1. Data Fetching and Preparation ---

# Replace 'ICICIBANK.NS' with the correct ticker if necessary
TICKER = 'ICICIBANK.NS' 
START_DATE = '2023-09-01'
END_DATE = '2023-11-01'

# Download the data
df = yf.download(TICKER, start=START_DATE, end=END_DATE)

# Ensure the DataFrame is not empty
if df.empty:
    print("Error: Could not download data. Check ticker or date range.")
    exit()

# --- 2. Indicator Calculation ---

# **Price Indicators (for Candlestick plot)**
# Calculate Simple Moving Averages
df['20-day SMA'] = df['Close'].rolling(window=20).mean()
df['50-day SMA'] = df['Close'].rolling(window=50).mean()

# **MACD Indicators (for the new subplot)**
# Calculate MACD (using the pandas_ta library)
df.ta.macd(close='Close', fast=12, slow=26, signal=9, append=True)
# This creates new columns: 'MACD_12_26_9', 'MACDh_12_26_9', 'MACDs_12_26_9'

# Rename the MACD columns for easier plotting
df = df.rename(columns={
    'MACD_12_26_9': 'MACD Line',
    'MACDs_12_26_9': 'Signal Line',
    'MACDh_12_26_9': 'MACD Histogram'
})


# --- 3. Plotting the Three Subplots ---

# Define the MACD plot, including the histogram and signal lines
macd_plots = [
    # Plot MACD Line and Signal Line
    mpf.make_addplot(df[['MACD Line', 'Signal Line']], panel=2, ylabel='MACD', secondary_y=False),
    
    # Plot MACD Histogram (bars)
    mpf.make_addplot(df['MACD Histogram'], type='bar', panel=2, color='g', 
                     alpha=0.5, ylabel='MACD', secondary_y=False,
                     # Conditional coloring for histogram (red for negative, green for positive)
                     color=[('r' if h < 0 else 'g') for h in df['MACD Histogram'].fillna(0)]
    ),
]

# Define the moving average line customization
sma_lines = [
    mpf.make_addplot(df['20-day SMA'], color='gray', linestyle='-', panel=0, type='line', secondary_y=False),
    mpf.make_addplot(df['50-day SMA'], color='blue', linestyle='-', panel=0, type='line', secondary_y=False),
]


# Combine all plots
all_plots = sma_lines + macd_plots

# Create the figure with 3 rows (Price, Volume, MACD)
# gridspec_kw={'height_ratios': [3, 1, 1]} ensures the top plot is larger
fig, axes = mpf.plot(
    df, 
    type='candle',             # Candlestick chart
    volume=True,               # Volume chart in the second panel
    addplot=all_plots,         # Add the MACD and SMA plots
    style='yahoo',             # A clean style for the chart
    title=f"\n{TICKER} Technical Analysis with MACD",
    ylabel='Price (₹)',
    returnfig=True,            # Return the figure and axes objects
    figsize=(15, 10),
    figratio=(15, 10),
    panel_ratios=(3, 1, 1),    # Ratio for Price, Volume, MACD panels
)

# You can adjust the MACD subplot's axis here if needed (it's the third axis object)
# axes[2] is the Volume axis, and axes[4] is the MACD axis created by addplot
# Adjust MACD legend (optional)
axes[4].legend(['MACD Line', 'Signal Line'], loc='upper left')

# Add a horizontal line at 0 for the MACD axis
axes[4].axhline(0, color='black', linestyle='--', linewidth=0.5, alpha=0.7)

# Set common X label for the bottom plot
axes[4].set_xlabel("Date")

plt.show()

# The video below provides a different approach to plotting MACD using the TA-Lib library, which is another popular method.
# ... [Charting Stocks Part 25 - Customizing RSI, candlestick, MACD, and Volume matplotlib chart](https://www.youtube.com/watch?v=tzBIX6gdDMg) ...