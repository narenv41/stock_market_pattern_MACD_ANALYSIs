"use client";

import { useEffect, useState } from "react";
import { Newspaper, ExternalLink, Clock } from "lucide-react";
import { Stock } from "@/types/stock";

interface NewsItem {
  title: string;
  summary: string;
  source: string;
  timestamp: string;
  url?: string;
}

interface NewsSectionProps {
  stock: Stock;
}

export const NewsSection = ({ stock }: NewsSectionProps) => {
  const [news, setNews] = useState<NewsItem[]>([]);
  const [companyName, setCompanyName] = useState<string>("");
  const [loading, setLoading] = useState(true);

  const GNEWS_API_KEY = "b3a669412407750a8ac031341780b47b"; // replace with your GNews API key

  // Fetch company name from Yahoo Finance (via CORS proxy)
  const fetchCompanyName = async (symbol: string) => {
    try {
      const url = encodeURIComponent(
        `https://query1.finance.yahoo.com/v7/finance/quote?symbols=${symbol}`
      );
      const res = await fetch(`https://api.allorigins.win/get?url=${url}`);
      const data = await res.json();
      const parsed = JSON.parse(data.contents);
      const result = parsed?.quoteResponse?.result?.[0];
      return result?.longName || result?.shortName || symbol;
    } catch (err) {
      console.error("Error fetching company name:", err);
      return symbol;
    }
  };

  // Fetch news from GNews API with stock-specific keywords
  const fetchNews = async (company: string) => {
    try {
      // Add stock-specific keywords to improve relevance
      const query = `${company} AND (stock OR shares OR "share price")`;
      const url = encodeURIComponent(
        `https://gnews.io/api/v4/search?q=${query}&token=${GNEWS_API_KEY}&lang=en&max=3`
      );

      const res = await fetch(`https://api.allorigins.win/get?url=${url}`);
      const data = await res.json();
      const parsed = JSON.parse(data.contents);

      if (!parsed.articles) return [];

      return parsed.articles.map((article: any) => ({
        title: article.title,
        summary: article.description || "",
        source: article.source.name,
        timestamp: article.publishedAt,
        url: article.url,
      }));
    } catch (err) {
      console.error("Error fetching news:", err);
      return [];
    }
  };

  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      const name = await fetchCompanyName(stock.symbol);
      setCompanyName(name);

      const newsData = await fetchNews(name);
      setNews(newsData);

      setLoading(false);
    };
    loadData();
  }, [stock.symbol]);

  if (loading) return <p>Loading news...</p>;

  return (
    <div className="glass-card p-6">
      <div className="flex items-center space-x-2 mb-6">
        <Newspaper className="h-5 w-5 text-primary" />
        <h3 className="text-lg font-semibold">Latest News & Analysis</h3>
      </div>

      <div className="space-y-4">
        {news.length === 0 && <p>No recent news found for {companyName}</p>}

        {news.map((item, index) => (
          <a
            key={index}
            href={item.url}
            target="_blank"
            rel="noopener noreferrer"
            className="block border border-border rounded-lg p-4 hover:bg-muted/50 transition-colors"
          >
            <div className="flex items-start justify-between mb-2">
              <h4 className="font-medium text-foreground line-clamp-2 flex-1">{item.title}</h4>
              <ExternalLink className="h-4 w-4 text-muted-foreground ml-2 flex-shrink-0" />
            </div>

            <p className="text-sm text-muted-foreground mb-3 line-clamp-2">{item.summary}</p>

            <div className="flex items-center justify-between text-xs text-muted-foreground">
              <span className="font-medium">{item.source}</span>
              <div className="flex items-center space-x-1">
                <Clock className="h-3 w-3" />
                <span>{item.timestamp ? new Date(item.timestamp).toLocaleString() : ""}</span>
              </div>
            </div>
          </a>
        ))}
      </div>

      <div className="mt-4 p-3 bg-muted/30 rounded-lg">
        <p className="text-xs text-muted-foreground">
          <strong>Note:</strong> News is fetched from GNews.io using your API key. Yahoo Finance
          data uses a CORS proxy to avoid browser restrictions.
        </p>
      </div>
    </div>
  );
};