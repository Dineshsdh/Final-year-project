import React from 'react';

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function Message({ message }) {
    const { role, text, sources, timestamp } = message;

    const isUser = role === 'user';
    const isSystem = role === 'system';
    const avatar = isUser ? '👤' : isSystem ? 'ℹ️' : '🤖';
    const time = timestamp
        ? new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        : '';

    return (
        <div
            className={`message ${isUser ? 'user' : 'assistant'}`}
            style={isSystem ? { opacity: 0.7 } : undefined}
        >
            <div className="message-avatar">{avatar}</div>
            <div className="message-content">
                <div
                    className="message-text"
                    dangerouslySetInnerHTML={{ __html: escapeHtml(text) }}
                />
                {sources && sources.length > 0 && (
                    <div className="message-sources">
                        <div className="sources-title">Sources</div>
                        {sources.map((source, index) => (
                            <div key={index} className="source-item">
                                <div className="source-header">
                                    <span className="source-name">{source.filename}</span>
                                    <span className="source-score">
                                        Score: {(source.similarity_score * 100).toFixed(1)}%
                                    </span>
                                </div>
                                <div className="source-text">{source.chunk_text}</div>
                            </div>
                        ))}
                    </div>
                )}
                {time && <div className="message-time">{time}</div>}
            </div>
        </div>
    );
}

export default Message;
