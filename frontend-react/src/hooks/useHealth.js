import { useState, useEffect, useCallback } from 'react';
import { healthAPI } from '../api/api';

export function useHealth(pollInterval = 30000) {
    const [health, setHealth] = useState({
        backendOnline: false,
        ollamaAvailable: false,
        documentsIndexed: 0,
        vectorStoreSize: 0,
    });
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const checkHealth = useCallback(async () => {
        try {
            const data = await healthAPI.check();
            setHealth({
                backendOnline: true,
                ollamaAvailable: data.ollama_available,
                documentsIndexed: data.documents_indexed,
                vectorStoreSize: data.vector_store_size,
            });
            setError(null);
        } catch (err) {
            setHealth((prev) => ({
                ...prev,
                backendOnline: false,
                ollamaAvailable: false,
            }));
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        checkHealth();
        const interval = setInterval(checkHealth, pollInterval);
        return () => clearInterval(interval);
    }, [checkHealth, pollInterval]);

    return { health, loading, error, refresh: checkHealth };
}
