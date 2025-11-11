import { useEffect, useState, FC } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Stock } from "@/types/stock";
import { TrendingUp, TrendingDown, BarChart3 } from "lucide-react";
import { cn } from "@/lib/utils";
import { NewsSection } from "./NewsSection";

interface StockDetailsProps {
  stock: Stock;
}

type Analysis = {
  summary?: string;
  macd?: string;
};

type HistoricalDataItem = {
  date: string;
  price: number;
};

export const StockDetails: FC<StockDetailsProps> = ({ stock }) => {
  const [liveStockData, setLiveStockData] = useState<Stock>(stock);
  const [historicalData, setHistoricalData] = useState<HistoricalDataItem[]>([]);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [mode, setMode] = useState<"beginner" | "advanced">("beginner");

  const isGainer = liveStockData.change >= 0;

  // Fetch AI analysis + historical data when stock/mode changes
  useEffect(() => {
    async function fetchAnalysisAndHistoricalData() {
      setLoading(true);
      try {
        const res = await fetch(
          `http://localhost:8000/stock/${stock.symbol}?mode=${mode}`
        );
        const json = await res.json();

        if (json.metrics) setLiveStockData(json.metrics);
        setHistoricalData(json.historical || []);
      } catch (err) {
        console.error("Error fetching initial stock data:", err);
      } finally {
        setLoading(false);
      }
    }

    fetchAnalysisAndHistoricalData();
  }, [stock.symbol, mode]);

  // Fetch live metrics every 15s
  useEffect(() => {
    async function fetchLiveMetrics() {
      try {
        const res = await fetch(
          `http://localhost:8000/stock/${stock.symbol}?mode=${mode}`
        );
        const json = await res.json();
        if (json.metrics) setLiveStockData(json.metrics);
      } catch (err) {
        console.error("Error fetching live metrics:", err);
      }
    }

    const interval = window.setInterval(fetchLiveMetrics, 15000);
    return () => clearInterval(interval);
  }, [stock.symbol, mode]);

  // 🧠 Handle backend chart analysis (Flask)
  async function handleChartAnalysis() {
    try {
      const res = await fetch("http://localhost:8001/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ticker: stock.symbol }),
      });
      const json = await res.json();

      if (json.chart_url) {
        setAnalysis({
          summary: json.summary || "⚠️ No pattern data available for this stock.",
          macd: json.macd || "",
        });

        // Open generated chart
        window.open(json.chart_url, "_blank");
      } else {
        alert("Failed to generate chart analysis.");
      }
    } catch (err) {
      console.error("Error generating chart analysis:", err);
      alert("Error generating chart analysis.");
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-card p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-3xl font-bold text-foreground">{liveStockData.symbol}</h2>
            <p className="text-lg text-muted-foreground">{liveStockData.name}</p>
          </div>
          <div className="flex items-center space-x-2">
            {isGainer ? (
              <TrendingUp className="h-8 w-8 text-green-400" />
            ) : (
              <TrendingDown className="h-8 w-8 text-red-400" />
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center md:text-left">
            <div className="text-4xl font-bold text-foreground">
              ₹{liveStockData.price.toLocaleString()}
            </div>
            <div
              className={cn(
                "text-xl font-medium mt-1",
                isGainer ? "text-green-400" : "text-red-400"
              )}
            >
              {isGainer ? "+" : ""}₹{liveStockData.change.toFixed(2)} (
              {isGainer ? "+" : ""}
              {liveStockData.changePercent.toFixed(2)}%)
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-sm text-muted-foreground">Open</div>
              <div className="font-medium">₹{liveStockData.open.toLocaleString()}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">High</div>
              <div className="font-medium text-green-400">
                ₹{liveStockData.high.toLocaleString()}
              </div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Low</div>
              <div className="font-medium text-red-400">
                ₹{liveStockData.low.toLocaleString()}
              </div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Prev Close</div>
              <div className="font-medium">
                ₹{liveStockData.previousClose.toLocaleString()}
              </div>
            </div>
          </div>

          <div>
            <div className="text-sm text-muted-foreground">Volume</div>
            <div className="font-medium text-lg">
              {liveStockData.volume.toLocaleString()}
            </div>
          </div>
        </div>
      </div>

      {/* Chart */}
      <div className="glass-card p-6">
        <div className="flex items-center space-x-2 mb-4">
          <BarChart3 className="h-5 w-5 text-primary" />
          <h3 className="text-lg font-semibold">30-Day Price History</h3>
        </div>

        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={historicalData}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis
                dataKey="date"
                tick={{ fill: "hsl(var(--muted-foreground))" }}
                tickFormatter={(value) =>
                  new Date(value).toLocaleDateString("en-US", {
                    month: "short",
                    day: "numeric",
                  })
                }
              />
              <YAxis
                tick={{ fill: "hsl(var(--muted-foreground))" }}
                domain={["dataMin - 50", "dataMax + 50"]}
                tickFormatter={(value) => `₹${Number(value).toFixed(0)}`}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "hsl(var(--card))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px",
                  color: "hsl(var(--foreground))",
                }}
                labelFormatter={(label) => new Date(label).toLocaleDateString()}
                formatter={(value: any) => [`₹${value.toFixed(2)}`, "Price"]}
              />
              <Line
                type="monotone"
                dataKey="price"
                stroke="hsl(var(--primary))"
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 4, fill: "hsl(var(--primary))" }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Analyze Button */}
      <button
        onClick={handleChartAnalysis}
        className="px-4 py-2 bg-primary text-white rounded-lg"
      >
        Generate Chart Analysis
      </button>

      {/* Trend & Pattern Insights */}
      {analysis && (
        <div className="glass-card p-6 mt-4">
          <h3 className="text-lg font-semibold mb-2">Trend & Pattern Insights</h3>
          <p>{analysis.summary}</p>
          {analysis.macd && (
            <p className="text-sm text-muted-foreground mt-1">{analysis.macd}</p>
          )}
        </div>
      )}

      {/* News Section */}
      <NewsSection stock={stock} />
    </div>
  );
};
