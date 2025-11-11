import os
import yfinance as yf
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from dotenv import load_dotenv
import json
from typing import Dict, Any, List

# Load environment variables from a .env file
load_dotenv()

# ------------------------------- FastAPI App Setup -------------------------------
app = FastAPI(
    title="Stock Analysis API",
    description="An API that fetches stock data and provides AI-driven analysis using Google Gemini.",
    version="1.0.0"
)

# A more flexible CORS setup for local development.
# This allows your frontend to connect from common localhost addresses.
origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://127.0.0.1",
    "http://127.0.0.1:8080",
    # Add the URL of your deployed frontend here for production
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------- Gemini AI Configuration -------------------------------
try:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")
    genai.configure(api_key=GEMINI_API_KEY)
except ValueError as e:
    print(f"Error: {e}")
    # You might want to handle this more gracefully, perhaps by disabling the AI feature
    # if the key is not present.
    GEMINI_API_KEY = None


# ------------------------------- Utility Functions -------------------------------
def format_symbol(symbol: str) -> str:
    """Ensures the stock symbol is in the correct format for NSE (.NS)."""
    if not symbol.endswith(".NS"):
        symbol += ".NS"
    return symbol.upper()

def fetch_stock_data_yf(ticker: str, period: str = "30d", interval: str = "1d") -> pd.DataFrame:
    """Fetches historical stock data from Yahoo Finance."""
    stock = yf.Ticker(ticker)
    df = stock.history(period=period, interval=interval)
    if df.empty:
        return pd.DataFrame()
    df.reset_index(inplace=True)
    # Ensure 'Date' column is present and correctly named
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
    elif 'Datetime' in df.columns:
        df.rename(columns={'Datetime': 'Date'}, inplace=True)
        df['Date'] = pd.to_datetime(df['Date'])
    return df

def summarise_metrics(df: pd.DataFrame) -> Dict[str, Any] | None:
    """Calculates key financial metrics from the stock data."""
    if df.empty or len(df) < 2:
        return None
    
    latest = df.iloc[-1]
    prev = df.iloc[-2]
    
    change = (latest["Close"] - prev["Close"]) / prev["Close"] * 100
    sma_3 = df["Close"].rolling(window=3).mean().iloc[-1] if len(df) >= 3 else None
    sma_5 = df["Close"].rolling(window=5).mean().iloc[-1] if len(df) >= 5 else None

    return {
        "latest_close": float(latest["Close"]),
        "prev_close": float(prev["Close"]),
        "percent_change": float(change),
        "sma_3": float(sma_3) if sma_3 and not pd.isna(sma_3) else None,
        "sma_5": float(sma_5) if sma_5 and not pd.isna(sma_5) else None,
    }

def generate_analysis_with_gemini(prompt_text: str) -> Dict[str, Any]:
    """
    Generates stock analysis using Gemini, ensuring the output is always JSON.
    This version is more robust and doesn't require manual string cleaning.
    """
    if not GEMINI_API_KEY:
        return {"error": "Gemini API key is not configured."}
        
    try:
        # Using a stable and recent model. "gemini-2.5-flash" is not a valid model name.
        model = genai.GenerativeModel("gemini-1.5-flash-latest")

        # This configuration forces the model to return a JSON object.
        generation_config = genai.types.GenerationConfig(
            response_mime_type="application/json"
        )
        
        # The prompt is now cleaner as JSON instructions are in the generation_config
        full_prompt = f"""
        Analyze the following stock data. Based on the data, provide a one-paragraph overview,
        three key insights, and three pieces of actionable advice.

        Stock Data:
        {prompt_text}
        
        Structure your response as a JSON object with three keys: "overview", "insights", and "advice".
        """

        response = model.generate_content(
            full_prompt,
            generation_config=generation_config
        )
        
        return json.loads(response.text)

    except Exception as e:
        print(f"Error generating Gemini analysis: {e}")
        # Return a structured error message that the frontend can handle
        return {
            "overview": "AI analysis could not be generated at this time.",
            "insights": [f"An error occurred: {e}"],
            "advice": ["Please try again later or check the server logs."]
        }

# ------------------------------- API Route -------------------------------
@app.get("/stock/{ticker}", summary="Get Stock Analysis", response_description="Detailed analysis of a single stock ticker")
def get_stock_analysis(ticker: str, mode: str = "beginner"):
    """
    Provides a comprehensive analysis of a stock ticker including:
    - Latest metrics from Yahoo Finance.
    - Historical price and volume data for charting.
    - AI-powered analysis from Google Gemini.
    
    - **ticker**: The stock symbol (e.g., 'RELIANCE' or 'TCS.NS').
    - **mode**: 'beginner' for simple terms or 'advanced' for technical analysis.
    """
    formatted_ticker = format_symbol(ticker)

    # Fetch stock data
    df = fetch_stock_data_yf(formatted_ticker)
    if df.empty:
        raise HTTPException(status_code=404, detail=f"No data found for ticker: {formatted_ticker}")
    
    metrics = summarise_metrics(df)
    if not metrics:
        raise HTTPException(status_code=404, detail=f"Not enough data to analyze ticker: {formatted_ticker}")

    # Prepare basic stock info
    stock_details = {
        "symbol": formatted_ticker,
        "name": yf.Ticker(formatted_ticker).info.get('longName', formatted_ticker),
        "price": metrics["latest_close"],
        "change": metrics["latest_close"] - metrics["prev_close"],
        "changePercent": metrics["percent_change"],
        "open": float(df["Open"].iloc[-1]),
        "high": float(df["High"].iloc[-1]),
        "low": float(df["Low"].iloc[-1]),
        "previousClose": metrics["prev_close"],
        "volume": int(df["Volume"].iloc[-1])
    }

    # Prepare historical data for charting
    historical = [
        {"date": row["Date"].strftime('%Y-%m-%d'), "price": float(row["Close"]), "volume": int(row["Volume"])}
        for index, row in df.iterrows()
    ]

    # Generate prompt for Gemini AI Analysis
    prompt_data = f"""
    - Ticker: {formatted_ticker}
    - Latest Close Price: {metrics['latest_close']:.2f}
    - Previous Close Price: {metrics['prev_close']:.2f}
    - 1-Day Change: {metrics['percent_change']:.2f}%
    - 3-Day Simple Moving Average: {metrics.get('sma_3', 'N/A')}
    - 5-Day Simple Moving Average: {metrics.get('sma_5', 'N/A')}
    """

    if mode == "beginner":
        prompt_context = f"Explain the data in beginner-friendly terms with simple investment advice."
    else: # advanced mode
        prompt_context = f"Provide a detailed technical analysis based on the data with a clear buy, hold, or sell suggestion."
    
    full_prompt = f"{prompt_context}\n\n{prompt_data}"
    
    analysis_json = generate_analysis_with_gemini(full_prompt)

    return {
        "ticker": formatted_ticker,
        "metrics": stock_details,
        "analysis": analysis_json,
        "historical": historical
    }

# To run this app:
# 1. Save it as main.py
# 2. In your terminal, run: uvicorn main:app --reload
