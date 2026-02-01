// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Helper function for API calls
async function apiCall(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;

    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                ...options.headers,
            },
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Request failed' }));
            throw new Error(error.detail || `HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`API Error [${endpoint}]:`, error);
        throw error;
    }
}

// Health API
export const healthAPI = {
    check: () => apiCall('/health/'),
};

// Documents API
export const documentsAPI = {
    list: () => apiCall('/documents/list'),

    upload: async (file) => {
        const formData = new FormData();
        formData.append('file', file);

        return apiCall('/documents/upload', {
            method: 'POST',
            body: formData,
        });
    },

    process: (documentId) => apiCall('/documents/process', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ document_id: documentId }),
    }),

    delete: (documentId) => apiCall(`/documents/${documentId}`, {
        method: 'DELETE',
    }),
};

// Query API
export const queryAPI = {
    send: (query, conversationId, topK = 5, includeSources = true) => apiCall('/query/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            query,
            conversation_id: conversationId,
            top_k: topK,
            include_sources: includeSources,
        }),
    }),
};

// Voice API
export const voiceAPI = {
    query: async (audioBlob, conversationId, topK = 5) => {
        const formData = new FormData();
        formData.append('audio', audioBlob, 'query.wav');
        formData.append('conversation_id', conversationId);
        formData.append('top_k', topK.toString());

        return apiCall('/voice/query', {
            method: 'POST',
            body: formData,
        });
    },

    getAudioUrl: (path) => `${API_BASE_URL}${path}`,
};

export { API_BASE_URL };
