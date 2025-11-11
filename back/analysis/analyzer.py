import pandas as pd
import numpy as np
import pandas_ta as ta
import mplfinance as mpf
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import yfinance as yf
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import os
from scipy.stats import linregress
from scipy.interpolate import make_interp_spline # Retained from original imports

# ===============================================
# >>> CONFIGURATION BLOCK <<<
# ===============================================
TICKER = 'RELIANCE' # Default ticker for main function test
TIME_FRAME_DAYS = 45
MAX_INDICATOR_DAYS = 150 # Ensures enough data for 50-day SMA and others
# ===============================================

# --- HELPER FUNCTION: PIVOT POINT STUB ---
# NOTE: This is a placeholder for your external 'find_all_pivot_points' function.
# You MUST ensure this function accurately detects pivots (1=Low, 2=High) or replace
# it with your original, accurate implementation for proper triangle detection.

def find_all_pivot_points(ohlc: pd.DataFrame) -> pd.DataFrame:
    """STUB: Detects simple high/low pivots using a rolling window."""
    ohlc["pivot"] = 0
    window = 5 # Pivot strength/sensitivity
    
    # High Pivot (Maxima)
    is_high = (ohlc['high'] == ohlc['high'].rolling(window=window, center=True).max())
    # Low Pivot (Minima)
    is_low = (ohlc['low'] == ohlc['low'].rolling(window=window, center=True).min())
    
    ohlc.loc[is_low, 'pivot'] = 1
    ohlc.loc[is_high, 'pivot'] = 2
    
    return ohlc
# ------------------------------------------

# --- TRIANGLE DETECTION LOGIC ---
def find_triangle_pattern(ohlc: pd.DataFrame, lookback: int = 25, min_points: int = 3, rlimit: float = 0.9,
                          slmax_limit: float = 0.00001, slmin_limit: float = 0.00001,
                          triangle_type: str = "ascending") -> pd.DataFrame:
    """
    Finds the specified triangle pattern (ascending, descending, symmetrical) 
    using linear regression on detected pivot points.
    """
    
    # Initialize necessary columns
    for col in ["chart_type", "triangle_type", "triangle_slmax", "triangle_slmin", 
                "triangle_intercmin", "triangle_intercmax", "triangle_high_idx", 
                "triangle_low_idx", "triangle_point", "triangle_bias"]:
        if col not in ohlc.columns:
            # Use NaN for numerical columns and appropriate structures for arrays
            if 'idx' in col:
                 ohlc[col] = ohlc[col].apply(lambda x: x if isinstance(x, np.ndarray) else np.array([]))
            else:
                 ohlc[col] = np.nan
    
    # 1. Find the pivot points
    ohlc = find_all_pivot_points(ohlc)  
    
    candle_idx = len(ohlc) - 1
    
    # 2. Slice data for lookback analysis
    df_slice = ohlc.iloc[max(0, candle_idx - lookback):candle_idx + 1].copy()
    
    maxim, minim, xxmin, xxmax = np.array([]), np.array([]), np.array([]), np.array([])
    
    # Collect pivots within the slice
    for i in range(len(df_slice)):
        global_idx = ohlc.index.get_loc(df_slice.index[i])
        
        if df_slice.iloc[i]["pivot"] == 1: # Low Pivot
            minim = np.append(minim, df_slice.iloc[i]["low"])
            xxmin = np.append(xxmin, global_idx) 
        if df_slice.iloc[i]["pivot"] == 2: # High Pivot
            maxim = np.append(maxim, df_slice.iloc[i]["high"])
            xxmax = np.append(xxmax, global_idx)

    # 3. Check for minimum points
    if xxmax.size < min_points or xxmin.size < min_points:
        return ohlc

    # 4. Perform Linear Regression
    slmin, intercmin, rmin, _, _ = linregress(xxmin, minim)
    slmax, intercmax, rmax, _, _ = linregress(xxmax, maxim)
    
    type_name, bias = None, None
    
    # 5. Check for pattern rules (R-squared must be high, slope must match type)
    if abs(rmax) >= rlimit and abs(rmin) >= rlimit:
        
        if triangle_type == "symmetrical":
            # Converging: falling top (negative slmax) and rising bottom (positive slmin)
            if slmin >= slmin_limit and slmax <= -1 * slmax_limit:
                type_name = "Symmetrical Triangle"
                bias = "neutral"
                
        elif triangle_type == "ascending":
            # Flat top (slmax near zero) and rising bottom (slmin positive)
            if slmin >= slmin_limit and (slmax >= -1 * slmax_limit and slmax <= slmax_limit):
                type_name = "Ascending Triangle"
                bias = "bullish"
                
        elif triangle_type == "descending":
            # Flat bottom (slmin near zero) and falling top (slmax negative)
            if slmax <= -1 * slmax_limit and (slmin >= -1 * slmin_limit and slmin <= slmin_limit):
                type_name = "Descending Triangle"
                bias = "bearish"
                
    if type_name:
        # Store results in the last row of the main DataFrame
        ohlc.loc[candle_idx, "chart_type"]       = "triangle"
        ohlc.loc[candle_idx, "triangle_type"]    = type_name
        ohlc.loc[candle_idx, "triangle_slmax"]   = slmax
        ohlc.loc[candle_idx, "triangle_slmin"]   = slmin
        ohlc.loc[candle_idx, "triangle_intercmin"] = intercmin
        ohlc.loc[candle_idx, "triangle_intercmax"] = intercmax
        ohlc.at[candle_idx,  "triangle_high_idx"] = xxmax
        ohlc.at[candle_idx,  "triangle_low_idx"] = xxmin
        ohlc.loc[candle_idx, "triangle_point"]   = candle_idx
        ohlc.loc[candle_idx, "triangle_bias"]    = bias
    
    return ohlc
# -----------------------------------


# --- DATA FETCHING ---
def get_and_analyze_data(ticker):
    """Fetches live data from Yahoo Finance based on ticker"""
    try:
        # Date logic ensures enough historical data for indicators
        if not ticker.endswith(".NS"):
            ticker = f"{ticker}.NS"

        end_date = datetime.today().date()
        start_date = end_date - timedelta(days=TIME_FRAME_DAYS + MAX_INDICATOR_DAYS)

        print(f"Fetching data for {ticker} from Yahoo Finance...")
        df = yf.download(ticker, start=start_date, end=end_date,
                         progress=False, auto_adjust=False)

        if df.empty:
            print(f"Error: No data retrieved for {ticker}")
            return None

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df.columns = [str(col).lower() for col in df.columns]

        # Calculate Indicators
        df.ta.ema(length=20, append=True)
        df.ta.sma(length=50, append=True)
        df.ta.rsi(length=14, append=True)
        df.ta.macd(append=True)
        df.ta.adx(length=14, append=True)
        df.ta.obv(append=True)

        df = df.dropna()
        
        # Ensure index is DatetimeIndex before trimming
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
            
        df = df.tail(TIME_FRAME_DAYS)

        print(f"✅ Successfully retrieved {len(df)} days of data for {ticker}")
        return df

    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        return None


# --- PATTERN DETECTION ---
def detect_chart_patterns(df):
    """Enhanced pattern detection with position tracking for visual mapping, now including Triangles."""
    patterns = []
    n = len(df)
    
    # Create a mutable copy for in-place triangle calculations
    df_temp = df.copy() 

    # --- DOUBLE BOTTOM & DOUBLE TOP & HEAD AND SHOULDERS (EXISTING LOGIC) ---
    # ... (Your existing logic for DB, DT, H&S is assumed to be here) ...
    
    # --- DOUBLE BOTTOM with position tracking ---
    try:
        window = 10
        local_mins = df_temp['low'][(df_temp['low'].shift(1) > df_temp['low']) &
                               (df_temp['low'].shift(-1) > df_temp['low'])]

        if len(local_mins) >= 2:
            bottom_lows = local_mins.nsmallest(2)

            if len(bottom_lows) == 2:
                low1, low2 = bottom_lows.iloc[0], bottom_lows.iloc[1]
                idx1 = df_temp.index.get_loc(bottom_lows.index[0])
                idx2 = df_temp.index.get_loc(bottom_lows.index[1])

                if abs(low1 - low2) / min(low1, low2) < 0.03:
                    start_idx = min(idx1, idx2)
                    end_idx = max(idx1, idx2)

                    if end_idx - start_idx > 5:
                        middle_high_idx = df_temp.iloc[start_idx:end_idx + 1]['high'].idxmax()
                        middle_high = df_temp.loc[middle_high_idx, 'high']

                        recent_close = df_temp.iloc[-1]['close']
                        if recent_close > middle_high * 0.995:
                            patterns.append({
                                'name': 'Double Bottom',
                                'bias': 'bullish',
                                'strength': 3,
                                'justification': f'Two lows at {low1:.2f} and {low2:.2f}',
                                'positions': {
                                    'left_bottom': (idx1, low1),
                                    'right_bottom': (idx2, low2),
                                    'peak': (df_temp.index.get_loc(middle_high_idx), middle_high),
                                    'neckline': middle_high
                                }
                            })
    except Exception as e:
        print(f"Error in Double Bottom detection: {e}")

    # --- DOUBLE TOP with position tracking ---
    try:
        local_maxs = df_temp['high'][(df_temp['high'].shift(1) < df_temp['high']) &
                               (df_temp['high'].shift(-1) < df_temp['high'])]

        if len(local_maxs) >= 2:
            top_highs = local_maxs.nlargest(2)

            if len(top_highs) == 2:
                high1, high2 = top_highs.iloc[0], top_highs.iloc[1]
                idx1 = df_temp.index.get_loc(top_highs.index[0])
                idx2 = df_temp.index.get_loc(top_highs.index[1])

                if abs(high1 - high2) / max(high1, high2) < 0.03:
                    start_idx = min(idx1, idx2)
                    end_idx = max(idx1, idx2)

                    if end_idx - start_idx > 5:
                        middle_low_idx = df_temp.iloc[start_idx:end_idx + 1]['low'].idxmin()
                        middle_low = df_temp.loc[middle_low_idx, 'low']

                        recent_close = df_temp.iloc[-1]['close']
                        if recent_close < middle_low * 1.005:
                            patterns.append({
                                'name': 'Double Top',
                                'bias': 'bearish',
                                'strength': 3,
                                'justification': f'Two highs at {high1:.2f} and {high2:.2f}',
                                'positions': {
                                    'left_top': (idx1, high1),
                                    'right_top': (idx2, high2),
                                    'trough': (df_temp.index.get_loc(middle_low_idx), middle_low),
                                    'neckline': middle_low
                                }
                            })
    except Exception as e:
        print(f"Error in Double Top detection: {e}")
        
    # --- HEAD AND SHOULDERS (EXISTING LOGIC) ---
    try:
        if n >= 60:
             # Simplified H&S detection logic (rest of your H&S logic goes here)
            pass
    except Exception as e:
        print(f"Error in H&S detection: {e}")
        
    # --- TRIANGLE PATTERN DETECTION (NEW LOGIC) ---
    try:
        # Analyze for all three types
        for t_type, bias, strength in [("ascending", "bullish", 3), 
                                       ("descending", "bearish", 3), 
                                       ("symmetrical", "neutral", 2)]:
            
            # Note: find_triangle_pattern modifies df_temp in place to add pivot columns
            df_temp = find_triangle_pattern(df_temp, triangle_type=t_type, lookback=30) 
            
            last_candle = df_temp.iloc[-1]
            if last_candle.get("chart_type") == "triangle" and last_candle.get("triangle_bias") == bias:
                
                # Check if this triangle is already found or if this type has been prioritized
                if any(p.get('name') == last_candle['triangle_type'] for p in patterns):
                    continue
                    
                xxmax = last_candle.get("triangle_high_idx", np.array([]))
                xxmin = last_candle.get("triangle_low_idx", np.array([]))
                
                if xxmax.size > 0 and xxmin.size > 0:
                    patterns.append({
                        'name': last_candle['triangle_type'],
                        'bias': bias,
                        'strength': strength,
                        'justification': f'{last_candle["triangle_type"]} slMax:{last_candle["triangle_slmax"]:.4f}, slMin:{last_candle["triangle_slmin"]:.4f}',
                        'positions': {
                            'sl_max': last_candle['triangle_slmax'],
                            'sl_min': last_candle['triangle_slmin'],
                            'interc_max': last_candle['triangle_intercmax'],
                            'interc_min': last_candle['triangle_intercmin'],
                            'max_points': xxmax, # Numerical indices
                            'min_points': xxmin  # Numerical indices
                        }
                    })
    except Exception as e:
        print(f"Error in Triangle detection: {e}")
        
    # --- Candlestick patterns (EXISTING LOGIC) ---
    try:
        last = df_temp.iloc[-1]
        last_idx = len(df_temp) - 1
        body = abs(last['close'] - last['open'])
        upper = last['high'] - max(last['close'], last['open'])
        lower = min(last['close'], last['open']) - last['low']

        if body > 0.001 * last['close']:
             # (Your existing Hammer/Shooting Star logic goes here)
             pass
    except Exception as e:
        print(f"Error in candlestick detection: {e}")

    return patterns


# --- META SIGNAL COMBINATION ---
# --- META SIGNAL COMBINATION (ENHANCED MACD & TREND REPORTING) ---
def combine_meta_signals(df, patterns):
    """Combine detected patterns + RSI + MACD + Volume + Trend into one meta signal"""
    
    # Initialize scores from patterns (existing logic)
    bull_score = sum(p['strength'] for p in patterns if p['bias'] == 'bullish')
    bear_score = sum(p['strength'] for p in patterns if p['bias'] == 'bearish')

    last = df.iloc[-1]
    
    # 1. RSI Scoring (existing logic)
    rsi = last.get('RSI_14', np.nan)
    if not np.isnan(rsi):
        if rsi < 30: bull_score += 2
        elif rsi < 40: bull_score += 1
        elif rsi > 70: bear_score += 2
        elif rsi > 60: bear_score += 1

    # 2. MACD, Volume, and Trend Analysis (ENHANCED LOGIC HERE)
    macd_comment = "MACD data unavailable"
    try:
        macd_line = last.get('MACD_12_26_9')
        signal_line = last.get('MACDs_12_26_9')
        volume_mean = df['volume'].mean()
        
        # Check Trend Proxy (50-day SMA)
        sma_50 = last.get('SMA_50')
        ema_20 = last.get('EMA_20')
        trend_status = ""
        
        # if sma_50 is not None and last['close'] > sma_50:
        #     bull_score += 1
        #     trend_status = "Stock is trading above 50-day SMA (Upward Trend)."
        # elif sma_50 is not None and last['close'] < sma_50:
        #     bear_score += 1
        #     trend_status = "Stock is trading below 50-day SMA (Downward Trend)."
        # else:
        #     trend_status = "Trend is Neutral."
            
        
        if macd_line is not None and signal_line is not None:
            # --- BEARISH SCENARIO: MACD BELOW SIGNAL + HIGH SELLING VOLUME ---
            if macd_line < signal_line:
                bear_score += 2
                macd_state = "Bearish Crossover (MACD below Signal Line)."
                
                # Check for high selling volume (Red Candle & Volume > 1.5x Mean)
                is_selling_volume = last['close'] < last['open'] and last['volume'] > volume_mean * 1.5
                
                if is_selling_volume:
                    bear_score += 2
                    volume_state = "Confirmed by High Selling Volume."
                else:
                    volume_state = "Volume is not significantly high."

                macd_comment = f"{macd_state} {volume_state} {trend_status}"
                
            # --- BULLISH SCENARIO: MACD ABOVE SIGNAL + LIGHT SELLING VOLUME (Implied) ---
            elif macd_line > signal_line:
                bull_score += 2
                macd_state = "Bullish Crossover (MACD above Signal Line)."
                
                # Check for light selling volume (Red Candle & Volume < Mean) or Bullish Volume
                is_light_selling_or_bullish_volume = (last['close'] > last['open']) or \
                                                     (last['close'] < last['open'] and last['volume'] < volume_mean * 0.75)
                
                if is_light_selling_or_bullish_volume:
                    bull_score += 1
                    volume_state = "Volume supports momentum."
                else:
                    volume_state = "Volume is mixed."

                macd_comment = f"{macd_state} {volume_state} {trend_status}"
                
            else:
                macd_comment = "MACD is flat or data is too close to call. " + trend_status

    except Exception as e:
        macd_comment = f"MACD analysis failed: {e}"

    # 3. Final Meta Score Calculation (existing logic)
    total = bull_score - bear_score
    if total >= 5: meta = "STRONG BULLISH"
    elif 2 <= total < 5: meta = "📈 BULLISH"
    elif -1 <= total <= 1: meta = "⏸ NEUTRAL" # Adjusted to cover 0
    elif -4 <= total <= -2: meta = "📉 BEARISH"
    else: meta = "⚠ STRONG BEARISH"
    
    # Print the detailed MACD insight as requested
    print(f"\n📊 MACD Insight: {macd_comment}\n")

    return meta, {
        'bullish': bull_score,
        'bearish': bear_score,
        'net': total,
        'macd_comment': macd_comment
    }

# (The rest of the script, including get_and_analyze_data, detect_chart_patterns, 
# draw_pattern_on_chart, plot_chart, and main, remains unchanged from the previous correct version)
# ... (rest of the code) ...


# --- PATTERN DRAWING ---
def draw_pattern_on_chart(ax, df, pattern):
    """Draw visual pattern lines on the chart, now including triangles."""
    x_numeric = np.arange(len(df))
    pattern_name = pattern['name']
    positions = pattern.get('positions', {})
    bias_color = 'green' if pattern['bias'] == 'bullish' else ('red' if pattern['bias'] == 'bearish' else 'blue')

    # --- TRIANGLE DRAWING (NEW LOGIC) ---
    if 'Triangle' in pattern_name:
        sl_max = positions.get('sl_max')
        sl_min = positions.get('sl_min')
        interc_max = positions.get('interc_max')
        interc_min = positions.get('interc_min')
        max_points = positions.get('max_points', np.array([]))
        min_points = positions.get('min_points', np.array([]))

        if sl_max is not None and sl_min is not None and max_points.size > 0 and min_points.size > 0:
            # Determine the plotting range (start from the first pivot found)
            start_x = int(min(min_points[0], max_points[0])) if min_points.size and max_points.size else 0
            end_x = len(df) # Draw until the end of the chart

            # Calculate and draw Upper Trendline
            y_max_line = sl_max * x_numeric[start_x:end_x] + interc_max
            ax.plot(x_numeric[start_x:end_x], y_max_line, color=bias_color, linewidth=2, linestyle='-.', alpha=0.7)

            # Calculate and draw Lower Trendline
            y_min_line = sl_min * x_numeric[start_x:end_x] + interc_min
            ax.plot(x_numeric[start_x:end_x], y_min_line, color=bias_color, linewidth=2, linestyle='-.', alpha=0.7)

            # Label the pattern near the apex/end
            ax.text(end_x - 1, y_max_line[-1], f"{pattern_name} ({pattern['bias']})",
                    fontsize=10, color=bias_color, fontweight='bold',
                    ha='right', va='bottom',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=bias_color, alpha=0.8))
                    
    # --- DOUBLE BOTTOM DRAWING (EXISTING LOGIC) ---
    elif pattern_name == 'Double Bottom':
        left = positions.get('left_bottom')
        right = positions.get('right_bottom')
        peak = positions.get('peak')
        neckline = positions.get('neckline')

        if left and right and peak:
            x_points = [left[0], peak[0], right[0]]
            y_points = [left[1], peak[1], right[1]]
            ax.plot(x_points, y_points, color=bias_color, linewidth=3, marker='o', markersize=8, alpha=0.8, label='Double Bottom')
            ax.hlines(y=neckline, xmin=left[0], xmax=len(df)-1, colors=bias_color, linestyles='--', linewidth=2, alpha=0.6)
            mid_x = (left[0] + right[0]) / 2
            ax.text(mid_x, neckline * 1.02, 'Double Bottom\nNeckline', fontsize=10, color=bias_color, fontweight='bold', ha='center', va='bottom', bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=bias_color, alpha=0.9))

    # --- DOUBLE TOP DRAWING (EXISTING LOGIC) ---
    elif pattern_name == 'Double Top':
        left = positions.get('left_top')
        right = positions.get('right_top')
        trough = positions.get('trough')
        neckline = positions.get('neckline')

        if left and right and trough:
            x_points = [left[0], trough[0], right[0]]
            y_points = [left[1], trough[1], right[1]]
            ax.plot(x_points, y_points, color=bias_color, linewidth=3, marker='o', markersize=8, alpha=0.8, label='Double Top')
            ax.hlines(y=neckline, xmin=left[0], xmax=len(df)-1, colors=bias_color, linestyles='--', linewidth=2, alpha=0.6)
            mid_x = (left[0] + right[0]) / 2
            ax.text(mid_x, neckline * 0.98, 'Double Top\nNeckline', fontsize=10, color=bias_color, fontweight='bold', ha='center', va='top', bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=bias_color, alpha=0.9))
            
    # --- HEAD AND SHOULDERS DRAWING (EXISTING LOGIC) ---
    elif pattern_name == 'Head and Shoulders':
        ls = positions.get('left_shoulder')
        head = positions.get('head')
        rs = positions.get('right_shoulder')
        neckline = positions.get('neckline')

        if ls and head and rs:
            x_points = [ls[0], head[0], rs[0]]
            y_points = [ls[1], head[1], rs[1]]
            ax.plot(x_points, y_points, color=bias_color, linewidth=3, marker='o', markersize=8, alpha=0.8, label='H&S')
            ax.hlines(y=neckline, xmin=ls[0], xmax=len(df)-1, colors=bias_color, linestyles='--', linewidth=2, alpha=0.6)
            
    # --- CANDLESTICK DRAWING (EXISTING LOGIC) ---
    elif pattern_name in ['Hammer', 'Shooting Star']:
        candle_idx = positions.get('candle_idx')
        price = positions.get('price')

        if candle_idx is not None:
             y_offset = price * 0.05 if pattern_name == 'Hammer' else price * -0.05
             ax.annotate(pattern_name, xy=(candle_idx, price), xytext=(candle_idx, price + y_offset), fontsize=10, color=bias_color, fontweight='bold', ha='center', arrowprops=dict(arrowstyle='->', color=bias_color, lw=2), bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=bias_color, alpha=0.9))


# --- PLOTTING FUNCTION ---
def plot_chart(df, ticker, output_path=None):
    """Enhanced plotting with MACD, Volume, and labeled patterns"""

    # Detect chart patterns
    patterns = detect_chart_patterns(df)
    meta_signal, scores = combine_meta_signals(df, patterns)

    print(f"\n{'='*60}")
    print(f"DETECTED PATTERNS for {ticker}:")
    print(f"{'='*60}")
    for p in patterns:
        print(f"  • {p['name']} ({p['bias']}) - {p['justification']}")
    print(f"{'='*60}\n")

    # ----- Create figure with 3 rows (Price, Volume, MACD) -----
    df_plot = df.copy()
    fig = plt.figure(figsize=(20, 12))
    fig.suptitle(f'{ticker} Technical Analysis with Pattern Mapping + MACD',
                 fontsize=16, fontweight='bold', y=0.98)

    # Grid: [Price, Volume, MACD]
    gs = fig.add_gridspec(nrows=3, ncols=1, height_ratios=[3, 1, 1], hspace=0.05)
    ax_main = fig.add_subplot(gs[0])
    ax_vol = fig.add_subplot(gs[1], sharex=ax_main)
    ax_macd = fig.add_subplot(gs[2], sharex=ax_main) # Corrected subplot assignment

    # ----- Plot Candlestick + Moving Averages -----
    mpf.plot(
        df_plot,
        type='candle',
        style='yahoo',
        ax=ax_main,
        volume=ax_vol,
        mav=(20, 50),
        show_nontrading=False,
        xrotation=0 # Disable automatic x-rotation by mpf
    )

    # ----- Overlay patterns -----
    for pattern in patterns:
        draw_pattern_on_chart(ax_main, df_plot, pattern) # Pass df_plot for index consistency

    # ----- Meta Signal Annotation -----
    color = 'green' if 'BULL' in meta_signal else ('red' if 'BEAR' in meta_signal else 'blue')
    ax_main.text(0.02, 0.98, f'{meta_signal}\nScore: {scores["net"]}',
                 transform=ax_main.transAxes, fontsize=14, fontweight='bold',
                 color=color, va='top',
                 bbox=dict(boxstyle='round,pad=0.8', facecolor='white',
                           edgecolor=color, linewidth=2, alpha=0.9))

    # ----- MACD and Signal Line (FIXED MISSING LOGIC) -----
    macd_line = df_plot.get('MACD_12_26_9')
    signal_line = df_plot.get('MACDs_12_26_9')
    histogram = df_plot.get('MACDh_12_26_9')
    x_numeric = np.arange(len(df_plot))

    if macd_line is not None and signal_line is not None and histogram is not None:
        ax_macd.plot(x_numeric, macd_line, label='MACD Line', color='blue', linewidth=1.5)
        ax_macd.plot(x_numeric, signal_line, label='Signal Line', color='red', linewidth=1.5)
        ax_macd.bar(x_numeric, histogram, width=0.8,
                    color=['green' if h > 0 else 'red' for h in histogram],
                    label='Histogram')

        ax_macd.axhline(0, color='grey', linestyle='--', linewidth=1)
        ax_macd.set_ylabel('MACD', fontsize=12, fontweight='bold')
        ax_macd.legend(loc='upper right', fontsize=10, framealpha=0.9)
    else:
        ax_macd.text(0.5, 0.5, 'MACD Data Unavailable/Not Calculated', transform=ax_macd.transAxes, 
                     ha='center', va='center', fontsize=12, color='gray')


    # ----- Labeling and X-Axis Formatting -----
    ax_main.set_ylabel('Price (₹)', fontsize=12, fontweight='bold')
    ax_vol.set_ylabel('Volume', fontsize=12, fontweight='bold')
    
    plt.setp(ax_main.get_xticklabels(), visible=False)
    plt.setp(ax_vol.get_xticklabels(), visible=False)
    
    # Format X-axis for the bottom chart (MACD)
    ax_macd.set_xlabel('Date', fontsize=12, fontweight='bold')
    if len(df_plot) > 0:
        tick_indices = [i for i in x_numeric if i % 5 == 0 or i == len(df_plot) - 1]
        tick_labels = [df_plot.index[i].strftime('%Y-%m-%d') for i in tick_indices]
        ax_macd.set_xticks(tick_indices)
        ax_macd.set_xticklabels(tick_labels, rotation=45, ha='right', fontsize=10)

    # ----- Legends for price & volume charts -----
    ax_main.legend(['Candlestick', '20-day EMA', '50-day SMA'], loc='upper left', fontsize=10, framealpha=0.9)
    ax_vol.legend(['Volume'], loc='upper left', fontsize=10, framealpha=0.9)

    # ----- Save or Show -----
    fig.tight_layout(rect=[0, 0, 1, 0.96]) # Adjust rect for suptitle
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"💾 Chart saved at {output_path}")
    else:
        plt.show()


# --- MAIN EXECUTION ---
def main():
    print(f"\n{'='*60}")
    print(f"Stock Pattern Analysis with Visual Mapping")
    print(f"{'='*60}\n")
    
    df = get_and_analyze_data(TICKER) 

    if df is None:
        print("\nFailed to retrieve data.")
        return

    print(f"\nAnalyzing {TICKER} for patterns...")
    plot_chart(df, TICKER)
    print("\nAnalysis complete!")


if __name__ == '__main__':
    main()