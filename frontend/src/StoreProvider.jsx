import React, { createContext, useContext, useEffect, useState } from 'react';
import axios from 'axios'

const StoreContext = createContext();

export function StoreProvider({ children }) {
  const [config, setConfig] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchConfig = async () => {
      try {
        setLoading(true);
        const response = await axios.get('/mandates/config');
        setConfig(response.data);
        setLoading(false);
      } catch (err) {
        setError(err.message);
        setLoading(false);
      }
    };

    fetchConfig();
  }, [])


  const store = {
    config,
    setConfig,
    loading,
    error
  };

  return (
    <StoreContext.Provider value={store}>
      {children}
    </StoreContext.Provider>
  );
}

// Custom hook to use the store
export function useStore() {
  return useContext(StoreContext);
}
