import { StockData, Stock } from "@/types/stock";

// ----------------------------- CONFIG -----------------------------
const FASTAPI_BASE_URL = "http://127.0.0.1:8000";

// ----------------------------- BASE STOCK LIST -----------------------------
const baseData = {
  RELIANCE: { name: "Reliance Industries" },
  TCS: { name: "Tata Consultancy Services" },
  INFY: { name: "Infosys" },
  HDFCBANK: { name: "HDFC Bank" },
  ICICIBANK: { name: "ICICI Bank" },
  LT: { name: "Larsen & Toubro" },
  SBIN: { name: "State Bank of India" },
  KOTAKBANK: { name: "Kotak Mahindra Bank" },
  MARUTI: { name: "Maruti Suzuki" },
};

// ----------------------------- FETCH FROM BACKEND -----------------------------
const fetchFromBackend = async (symbol: string): Promise<Stock | null> => {
  try {
    const res = await fetch(`${FASTAPI_BASE_URL}/stock/${symbol}`);
    if (!res.ok) throw new Error(`Failed to fetch stock data for ${symbol}`);

    const data = await res.json();
    const metrics = data.metrics;

    return {
      symbol,
      name: metrics.name || baseData[symbol as keyof typeof baseData].name,
      price: metrics.price,
      change: metrics.change,
      changePercent: metrics.changePercent,
      volume: metrics.volume,
      open: metrics.open,
      high: metrics.high,
      low: metrics.low,
      previousClose: metrics.previousClose,
    };
  } catch (err) {
    console.error(`❌ Error fetching ${symbol}:`, err);
    return null;
  }
};

// ----------------------------- MAIN FUNCTION -----------------------------
export const generateDynamicStockData = async (): Promise<StockData> => {
  const stockData: StockData = {};

  // Fetch data for all 10 stocks in parallel
  const symbols = Object.keys(baseData);

  const results = await Promise.all(
    symbols.map(async (symbol) => {
      const liveData = await fetchFromBackend(symbol);
      if (liveData) {
        stockData[symbol] = liveData;
      } else {
        // fallback mock if API fails
        stockData[symbol] = {
          symbol,
          name: baseData[symbol as keyof typeof baseData].name,
          price: Math.round(Math.random() * 1000 + 1000),
          change: 0,
          changePercent: 0,
          volume: 0,
          open: 0,
          high: 0,
          low: 0,
          previousClose: 0,
        };
      }
    })
  );

  await Promise.all(results);
  return stockData;
};

// ----------------------------- HISTORICAL GENERATOR (same as before) -----------------------------
export const generateHistoricalData = (stock: Stock, days = 30) => {
  const data = [];
  const now = new Date();

  for (let i = days; i >= 0; i--) {
    const date = new Date(now.getTime() - i * 24 * 60 * 60 * 1000);
    const variance = (Math.random() - 0.5) * 100;
    const price = stock.price + variance;

    data.push({
      date: date.toISOString().split("T")[0],
      price: Math.round(price * 100) / 100,
      volume: Math.floor(Math.random() * 500000) + 50000,
    });
  }

  return data;
};

// ----------------------------- SINGLE STOCK FETCHER -----------------------------
export const fetchStockData = async (symbol: string): Promise<Stock> => {
  const data = await fetchFromBackend(symbol);
  if (data) return data;

  // fallback to placeholder if backend fails
  return {
    symbol,
    name: baseData[symbol as keyof typeof baseData].name,
    price: 0,
    change: 0,
    changePercent: 0,
    volume: 0,  
    open: 0,
    high: 0,
    low: 0,
    previousClose: 0,
  };
};
