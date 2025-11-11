from flask import Flask, request, jsonify
from analysis.analyzer import get_and_analyze_data, plot_chart, detect_chart_patterns, combine_meta_signals
import os
from flask_cors import CORS

app = Flask(__name__)
app.config['CHART_FOLDER'] = 'static/charts'
CORS(app, resources={r"/*": {"origins": "*"}})

os.makedirs(app.config['CHART_FOLDER'], exist_ok=True)


@app.route('/analyze', methods=['POST'])
def analyze_stock():
    """Run full chart pattern analysis for a given stock symbol"""
    data = request.get_json()
    ticker = data.get('ticker')

    if not ticker:
        return jsonify({"error": "Missing ticker symbol"}), 400

    df = get_and_analyze_data(ticker)
    if df is None or df.empty:
        return jsonify({"error": "Failed to fetch stock data"}), 500

    # ✅ Detect chart patterns
    detected_patterns = detect_chart_patterns(df)

    # ✅ Combine signals (for overall direction)
    meta_label, scores = combine_meta_signals(df, detected_patterns)
    macd_insight = scores.get("macd_comment", "No MACD insight available")

    # ✅ Decide simplified prediction label
    if "BULLISH" in meta_label:
        pattern_prediction = "upward"
    elif "BEARISH" in meta_label:
        pattern_prediction = "downward"
    else:
        pattern_prediction = "neutral"

    # ✅ Save chart with labeled patterns
    output_path = os.path.join(app.config['CHART_FOLDER'], f"{ticker}.png")
    plot_chart(df, ticker, output_path)

    # ✅ Create readable pattern summary
    if detected_patterns:
        pattern_summaries = [
            f"{p['name']} ({p['bias']}) - {p['justification']}"
            for p in detected_patterns
        ]
        pattern_summary = "\n".join(pattern_summaries)
    else:
        pattern_summary = "No patterns detected."

    # ✅ Construct full summary text
    summary_text = (
        f"Overall trend: {meta_label}\n\n"
        f"Detected Patterns:\n{pattern_summary}\n\n"
        f"MACD Insight:\n{macd_insight}"
    )

    # ✅ Send to frontend
    return jsonify({
        "summary": summary_text,
        "macd": macd_insight,
        "patterns": detected_patterns,
        "chart_url": f"http://localhost:8001/{output_path}"
    })


 


if __name__ == '__main__':
    app.run(port=8001, debug=True)
