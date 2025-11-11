import { useState, useEffect } from 'react';

export const useWatchlist = () => {
  const [watchlist, setWatchlist] = useState<string[]>([]);

  useEffect(() => {
    const saved = localStorage.getItem('stock-watchlist');
    if (saved) {
      setWatchlist(JSON.parse(saved));
    }
  }, []);

  const addToWatchlist = (symbol: string) => {
    const newWatchlist = [...watchlist, symbol];
    setWatchlist(newWatchlist);
    localStorage.setItem('stock-watchlist', JSON.stringify(newWatchlist));
  };

  const removeFromWatchlist = (symbol: string) => {
    const newWatchlist = watchlist.filter(s => s !== symbol);
    setWatchlist(newWatchlist);
    localStorage.setItem('stock-watchlist', JSON.stringify(newWatchlist));
  };

  const isInWatchlist = (symbol: string) => watchlist.includes(symbol);

  return {
    watchlist,
    addToWatchlist,
    removeFromWatchlist,
    isInWatchlist
  };
};