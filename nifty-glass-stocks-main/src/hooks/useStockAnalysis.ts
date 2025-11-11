import { useEffect, useState } from "react";

export function useStockAnalysis(symbol: string, mode: "beginner" | "advanced" = "beginner") {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchAnalysis() {
      try {
        const res = await fetch(`http://localhost:8000/stock/${symbol}?mode=${mode}`);
        const json = await res.json();
        setData(json);
      } catch (err) {
        console.error("Error fetching stock analysis", err);
      } finally {
        setLoading(false);
      }
    }
    fetchAnalysis();
  }, [symbol, mode]);

  return { data, loading };
}
