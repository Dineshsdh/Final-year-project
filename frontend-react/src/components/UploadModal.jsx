import React, { useState, useRef, useCallback } from 'react';

function UploadModal({ isOpen, onClose, onUpload }) {
    const [isDragOver, setIsDragOver] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [status, setStatus] = useState('');
    const [error, setError] = useState(false);
    const fileInputRef = useRef(null);

    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        setIsDragOver(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        setIsDragOver(false);
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        setIsDragOver(false);
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            uploadFile(files[0]);
        }
    }, []);

    const handleFileSelect = useCallback((e) => {
        const files = e.target.files;
        if (files.length > 0) {
            uploadFile(files[0]);
        }
    }, []);

    const uploadFile = async (file) => {
        setUploading(true);
        setProgress(0);
        setStatus('Uploading...');
        setError(false);

        // Simulate progress
        const progressInterval = setInterval(() => {
            setProgress((prev) => Math.min(prev + 10, 90));
        }, 100);

        try {
            const result = await onUpload(file);
            clearInterval(progressInterval);
            setProgress(100);
            setStatus('Upload complete!');

            setTimeout(() => {
                handleClose();
            }, 1000);

            return result;
        } catch (err) {
            clearInterval(progressInterval);
            setStatus('Upload failed!');
            setError(true);

            setTimeout(() => {
                setUploading(false);
                setProgress(0);
                setStatus('');
            }, 2000);
        }
    };

    const handleClose = () => {
        setUploading(false);
        setProgress(0);
        setStatus('');
        setError(false);
        if (fileInputRef.current) {
            fileInputRef.current.value = '';
        }
        onClose();
    };

    const handleOverlayClick = (e) => {
        if (e.target === e.currentTarget) {
            handleClose();
        }
    };

    if (!isOpen) return null;

    return (
        <div className={`modal-overlay ${isOpen ? 'active' : ''}`} onClick={handleOverlayClick}>
            <div className="modal-content">
                <div className="modal-header">
                    <h3>Upload Document</h3>
                    <button className="close-btn" onClick={handleClose}>
                        ×
                    </button>
                </div>
                <div className="modal-body">
                    {!uploading ? (
                        <div
                            className={`upload-area ${isDragOver ? 'drag-over' : ''}`}
                            onClick={() => fileInputRef.current?.click()}
                            onDragOver={handleDragOver}
                            onDragLeave={handleDragLeave}
                            onDrop={handleDrop}
                        >
                            <div className="upload-icon">📄</div>
                            <h4>Drop your file here or click to browse</h4>
                            <p>Supported: PDF, DOCX, TXT, PNG, JPG</p>
                            <input
                                type="file"
                                ref={fileInputRef}
                                onChange={handleFileSelect}
                                accept=".pdf,.docx,.doc,.txt,.png,.jpg,.jpeg"
                                hidden
                            />
                        </div>
                    ) : (
                        <div className="upload-progress">
                            <div className="progress-bar">
                                <div
                                    className="progress-fill"
                                    style={{ width: `${progress}%` }}
                                />
                            </div>
                            <p className={`upload-status ${error ? 'error' : ''}`}>
                                {status}
                            </p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default UploadModal;
