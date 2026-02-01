import React from 'react';

function LoadingMessage() {
    return (
        <div className="message assistant">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
                <div className="loading">
                    <div className="loading-dot"></div>
                    <div className="loading-dot"></div>
                    <div className="loading-dot"></div>
                </div>
            </div>
        </div>
    );
}

export default LoadingMessage;
