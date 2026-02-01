import { useState, useEffect, useCallback } from 'react';
import { documentsAPI } from '../api/api';

export function useDocuments() {
    const [documents, setDocuments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const loadDocuments = useCallback(async () => {
        try {
            setLoading(true);
            const data = await documentsAPI.list();
            setDocuments(data.documents);
            setError(null);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }, []);

    const uploadDocument = useCallback(async (file, onProgress) => {
        try {
            const result = await documentsAPI.upload(file);
            await loadDocuments();
            return result;
        } catch (err) {
            throw err;
        }
    }, [loadDocuments]);

    const processDocument = useCallback(async (documentId) => {
        try {
            const result = await documentsAPI.process(documentId);
            await loadDocuments();
            return result;
        } catch (err) {
            throw err;
        }
    }, [loadDocuments]);

    const deleteDocument = useCallback(async (documentId) => {
        try {
            await documentsAPI.delete(documentId);
            await loadDocuments();
        } catch (err) {
            throw err;
        }
    }, [loadDocuments]);

    useEffect(() => {
        loadDocuments();
    }, [loadDocuments]);

    return {
        documents,
        loading,
        error,
        refresh: loadDocuments,
        uploadDocument,
        processDocument,
        deleteDocument,
    };
}
