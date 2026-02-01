import { useState, useCallback, useRef } from 'react';
import { queryAPI, voiceAPI } from '../api/api';

function generateConversationId() {
    return `conv-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

export function useChat() {
    const [messages, setMessages] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);
    const conversationIdRef = useRef(generateConversationId());

    const addMessage = useCallback((role, text, sources = null) => {
        const message = {
            id: `msg-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
            role,
            text,
            sources,
            timestamp: new Date(),
        };
        setMessages((prev) => [...prev, message]);
        return message.id;
    }, []);

    const addSystemMessage = useCallback((text) => {
        const message = {
            id: `sys-${Date.now()}`,
            role: 'system',
            text,
            timestamp: new Date(),
        };
        setMessages((prev) => [...prev, message]);
    }, []);

    const sendQuery = useCallback(async (query) => {
        if (!query.trim()) return;

        addMessage('user', query);
        setIsLoading(true);
        setError(null);

        try {
            const data = await queryAPI.send(
                query,
                conversationIdRef.current,
                5,
                true
            );
            addMessage('assistant', data.answer, data.sources);
        } catch (err) {
            setError(err.message);
            addMessage(
                'assistant',
                'Sorry, I encountered an error processing your query. Please make sure Ollama is running and try again.'
            );
        } finally {
            setIsLoading(false);
        }
    }, [addMessage]);

    const sendVoiceQuery = useCallback(async (audioBlob) => {
        setIsLoading(true);
        setError(null);

        try {
            const data = await voiceAPI.query(
                audioBlob,
                conversationIdRef.current
            );

            addMessage('user', data.transcribed_text);
            addMessage('assistant', data.answer, data.sources);

            if (data.audio_response_path) {
                const audioUrl = voiceAPI.getAudioUrl(data.audio_response_path);
                const audio = new Audio(audioUrl);
                audio.play().catch((err) => console.error('Audio playback error:', err));
            }

            return data;
        } catch (err) {
            setError(err.message);
            addMessage(
                'assistant',
                'Voice query failed. Make sure Whisper model is loaded.'
            );
            throw err;
        } finally {
            setIsLoading(false);
        }
    }, [addMessage]);

    const startNewChat = useCallback(() => {
        conversationIdRef.current = generateConversationId();
        setMessages([]);
        setError(null);
    }, []);

    return {
        messages,
        isLoading,
        error,
        sendQuery,
        sendVoiceQuery,
        addSystemMessage,
        startNewChat,
        conversationId: conversationIdRef.current,
    };
}
