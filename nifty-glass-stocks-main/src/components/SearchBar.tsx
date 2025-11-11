import { useState } from 'react';
import { Search, X } from 'lucide-react';
import { Stock } from '@/types/stock';

interface SearchBarProps {
  stocks: Stock[];
  onSelectStock: (stock: Stock) => void;
  onClose: () => void;
  isVisible: boolean;
}

export const SearchBar = ({ stocks, onSelectStock, onClose, isVisible }: SearchBarProps) => {
  const [searchQuery, setSearchQuery] = useState('');

  const filteredStocks = stocks.filter(stock =>
    stock.symbol.toLowerCase().includes(searchQuery.toLowerCase()) ||
    stock.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (!isVisible) return null;

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-start justify-center pt-20">
      <div className="glass-card max-w-2xl w-full mx-4 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">Search NIFTY 50 Stocks</h3>
          <button
            onClick={onClose}
            className="p-2 rounded-lg hover:bg-white/10 transition-colors"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="relative mb-4">
          <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search by symbol or company name..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-3 bg-input border border-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary text-foreground"
            autoFocus
          />
        </div>

        <div className="space-y-2 max-h-80 overflow-y-auto">
          {filteredStocks.map((stock) => (
            <button
              key={stock.symbol}
              onClick={() => {
                onSelectStock(stock);
                onClose();
              }}
              className="w-full p-4 text-left rounded-lg hover:bg-white/5 transition-colors border border-transparent hover:border-white/10"
            >
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">{stock.symbol}</div>
                  <div className="text-sm text-muted-foreground">{stock.name}</div>
                </div>
                <div className="text-right">
                  <div className="font-medium">₹{stock.price.toLocaleString()}</div>
                  <div className={`text-sm ${stock.change >= 0 ? 'stock-gain' : 'stock-loss'}`}>
                    {stock.change >= 0 ? '+' : ''}{stock.changePercent}%
                  </div>
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};