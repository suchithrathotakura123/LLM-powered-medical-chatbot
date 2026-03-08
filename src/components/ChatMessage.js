import React from 'react';
import './ChatMessage.css';
import { User, Bot, Volume2, VolumeX } from 'lucide-react';

const ChatMessage = ({ message, onSpeak, isSpeaking }) => {
  const formatTime = (date) => {
    return new Date(date).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const handleSpeak = () => {
    if (onSpeak) {
      onSpeak();
    }
  };

  const handleStop = () => {
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
  };

  return (
    <div className={`message ${message.isUser ? 'user-message' : 'bot-message'}`}>
      <div className="message-avatar">
        {message.isUser ? (
          <User size={20} />
        ) : (
          <Bot size={20} />
        )}
      </div>
      <div className="message-content">
        <div className="message-text">
          {message.text.split('\n').map((line, i) => (
            <React.Fragment key={i}>
              {line}
              {i < message.text.split('\n').length - 1 && <br />}
            </React.Fragment>
          ))}
        </div>
        {message.sources && message.sources.length > 0 && (
          <div className="message-sources">
            <span className="sources-label">Sources:</span>
            {message.sources.map((source, i) => (
              <span key={i} className="source-tag">{source}</span>
            ))}
          </div>
        )}
        <div className="message-footer">
          <div className="message-time">{formatTime(message.timestamp)}</div>
          {!message.isUser && onSpeak && (
            <button
              className={`message-voice-button ${isSpeaking ? 'speaking' : ''}`}
              onClick={isSpeaking ? handleStop : handleSpeak}
              title={isSpeaking ? 'Stop speaking' : 'Speak message'}
            >
              {isSpeaking ? (
                <VolumeX size={14} />
              ) : (
                <Volume2 size={14} />
              )}
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default ChatMessage;

