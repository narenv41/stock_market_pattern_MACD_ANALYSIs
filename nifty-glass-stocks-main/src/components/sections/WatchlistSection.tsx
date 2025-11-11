import { Stock } from '@/types/stock';
import { StockCard } from '@/components/StockCard';
import { Star, Plus } from 'lucide-react';

interface WatchlistSectionProps {
  stocks: Stock[];
  watchlist: string[];
  onSelectStock: (stock: Stock) => void;
  onWatchlistToggle: (symbol: string) => void;
  onShowSearch: () => void;
}

export const WatchlistSection = ({ 
  stocks, 
  watchlist, 
  onSelectStock, 
  onWatchlistToggle,
  onShowSearch 
}: WatchlistSectionProps) => {
  const watchlistStocks = stocks.filter(stock => watchlist.includes(stock.symbol));

  if (watchlist.length === 0) {
    return (
      <div className="text-center py-12">
        <div className="glass-card p-8 max-w-md mx-auto">
          <Star className="h-16 w-16 text-muted-foreground mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-foreground mb-2">Your Watchlist is Empty</h3>
          <p className="text-muted-foreground mb-6">
            Add stocks to your watchlist to track them easily. Click the star icon on any stock card to add it.
          </p>
          <button
            onClick={onShowSearch}
            className="inline-flex items-center space-x-2 bg-primary text-primary-foreground px-6 py-3 rounded-lg hover:bg-primary/90 transition-colors"
          >
            <Plus className="h-4 w-4" />
            <span>Add Stocks to Watchlist</span>
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Star className="h-5 w-5 text-yellow-400" />
          <h3 className="text-xl font-semibold text-foreground">My Watchlist</h3>
          <span className="text-sm text-muted-foreground">({watchlist.length} stocks)</span>
        </div>
        <button
          onClick={onShowSearch}
          className="inline-flex items-center space-x-2 text-primary hover:text-primary/80 transition-colors"
        >
          <Plus className="h-4 w-4" />
          <span>Add More</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {watchlistStocks.map((stock) => (
          <StockCard
            key={stock.symbol}
            stock={stock}
            onClick={() => onSelectStock(stock)}
            onWatchlistToggle={() => onWatchlistToggle(stock.symbol)}
            isInWatchlist={true}
          />
        ))}
      </div>
    </div>
  );
};