import { Stock } from '@/types/stock';
import { StockCard } from '@/components/StockCard';
import { BarChart3, Volume2 } from 'lucide-react';

interface TrendingStocksProps {
  stocks: Stock[];
  onSelectStock: (stock: Stock) => void;
  onWatchlistToggle: (symbol: string) => void;
  isInWatchlist: (symbol: string) => boolean;
}

export const TrendingStocks = ({ stocks, onSelectStock, onWatchlistToggle, isInWatchlist }: TrendingStocksProps) => {
  // Sort by volume for trending (high volume indicates interest)
  const trendingByVolume = [...stocks].sort((a, b) => b.volume - a.volume).slice(0, 6);
  
  // Sort by absolute price change for momentum
  const trendingByMomentum = [...stocks].sort((a, b) => Math.abs(b.change) - Math.abs(a.change)).slice(0, 4);

  return (
    <div className="space-y-6">
      {/* High Volume Stocks */}
      <div>
        <div className="flex items-center space-x-2 mb-4">
          <Volume2 className="h-5 w-5 text-primary" />
          <h3 className="text-xl font-semibold text-foreground">High Volume Stocks</h3>
          <span className="text-sm text-muted-foreground">(Most Traded Today)</span>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {trendingByVolume.map((stock) => (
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

      {/* Momentum Stocks */}
      <div>
        <div className="flex items-center space-x-2 mb-4">
          <BarChart3 className="h-5 w-5 text-primary" />
          <h3 className="text-xl font-semibold text-foreground">Momentum Stocks</h3>
          <span className="text-sm text-muted-foreground">(Biggest Price Changes)</span>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {trendingByMomentum.map((stock) => (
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