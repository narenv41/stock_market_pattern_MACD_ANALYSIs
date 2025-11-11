export interface APIStockData {
  symbol: string;
  price: number;
  change: number;
  changePercent: number;
  volume: number;
  open: number;
  high: number;
  low: number;
  previousClose: number;
}

export interface APINewsItem {
  title: string;
  summary: string;
  source: string;
  timestamp: string;
  url?: string;
}

export interface AIAnalysis {
  overview: string;
  insights: string[];
  advice: string[];
}

// ✅ Update this URL if your FastAPI backend runs elsewhere (e.g., on a server)
const FASTAPI_BASE_URL = "http://127.0.0.1:8000";

// ------------------- Fetch Stock Data + AI Analysis -------------------
export const fetchStockDataFromAPI = async (symbol: string): Promise<{
  metrics: APIStockData;
  analysis: AIAnalysis;
  historical: any[];
}> => {
  try {
    const response = await fetch(`${FASTAPI_BASE_URL}/stock/${symbol}`);
    if (!response.ok) {
      throw new Error(`Backend error: ${response.statusText}`);
    }

    const data = await response.json();

    return {
      metrics: data.metrics,
      analysis: data.analysis,
      historical: data.historical,
    };
  } catch (error) {
    console.error("❌ Failed to fetch stock data:", error);
    throw error;
  }
};

// ------------------- Fetch Historical Data -------------------
export const fetchHistoricalDataFromAPI = async (symbol: string) => {
  try {
    const response = await fetch(`${FASTAPI_BASE_URL}/stock/${symbol}`);
    if (!response.ok) {
      throw new Error(`Backend error: ${response.statusText}`);
    }

    const data = await response.json();
    return data.historical;
  } catch (error) {
    console.error("❌ Failed to fetch historical data:", error);
    throw error;
  }
};

// ------------------- Fetch News (Optional, placeholder) -------------------
export const fetchStockNewsFromAPI = async (symbol: string): Promise<APINewsItem[]> => {
  console.log(`Fetching news for ${symbol} — not implemented yet.`);
  return [];
};

// ------------------- AI Analysis (Already handled by backend) -------------------
export const analyzeStockWithAI = async (symbol: string) => {
  try {
    const response = await fetch(`${FASTAPI_BASE_URL}/stock/${symbol}`);
    if (!response.ok) {
      throw new Error(`Backend error: ${response.statusText}`);
    }

    const data = await response.json();
    return data.analysis;
  } catch (error) {
    console.error("❌ Failed to analyze stock:", error);
    throw error;
  }
};
