import React from 'react';

function StatusCard({ health }) {
    return (
        <div className="status-card">
            <h3>System Status</h3>
            <div className="status-item">
                <span className="status-label">Backend:</span>
                <span className={`status-value ${health.backendOnline ? 'online' : 'offline'}`}>
                    ●
                </span>
            </div>
            <div className="status-item">
                <span className="status-label">Ollama:</span>
                <span className={`status-value ${health.ollamaAvailable ? 'online' : 'offline'}`}>
                    ●
                </span>
            </div>
            <div className="status-item">
                <span className="status-label">Documents:</span>
                <span className="status-value">{health.documentsIndexed}</span>
            </div>
            <div className="status-item">
                <span className="status-label">Vectors:</span>
                <span className="status-value">{health.vectorStoreSize}</span>
            </div>
        </div>
    );
}

export default StatusCard;
