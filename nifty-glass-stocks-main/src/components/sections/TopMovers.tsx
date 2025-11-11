import { Stock } from '@/types/stock';
import { StockCard } from '@/components/StockCard';
import { TrendingUp, TrendingDown } from 'lucide-react';

interface TopMoversProps {
  stocks: Stock[];
  onSelectStock: (stock: Stock) => void;
  onWatchlistToggle: (symbol: string) => void;
  isInWatchlist: (symbol: string) => boolean;
}

export const TopMovers = ({ stocks, onSelectStock, onWatchlistToggle, isInWatchlist }: TopMoversProps) => {
  const sortedByChange = [...stocks].sort((a, b) => Math.abs(b.changePercent) - Math.abs(a.changePercent));
  const gainers = stocks.filter(s => s.change >= 0).sort((a, b) => b.changePercent - a.changePercent).slice(0, 3);
  const losers = stocks.filter(s => s.change < 0).sort((a, b) => a.changePercent - b.changePercent).slice(0, 3);

  return (
    <div className="space-y-6">
      {/* Top Gainers */}
      <div>
        <div className="flex items-center space-x-2 mb-4">
          <TrendingUp className="h-5 w-5 text-green-400" />
          <h3 className="text-xl font-semibold text-foreground">Top Gainers</h3>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {gainers.map((stock) => (
            <StockCard
              key={stock.symbol}
              stock={stock}
              onClick={() => onSelectStock(stock)}
              onWatchlistToggle={() => onWatchlistToggle(stock.symbol)}
              isInWatchlist={isInWatchlist(stock.symbol)}
            />
          ))}
        </div>
      </div>

      {/* Top Losers */}
      <div>
        <div className="flex items-center space-x-2 mb-4">
          <TrendingDown className="h-5 w-5 text-red-400" />
          <h3 className="text-xl font-semibold text-foreground">Top Losers</h3>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {losers.map((stock) => (
            <StockCard
              key={stock.symbol}
              stock={stock}
              onClick={() => onSelectStock(stock)}
              onWatchlistToggle={() => onWatchlistToggle(stock.symbol)}
              isInWatchlist={isInWatchlist(stock.symbol)}
            />
          ))}
        </div>
      </div>

      {/* All Top Movers */}
      <div>
        <h3 className="text-xl font-semibold text-foreground mb-4">All Movers (by Change %)</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {sortedByChange.slice(0, 6).map((stock) => (
            <StockCard
              key={stock.symbol}
              stock={stock}
              onClick={() => onSelectStock(stock)}
              onWatchlistToggle={() => onWatchlistToggle(stock.symbol)}
              isInWatchlist={isInWatchlist(stock.symbol)}
            />
          ))}
        </div>
      </div>
    </div>
  );
};