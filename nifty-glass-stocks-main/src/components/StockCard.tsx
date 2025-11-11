import { Star, TrendingUp, TrendingDown } from 'lucide-react';
import { Stock } from '@/types/stock';
import { cn } from '@/lib/utils';

interface StockCardProps {
  stock: Stock;
  onClick: () => void;
  onWatchlistToggle?: () => void;
  isInWatchlist?: boolean;
  showWatchlistButton?: boolean;
}

export const StockCard = ({ 
  stock, 
  onClick, 
  onWatchlistToggle, 
  isInWatchlist = false, 
  showWatchlistButton = true 
}: StockCardProps) => {
  const isGainer = stock.change >= 0;

  return (
    <div 
      className="glass-card p-4 hover:bg-white/10 transition-all duration-200 cursor-pointer group"
      onClick={onClick}
    >
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="font-semibold text-foreground">{stock.symbol}</h3>
          <p className="text-sm text-muted-foreground truncate">{stock.name}</p>
        </div>
        {showWatchlistButton && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              onWatchlistToggle?.();
            }}
            className={cn(
              "p-2 rounded-lg transition-colors",
              isInWatchlist
                ? "text-yellow-400 hover:text-yellow-300"
                : "text-muted-foreground hover:text-foreground hover:bg-white/10"
            )}
          >
            <Star className={cn("h-4 w-4", isInWatchlist && "fill-current")} />
          </button>
        )}
      </div>

      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-2xl font-bold">₹{stock.price.toLocaleString()}</span>
          <div className="flex items-center space-x-1">
            {isGainer ? (
              <TrendingUp className="h-4 w-4 text-green-400" />
            ) : (
              <TrendingDown className="h-4 w-4 text-red-400" />
            )}
          </div>
        </div>
        
        <div className="flex items-center justify-between">
          <span className={cn(
            "text-sm font-medium",
            isGainer ? "text-green-400" : "text-red-400"
          )}>
            {isGainer ? '+' : ''}₹{stock.change.toFixed(2)}
          </span>
          <span className={cn(
            "text-sm font-medium",
            isGainer ? "text-green-400" : "text-red-400"
          )}>
            {isGainer ? '+' : ''}{stock.changePercent.toFixed(2)}%
          </span>
        </div>

        <div className="text-xs text-muted-foreground">
          Vol: {stock.volume.toLocaleString()}
        </div>
      </div>
    </div>
  );
};