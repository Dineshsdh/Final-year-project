import React from 'react';

function DocumentItem({ document, onProcess, onDelete }) {
    return (
        <div className="document-item" data-id={document.id}>
            <div className="document-name" title={document.filename}>
                {document.filename}
            </div>
            <div className="document-meta">
                <span className={`document-badge ${document.processed ? 'processed' : 'pending'}`}>
                    {document.processed ? 'Processed' : 'Pending'}
                </span>
                <span>{document.chunk_count || 0} chunks</span>
            </div>
            <div className="document-actions">
                {!document.processed && (
                    <button
                        className="btn-process"
                        onClick={() => onProcess(document.id)}
                    >
                        Process
                    </button>
                )}
                <button
                    className="btn-delete"
                    onClick={() => onDelete(document.id)}
                >
                    Delete
                </button>
            </div>
        </div>
    );
}

function DocumentsList({ documents, onProcess, onDelete }) {
    if (documents.length === 0) {
        return <p className="empty-state">No documents uploaded yet</p>;
    }

    return (
        <div className="documents-list">
            {documents.map((doc) => (
                <DocumentItem
                    key={doc.id}
                    document={doc}
                    onProcess={onProcess}
                    onDelete={onDelete}
                />
            ))}
        </div>
    );
}

export default DocumentsList;
