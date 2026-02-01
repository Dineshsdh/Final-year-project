import React from 'react';

function Header({ onNewChat, onVoiceClick }) {
    return (
        <header className="header">
            <div className="header-left">
                <h2>Chat with Your Documents</h2>
                <p>Ask questions about your uploaded documents</p>
            </div>
            <div className="header-right">
                <button className="btn btn-secondary" onClick={onNewChat}>
                    <span>➕</span> New Chat
                </button>
                <button
                    className="btn btn-secondary"
                    onClick={onVoiceClick}
                    title="Voice Query"
                >
                    <span>🎤</span>
                </button>
            </div>
        </header>
    );
}

export default Header;
