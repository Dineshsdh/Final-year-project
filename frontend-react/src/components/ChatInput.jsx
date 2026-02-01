import React, { useState, useRef, useCallback, useEffect } from 'react';

function ChatInput({ onSend, disabled }) {
    const [query, setQuery] = useState('');
    const textareaRef = useRef(null);

    const autoResize = useCallback(() => {
        const textarea = textareaRef.current;
        if (textarea) {
            textarea.style.height = 'auto';
            textarea.style.height = `${textarea.scrollHeight}px`;
        }
    }, []);

    useEffect(() => {
        autoResize();
    }, [query, autoResize]);

    const handleSubmit = useCallback(() => {
        if (query.trim() && !disabled) {
            onSend(query.trim());
            setQuery('');
        }
    }, [query, disabled, onSend]);

    const handleKeyDown = useCallback((e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit();
        }
    }, [handleSubmit]);

    return (
        <div className="input-area">
            <div className="input-container">
                <textarea
                    ref={textareaRef}
                    className="query-input"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask a question about your documents..."
                    rows={1}
                    disabled={disabled}
                />
                <button
                    className="send-btn"
                    onClick={handleSubmit}
                    disabled={!query.trim() || disabled}
                >
                    <span>📤</span>
                </button>
            </div>
            <div className="input-footer">
                <span className="hint">Press Enter to send, Shift + Enter for new line</span>
            </div>
        </div>
    );
}

export default ChatInput;
