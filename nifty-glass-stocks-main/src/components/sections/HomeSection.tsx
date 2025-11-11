import { Stock } from '@/types/stock';
import { StockCard } from '@/components/StockCard';
import { TrendingUp, TrendingDown, Star, BarChart3 } from 'lucide-react';

interface HomeSectionProps {
  stocks: Stock[];
  watchlist: string[];
  onSelectStock: (stock: Stock) => void;
  onWatchlistToggle: (symbol: string) => void;
  onSectionChange: (section: string) => void;
}

export const HomeSection = ({ 
  stocks, 
  watchlist, 
  onSelectStock, 
  onWatchlistToggle,
  onSectionChange 
}: HomeSectionProps) => {
  const gainers = stocks.filter(s => s.change >= 0).sort((a, b) => b.changePercent - a.changePercent).slice(0, 3);
  const losers = stocks.filter(s => s.change < 0).sort((a, b) => a.changePercent - b.changePercent).slice(0, 3);
  const trending = [...stocks].sort((a, b) => b.volume - a.volume).slice(0, 4);
  const watchlistStocks = stocks.filter(stock => watchlist.includes(stock.symbol)).slice(0, 3);

  return (
    <div className="space-y-8">
      {/* Welcome Banner */}
      <div className="glass-card p-8 text-center relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-primary/10 to-purple-500/10" />
        <div className="relative z-10">
          <h1 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
            Welcome to NIFTY 50 Tracker
          </h1>
          <p className="text-xl text-muted-foreground mb-6">
            Track real-time stock data for top NIFTY companies with beautiful charts and insights
          </p>
          <div className="flex items-center justify-center space-x-6 text-sm text-muted-foreground">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-400 rounded-full" />
              <span>Real-time updates</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-primary rounded-full" />
              <span>Professional charts</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-yellow-400 rounded-full" />
              <span>Personal watchlist</span>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="glass-card p-4 text-center">
          <div className="text-2xl font-bold text-green-400">{gainers.length}</div>
          <div className="text-sm text-muted-foreground">Gainers Today</div>
        </div>
        <div className="glass-card p-4 text-center">
          <div className="text-2xl font-bold text-red-400">{losers.length}</div>
          <div className="text-sm text-muted-foreground">Losers Today</div>
        </div>
        <div className="glass-card p-4 text-center">
          <div className="text-2xl font-bold text-primary">{stocks.length}</div>
          <div className="text-sm text-muted-foreground">Stocks Tracked</div>
        </div>
        <div className="glass-card p-4 text-center">
          <div className="text-2xl font-bold text-yellow-400">{watchlist.length}</div>
          <div className="text-sm text-muted-foreground">In Watchlist</div>
        </div>
      </div>

      {/* Top Movers Preview */}
      <div>
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-2">
            <TrendingUp className="h-5 w-5 text-primary" />
            <h2 className="text-2xl font-semibold text-foreground">Top Movers</h2>
          </div>
          <button
            onClick={() => onSectionChange('movers')}
            className="text-primary hover:text-primary/80 transition-colors text-sm font-medium"
          >
            View All →
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Gainers */}
          <div>
            <div className="flex items-center space-x-2 mb-4">
              <TrendingUp className="h-4 w-4 text-green-400" />
              <h3 className="font-semibold text-green-400">Top Gainers</h3>
            </div>
            <div className="space-y-3">
              {gainers.map((stock) => (
                <StockCard
                  key={stock.symbol}
                  stock={stock}
                  onClick={() => onSelectStock(stock)}
                  onWatchlistToggle={() => onWatchlistToggle(stock.symbol)}
                  isInWatchlist={watchlist.includes(stock.symbol)}
                />
              ))}
            </div>
          </div>

          {/* Losers */}
          <div>
            <div className="flex items-center space-x-2 mb-4">
              <TrendingDown className="h-4 w-4 text-red-400" />
              <h3 className="font-semibold text-red-400">Top Losers</h3>
            </div>
            <div className="space-y-3">
              {losers.map((stock) => (
                <StockCard
                  key={stock.symbol}
                  stock={stock}
                  onClick={() => onSelectStock(stock)}
                  onWatchlistToggle={() => onWatchlistToggle(stock.symbol)}
                  isInWatchlist={watchlist.includes(stock.symbol)}
                />
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Trending Stocks Preview */}
      <div>
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-2">
            <BarChart3 className="h-5 w-5 text-primary" />
            <h2 className="text-2xl font-semibold text-foreground">Trending Stocks</h2>
          </div>
          <button
            onClick={() => onSectionChange('trending')}
            className="text-primary hover:text-primary/80 transition-colors text-sm font-medium"
          >
            View All →
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {trending.map((stock) => (
            <StockCard
              key={stock.symbol}
              stock={stock}
              onClick={() => onSelectStock(stock)}
              onWatchlistToggle={() => onWatchlistToggle(stock.symbol)}
              isInWatchlist={watchlist.includes(stock.symbol)}
            />
          ))}
        </div>
      </div>

      {/* Watchlist Preview */}
      {watchlist.length > 0 && (
        <div>
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-2">
              <Star className="h-5 w-5 text-yellow-400" />
              <h2 className="text-2xl font-semibold text-foreground">Your Watchlist</h2>
            </div>
            <button
              onClick={() => onSectionChange('watchlist')}
              className="text-primary hover:text-primary/80 transition-colors text-sm font-medium"
            >
              View All →
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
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
      )}
    </div>
  );
};