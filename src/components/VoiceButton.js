import React from 'react';
import { Mic, MicOff } from 'lucide-react';
import './VoiceButton.css';

const VoiceButton = ({ isListening, onClick, disabled }) => {
  return (
    <button
      className={`voice-button ${isListening ? 'listening' : ''} ${disabled ? 'disabled' : ''}`}
      onClick={onClick}
      disabled={disabled}
      title={isListening ? 'Stop listening' : 'Start voice input'}
    >
      {isListening ? (
        <Mic size={20} className="pulse" />
      ) : (
        <MicOff size={20} />
      )}
    </button>
  );
};

export default VoiceButton;

