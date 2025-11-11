import pandas as pd
import numpy as np
import pandas_ta as ta
import mplfinance as mpf
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline
from datetime import datetime, timedelta
import yfinance as yf
import matplotlib.lines as mlines
import matplotlib.patches as mpatches

# ===============================================
# >>> CONFIGURATION BLOCK <<<
# ===============================================
TICKER = 'HDFCBANK.NS'
TIME_FRAME_DAYS = 180
# ===============================================


def get_and_analyze_data():
    """Fetches live data from Yahoo Finance"""
    try:
        end_date = datetime.today()
        start_date = end_date - timedelta(days=TIME_FRAME_DAYS + 100)

        print(f"Fetching data for {TICKER} from Yahoo Finance...")
        df = yf.download(TICKER, start=start_date, end=end_date,
                         progress=False, auto_adjust=False)

        if df.empty:
            print(f"Error: No data retrieved for {TICKER}")
            return None

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df.columns = [str(col).lower() for col in df.columns]

        df.ta.ema(length=20, append=True)
        df.ta.sma(length=50, append=True)
        df.ta.rsi(length=14, append=True)
        df.ta.macd(append=True)
        df.ta.adx(length=14, append=True)
        df.ta.obv(append=True)

        df = df.dropna()
        df = df.tail(TIME_FRAME_DAYS)

        print(f"Successfully retrieved {len(df)} days of data")
        return df

    except Exception as e:
        print(f"Error fetching data: {e}")
        return None


def detect_chart_patterns(df):
    """Enhanced pattern detection with position tracking for visual mapping"""
    patterns = []
    n = len(df)

    # --- DOUBLE BOTTOM with position tracking ---
    try:
        window = 10
        local_mins = df['low'][(df['low'].shift(1) > df['low']) &
                               (df['low'].shift(-1) > df['low'])]

        if len(local_mins) >= 2:
            bottom_lows = local_mins.nsmallest(2)

            if len(bottom_lows) == 2:
                low1, low2 = bottom_lows.iloc[0], bottom_lows.iloc[1]
                idx1 = df.index.get_loc(bottom_lows.index[0])
                idx2 = df.index.get_loc(bottom_lows.index[1])

                if abs(low1 - low2) / min(low1, low2) < 0.03:
                    start_idx = min(idx1, idx2)
                    end_idx = max(idx1, idx2)

                    if end_idx - start_idx > 5:
                        middle_high_idx = df.iloc[start_idx:end_idx +
                                                  1]['high'].idxmax()
                        middle_high = df.loc[middle_high_idx, 'high']

                        recent_close = df.iloc[-1]['close']
                        if recent_close > middle_high * 0.995:
                            patterns.append({
                                'name': 'Double Bottom',
                                'bias': 'bullish',
                                'strength': 3,
                                'justification': f'Two lows at {low1:.2f} and {low2:.2f}',
                                # STORE POSITIONS FOR DRAWING
                                'positions': {
                                    'left_bottom': (idx1, low1),
                                    'right_bottom': (idx2, low2),
                                    'peak': (df.index.get_loc(middle_high_idx), middle_high),
                                    'neckline': middle_high
                                }
                            })
    except Exception as e:
        print(f"Error in Double Bottom detection: {e}")

    # --- DOUBLE TOP with position tracking ---
    try:
        local_maxs = df['high'][(df['high'].shift(1) < df['high']) &
                                (df['high'].shift(-1) < df['high'])]

        if len(local_maxs) >= 2:
            top_highs = local_maxs.nlargest(2)

            if len(top_highs) == 2:
                high1, high2 = top_highs.iloc[0], top_highs.iloc[1]
                idx1 = df.index.get_loc(top_highs.index[0])
                idx2 = df.index.get_loc(top_highs.index[1])

                if abs(high1 - high2) / max(high1, high2) < 0.03:
                    start_idx = min(idx1, idx2)
                    end_idx = max(idx1, idx2)

                    if end_idx - start_idx > 5:
                        middle_low_idx = df.iloc[start_idx:end_idx +
                                                 1]['low'].idxmin()
                        middle_low = df.loc[middle_low_idx, 'low']

                        recent_close = df.iloc[-1]['close']
                        if recent_close < middle_low * 1.005:
                            patterns.append({
                                'name': 'Double Top',
                                'bias': 'bearish',
                                'strength': 3,
                                'justification': f'Two highs at {high1:.2f} and {high2:.2f}',
                                # STORE POSITIONS FOR DRAWING
                                'positions': {
                                    'left_top': (idx1, high1),
                                    'right_top': (idx2, high2),
                                    'trough': (df.index.get_loc(middle_low_idx), middle_low),
                                    'neckline': middle_low
                                }
                            })
    except Exception as e:
        print(f"Error in Double Top detection: {e}")

    # --- HEAD AND SHOULDERS with position tracking ---
    try:
        if n >= 60:
            window = 5
            peaks_mask = (df['high'].shift(window) < df['high']) & \
                         (df['high'].shift(-window) < df['high'])

            for i in range(window, len(df) - window):
                if peaks_mask.iloc[i]:
                    peaks_mask.iloc[i] = (
                        df['high'].iloc[i-window:i+window+1].max() == df['high'].iloc[i])

            peak_indices = df.index[peaks_mask].tolist()

            if len(peak_indices) >= 3:
                for i in range(len(peak_indices) - 2):
                    p1_idx = df.index.get_loc(peak_indices[i])
                    p2_idx = df.index.get_loc(peak_indices[i+1])
                    p3_idx = df.index.get_loc(peak_indices[i+2])

                    p1 = df.iloc[p1_idx]['high']
                    p2 = df.iloc[p2_idx]['high']
                    p3 = df.iloc[p3_idx]['high']

                    if p2 > p1 and p2 > p3:
                        shoulder_diff = abs(p1 - p3) / max(p1, p3)
                        if shoulder_diff < 0.05:
                            neckline_low = df.iloc[p1_idx:p3_idx +
                                                   1]['low'].min()

                            patterns.append({
                                'name': 'Head and Shoulders',
                                'bias': 'bearish',
                                'strength': 3,
                                'justification': f'H&S: LS:{p1:.2f}, H:{p2:.2f}, RS:{p3:.2f}',
                                # STORE POSITIONS
                                'positions': {
                                    'left_shoulder': (p1_idx, p1),
                                    'head': (p2_idx, p2),
                                    'right_shoulder': (p3_idx, p3),
                                    'neckline': neckline_low
                                }
                            })
                            break
    except Exception as e:
        print(f"Error in H&S detection: {e}")

    # --- Candlestick patterns (simpler, just mark the candle) ---
    try:
        last = df.iloc[-1]
        last_idx = len(df) - 1
        body = abs(last['close'] - last['open'])
        upper = last['high'] - max(last['close'], last['open'])
        lower = min(last['close'], last['open']) - last['low']

        if body > 0.001 * last['close']:
            if lower > 2 * body and upper < body and lower > 0.01 * last['close']:
                if len(df) >= 10 and df['close'].iloc[-10:-1].mean() > df['close'].iloc[-1]:
                    patterns.append({
                        'name': 'Hammer',
                        'bias': 'bullish',
                        'strength': 2,
                        'justification': f'Hammer candle at {last["close"]:.2f}',
                        'positions': {
                            'candle_idx': last_idx,
                            'price': last['close']
                        }
                    })

            if upper > 2 * body and lower < body and upper > 0.01 * last['close']:
                if len(df) >= 10 and df['close'].iloc[-10:-1].mean() < df['close'].iloc[-1]:
                    patterns.append({
                        'name': 'Shooting Star',
                        'bias': 'bearish',
                        'strength': 2,
                        'justification': f'Shooting Star at {last["close"]:.2f}',
                        'positions': {
                            'candle_idx': last_idx,
                            'price': last['close']
                        }
                    })
    except Exception as e:
        print(f"Error in candlestick detection: {e}")

    return patterns


def combine_meta_signals(df, patterns):
    """Signal combination logic"""
    bull_score = sum(p['strength'] for p in patterns if p['bias'] == 'bullish')
    bear_score = sum(p['strength'] for p in patterns if p['bias'] == 'bearish')

    last = df.iloc[-1]
    rsi = last.get('RSI_14', np.nan)

    if not np.isnan(rsi):
        if rsi < 30:
            bull_score += 2
        elif rsi < 40:
            bull_score += 1
        elif rsi > 70:
            bear_score += 2
        elif rsi > 60:
            bear_score += 1

    total = bull_score - bear_score

    if total >= 5:
        meta = "🚀 STRONG BULLISH"
    elif 2 <= total < 5:
        meta = "📈 BULLISH"
    elif total == 1:
        meta = "↗ SLIGHT BULLISH"
    elif total == 0:
        meta = "⏸ NEUTRAL"
    elif total == -1:
        meta = "↘ SLIGHT BEARISH"
    elif -4 <= total <= -2:
        meta = "📉 BEARISH"
    else:
        meta = "⚠ STRONG BEARISH"

    return meta, {'bullish': bull_score, 'bearish': bear_score, 'net': total}


def draw_pattern_on_chart(ax, df, pattern):
    """
    Draw visual pattern lines on the chart (like your example image)
    """
    x_numeric = np.arange(len(df))

    pattern_name = pattern['name']
    positions = pattern.get('positions', {})
    bias_color = 'green' if pattern['bias'] == 'bullish' else 'red'

    if pattern_name == 'Double Bottom':
        # Get positions
        left = positions.get('left_bottom')
        right = positions.get('right_bottom')
        peak = positions.get('peak')
        neckline = positions.get('neckline')

        if left and right and peak:
            # Draw the "W" shape connecting lines
            x_points = [left[0], peak[0], right[0]]
            y_points = [left[1], peak[1], right[1]]

            # Draw connecting lines with curve
            ax.plot(x_points, y_points, color=bias_color, linewidth=3,
                    marker='o', markersize=8, alpha=0.8, label='Double Bottom')

            # Draw neckline (horizontal)
            ax.hlines(y=neckline, xmin=left[0], xmax=len(df)-1,
                      colors=bias_color, linestyles='--', linewidth=2, alpha=0.6)

            # Add label
            mid_x = (left[0] + right[0]) / 2
            ax.text(mid_x, neckline * 1.02, 'Double Bottom\nNeckline',
                    fontsize=10, color=bias_color, fontweight='bold',
                    ha='center', va='bottom',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                              edgecolor=bias_color, alpha=0.9))

    elif pattern_name == 'Double Top':
        # Get positions
        left = positions.get('left_top')
        right = positions.get('right_top')
        trough = positions.get('trough')
        neckline = positions.get('neckline')

        if left and right and trough:
            # Draw the "M" shape
            x_points = [left[0], trough[0], right[0]]
            y_points = [left[1], trough[1], right[1]]

            ax.plot(x_points, y_points, color=bias_color, linewidth=3,
                    marker='o', markersize=8, alpha=0.8, label='Double Top')

            # Draw neckline
            ax.hlines(y=neckline, xmin=left[0], xmax=len(df)-1,
                      colors=bias_color, linestyles='--', linewidth=2, alpha=0.6)

            # Add label
            mid_x = (left[0] + right[0]) / 2
            ax.text(mid_x, neckline * 0.98, 'Double Top\nNeckline',
                    fontsize=10, color=bias_color, fontweight='bold',
                    ha='center', va='top',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                              edgecolor=bias_color, alpha=0.9))

    elif pattern_name == 'Head and Shoulders':
        ls = positions.get('left_shoulder')
        head = positions.get('head')
        rs = positions.get('right_shoulder')
        neckline = positions.get('neckline')

        if ls and head and rs:
            # Draw connecting lines
            x_points = [ls[0], head[0], rs[0]]
            y_points = [ls[1], head[1], rs[1]]

            ax.plot(x_points, y_points, color=bias_color, linewidth=3,
                    marker='o', markersize=8, alpha=0.8, label='H&S')

            # Neckline
            ax.hlines(y=neckline, xmin=ls[0], xmax=len(df)-1,
                      colors=bias_color, linestyles='--', linewidth=2, alpha=0.6)

            # Labels
            ax.text(ls[0], ls[1] * 1.01, 'LS', fontsize=9, color=bias_color,
                    fontweight='bold', ha='center')
            ax.text(head[0], head[1] * 1.01, 'Head', fontsize=9, color=bias_color,
                    fontweight='bold', ha='center')
            ax.text(rs[0], rs[1] * 1.01, 'RS', fontsize=9, color=bias_color,
                    fontweight='bold', ha='center')

    elif pattern_name in ['Hammer', 'Shooting Star']:
        candle_idx = positions.get('candle_idx')
        price = positions.get('price')

        if candle_idx is not None:
            # Draw arrow pointing to the candle
            y_offset = price * 0.05 if pattern_name == 'Hammer' else price * -0.05
            ax.annotate(pattern_name, xy=(candle_idx, price),
                        xytext=(candle_idx, price + y_offset),
                        fontsize=10, color=bias_color, fontweight='bold',
                        ha='center',
                        arrowprops=dict(arrowstyle='->',
                                        color=bias_color, lw=2),
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                                  edgecolor=bias_color, alpha=0.9))


def plot_chart(df, ticker):
    """Enhanced plotting with visual pattern mapping"""
    patterns = detect_chart_patterns(df)
    meta_signal, scores = combine_meta_signals(df, patterns)

    # Print detected patterns
    print(f"\n{'='*60}")
    print(f"DETECTED PATTERNS:")
    print(f"{'='*60}")
    for p in patterns:
        print(f"  • {p['name']} ({p['bias']}) - {p['justification']}")
    print(f"{'='*60}\n")

    # Prepare data
    df_plot = df.copy()

    # Create figure
    fig = plt.figure(figsize=(20, 10))
    fig.suptitle(f'{ticker} Technical Analysis with Pattern Mapping',
                 fontsize=16, fontweight='bold', y=0.98)

    gs = fig.add_gridspec(nrows=2, ncols=1, height_ratios=[3, 1], hspace=0.05)
    ax_main = fig.add_subplot(gs[0])
    ax_vol = fig.add_subplot(gs[1], sharex=ax_main)

    # Plot candlesticks with mplfinance
    mpf.plot(df_plot, type='candle', style='yahoo',
             ax=ax_main, volume=ax_vol, mav=(20, 50))

    # NOW DRAW PATTERNS ON TOP
    for pattern in patterns:
        draw_pattern_on_chart(ax_main, df, pattern)

    # Add meta signal
    color = 'green' if 'BULL' in meta_signal else (
        'red' if 'BEAR' in meta_signal else 'blue')
    ax_main.text(0.02, 0.98, f'{meta_signal}\nScore: {scores["net"]}',
                 transform=ax_main.transAxes, fontsize=14, fontweight='bold',
                 color=color, va='top',
                 bbox=dict(boxstyle='round,pad=0.8', facecolor='white',
                           edgecolor=color, linewidth=2, alpha=0.9))

    # Labels
    ax_main.set_ylabel('Price ($)', fontsize=12, fontweight='bold')
    ax_vol.set_ylabel('Volume', fontsize=12, fontweight='bold')
    ax_vol.set_xlabel('Date', fontsize=12, fontweight='bold')
    plt.setp(ax_main.get_xticklabels(), visible=False)

    # Add legend
    ax_main.legend(loc='upper left', fontsize=10, framealpha=0.9)

    fig.tight_layout()
    plt.show()


def main():
    print(f"\n{'='*60}")
    print(f"Stock Pattern Analysis with Visual Mapping")
    print(f"{'='*60}\n")

    df = get_and_analyze_data()

    if df is None:
        print("\nFailed to retrieve data.")
        return

    print(f"\nAnalyzing {TICKER} for patterns...")
    plot_chart(df, TICKER)
    print("\nAnalysis complete!")


if __name__ == '__main__':
    main()
