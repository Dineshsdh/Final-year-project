import React from 'react';

function WelcomeMessage() {
    return (
        <div className="welcome-message">
            <div className="welcome-icon">👋</div>
            <h3>Welcome to FusionSeek!</h3>
            <p>
                Upload documents and start asking questions. I can help you find
                information across all your documents.
            </p>
            <div className="feature-pills">
                <span className="pill">📄 PDF & DOCX</span>
                <span className="pill">🖼️ Image OCR</span>
                <span className="pill">🌏 Indic Languages</span>
                <span className="pill">🎤 Voice Queries</span>
            </div>
        </div>
    );
}

export default WelcomeMessage;
