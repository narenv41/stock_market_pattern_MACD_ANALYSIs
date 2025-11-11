import { useState, useEffect } from 'react';
import { Navigation } from '@/components/Navigation';
import { SearchBar } from '@/components/SearchBar';
import { StockDetails } from '@/components/StockDetails';
import { HomeSection } from '@/components/sections/HomeSection';
import { TopMovers } from '@/components/sections/TopMovers';
import { TrendingStocks } from '@/components/sections/TrendingStocks';
import { WatchlistSection } from '@/components/sections/WatchlistSection';
import { ThemeProvider } from '@/contexts/ThemeContext';
import { generateDynamicStockData } from '@/data/stockData';
import { useWatchlist } from '@/hooks/useWatchlist';
import { Stock } from '@/types/stock';

const StockTracker = () => {
  const [activeSection, setActiveSection] = useState('home');
  const [selectedStock, setSelectedStock] = useState<Stock | null>(null);
  const [showSearch, setShowSearch] = useState(false);
  const [stocks, setStocks] = useState<Stock[]>([]);
  const { watchlist, addToWatchlist, removeFromWatchlist, isInWatchlist } = useWatchlist();

  // Initialize stock data
  useEffect(() => {
    const stockData = generateDynamicStockData();
    setStocks(Object.values(stockData));
  }, []);

  // Simulate real-time updates every 10 seconds
  useEffect(() => {
  const interval = setInterval(async () => {
    const updatedData = await generateDynamicStockData();
    setStocks(Object.values(updatedData));
  }, 10000);

  return () => clearInterval(interval);
}, []);


  const handleWatchlistToggle = (symbol: string) => {
    if (isInWatchlist(symbol)) {
      removeFromWatchlist(symbol);
    } else {
      addToWatchlist(symbol);
    }
  };

  const handleSectionChange = (section: string) => {
    setActiveSection(section);
    setSelectedStock(null);
  };

  const handleStockSelect = (stock: Stock) => {
    setSelectedStock(stock);
    setActiveSection('details');
  };

  const renderContent = () => {
    if (selectedStock && activeSection === 'details') {
      return <StockDetails stock={selectedStock} />;
    }

    switch (activeSection) {
      case 'home':
        return (
          <HomeSection
            stocks={stocks}
            watchlist={watchlist}
            onSelectStock={handleStockSelect}
            onWatchlistToggle={handleWatchlistToggle}
            onSectionChange={handleSectionChange}
          />
        );
      case 'watchlist':
        return (
          <WatchlistSection
            stocks={stocks}
            watchlist={watchlist}
            onSelectStock={handleStockSelect}
            onWatchlistToggle={handleWatchlistToggle}
            onShowSearch={() => setShowSearch(true)}
          />
        );
      case 'movers':
        return (
          <TopMovers
            stocks={stocks}
            onSelectStock={handleStockSelect}
            onWatchlistToggle={handleWatchlistToggle}
            isInWatchlist={isInWatchlist}
          />
        );
      case 'trending':
        return (
          <TrendingStocks
            stocks={stocks}
            onSelectStock={handleStockSelect}
            onWatchlistToggle={handleWatchlistToggle}
            isInWatchlist={isInWatchlist}
          />
        );
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <Navigation
        activeSection={activeSection}
        onSectionChange={handleSectionChange}
        onSearchClick={() => setShowSearch(true)}
      />

      <SearchBar
        stocks={stocks}
        onSelectStock={handleStockSelect}
        onClose={() => setShowSearch(false)}
        isVisible={showSearch}
      />

      <main className="pt-20 pb-8">
        <div className="container mx-auto px-4">
          {renderContent()}
        </div>
      </main>
    </div>
  );
};

const Index = () => {
  return (
    <ThemeProvider>
      <StockTracker />
    </ThemeProvider>
  );
};

export default Index;
