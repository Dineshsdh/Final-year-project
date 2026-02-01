import React, { useRef, useEffect } from 'react';
import Message from './Message';
import WelcomeMessage from './WelcomeMessage';
import LoadingMessage from './LoadingMessage';

function ChatMessages({ messages, isLoading }) {
    const messagesEndRef = useRef(null);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages, isLoading]);

    return (
        <div className="chat-messages">
            {messages.length === 0 && !isLoading ? (
                <WelcomeMessage />
            ) : (
                <>
                    {messages.map((message) => (
                        <Message key={message.id} message={message} />
                    ))}
                    {isLoading && <LoadingMessage />}
                </>
            )}
            <div ref={messagesEndRef} />
        </div>
    );
}

export default ChatMessages;
