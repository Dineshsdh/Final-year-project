import React, { useState, useCallback } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import ChatMessages from './components/ChatMessages';
import ChatInput from './components/ChatInput';
import UploadModal from './components/UploadModal';
import VoiceModal from './components/VoiceModal';
import { useHealth } from './hooks/useHealth';
import { useDocuments } from './hooks/useDocuments';
import { useChat } from './hooks/useChat';
import './App.css';

function App() {
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [isVoiceModalOpen, setIsVoiceModalOpen] = useState(false);

  // Custom hooks
  const { health, refresh: refreshHealth } = useHealth();
  const {
    documents,
    uploadDocument,
    processDocument,
    deleteDocument,
    refresh: refreshDocuments
  } = useDocuments();
  const {
    messages,
    isLoading,
    sendQuery,
    sendVoiceQuery,
    addSystemMessage,
    startNewChat
  } = useChat();

  // Handlers
  const handleUpload = useCallback(async (file) => {
    const result = await uploadDocument(file);
    addSystemMessage(`Document "${file.name}" uploaded successfully!`);

    // Auto-process the document
    if (result && result.id) {
      try {
        addSystemMessage('Processing document...');
        const processResult = await processDocument(result.id);
        addSystemMessage(`Document processed! Created ${processResult.chunks_created} chunks.`);
        refreshHealth();
      } catch (err) {
        addSystemMessage(`Failed to process document: ${err.message}`);
      }
    }

    return result;
  }, [uploadDocument, processDocument, addSystemMessage, refreshHealth]);

  const handleProcessDocument = useCallback(async (documentId) => {
    try {
      addSystemMessage('Processing document...');
      const result = await processDocument(documentId);
      addSystemMessage(`Document processed! Created ${result.chunks_created} chunks.`);
      refreshHealth();
    } catch (err) {
      addSystemMessage(`Failed to process document: ${err.message}`);
    }
  }, [processDocument, addSystemMessage, refreshHealth]);

  const handleDeleteDocument = useCallback(async (documentId) => {
    if (!window.confirm('Are you sure you want to delete this document?')) {
      return;
    }
    try {
      await deleteDocument(documentId);
      addSystemMessage('Document deleted successfully');
      refreshHealth();
    } catch (err) {
      addSystemMessage(`Failed to delete document: ${err.message}`);
    }
  }, [deleteDocument, addSystemMessage, refreshHealth]);

  const handleVoiceQuery = useCallback(async (audioBlob) => {
    await sendVoiceQuery(audioBlob);
  }, [sendVoiceQuery]);

  return (
    <div className="app-container">
      <Sidebar
        health={health}
        documents={documents}
        onUploadClick={() => setIsUploadModalOpen(true)}
        onProcessDocument={handleProcessDocument}
        onDeleteDocument={handleDeleteDocument}
      />

      <main className="main-content">
        <Header
          onNewChat={startNewChat}
          onVoiceClick={() => setIsVoiceModalOpen(true)}
        />

        <div className="chat-container">
          <ChatMessages messages={messages} isLoading={isLoading} />
          <ChatInput onSend={sendQuery} disabled={isLoading} />
        </div>
      </main>

      <UploadModal
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        onUpload={handleUpload}
      />

      <VoiceModal
        isOpen={isVoiceModalOpen}
        onClose={() => setIsVoiceModalOpen(false)}
        onVoiceQuery={handleVoiceQuery}
      />
    </div>
  );
}

export default App;
