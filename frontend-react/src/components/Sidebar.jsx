import React from 'react';
import StatusCard from './StatusCard';
import DocumentsList from './DocumentsList';

function Sidebar({
    health,
    documents,
    onUploadClick,
    onProcessDocument,
    onDeleteDocument
}) {
    return (
        <aside className="sidebar">
            <div className="sidebar-header">
                <div className="logo">
                    <div className="logo-icon">🔍</div>
                    <h1>FusionSeek</h1>
                </div>
                <p className="tagline">Offline Multimodal RAG</p>
            </div>

            <div className="sidebar-content">
                <StatusCard health={health} />

                <div className="documents-section">
                    <h3>My Documents</h3>
                    <DocumentsList
                        documents={documents}
                        onProcess={onProcessDocument}
                        onDelete={onDeleteDocument}
                    />
                </div>

                <button className="btn btn-primary" onClick={onUploadClick}>
                    <span>📁</span> Upload Document
                </button>
            </div>
        </aside>
    );
}

export default Sidebar;
