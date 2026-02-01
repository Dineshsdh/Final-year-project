import React, { useState, useRef, useCallback, useEffect } from 'react';

function VoiceModal({ isOpen, onClose, onVoiceQuery }) {
    const [isRecording, setIsRecording] = useState(false);
    const [error, setError] = useState(null);
    const mediaRecorderRef = useRef(null);
    const audioChunksRef = useRef([]);

    useEffect(() => {
        // Cleanup on unmount
        return () => {
            if (mediaRecorderRef.current && isRecording) {
                mediaRecorderRef.current.stop();
                mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
            }
        };
    }, [isRecording]);

    const startRecording = useCallback(async () => {
        try {
            setError(null);
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const mediaRecorder = new MediaRecorder(stream);
            mediaRecorderRef.current = mediaRecorder;
            audioChunksRef.current = [];

            mediaRecorder.ondataavailable = (event) => {
                audioChunksRef.current.push(event.data);
            };

            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
                stream.getTracks().forEach(track => track.stop());

                onClose();

                try {
                    await onVoiceQuery(audioBlob);
                } catch (err) {
                    console.error('Voice query error:', err);
                }
            };

            mediaRecorder.start();
            setIsRecording(true);
        } catch (err) {
            console.error('Recording error:', err);
            setError('Failed to access microphone');
        }
    }, [onClose, onVoiceQuery]);

    const stopRecording = useCallback(() => {
        if (mediaRecorderRef.current && isRecording) {
            mediaRecorderRef.current.stop();
            setIsRecording(false);
        }
    }, [isRecording]);

    const toggleRecording = useCallback(() => {
        if (isRecording) {
            stopRecording();
        } else {
            startRecording();
        }
    }, [isRecording, startRecording, stopRecording]);

    const handleClose = () => {
        if (isRecording) {
            stopRecording();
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
                    <h3>Voice Query</h3>
                    <button className="close-btn" onClick={handleClose}>
                        ×
                    </button>
                </div>
                <div className="modal-body">
                    <div className="voice-container">
                        <div className={`voice-visualizer ${isRecording ? 'recording' : ''}`}>
                            <div className="voice-icon">🎤</div>
                        </div>
                        <button
                            className="btn btn-primary btn-large"
                            onClick={toggleRecording}
                        >
                            <span>{isRecording ? 'Stop Recording' : 'Start Recording'}</span>
                        </button>
                        {error ? (
                            <p className="voice-hint" style={{ color: 'var(--danger-color)' }}>
                                {error}
                            </p>
                        ) : (
                            <p className="voice-hint">
                                {isRecording
                                    ? 'Recording... Click to stop and send'
                                    : 'Click to start recording your question'
                                }
                            </p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default VoiceModal;
