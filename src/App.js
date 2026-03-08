import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import ChatMessage from './components/ChatMessage';
import VoiceButton from './components/VoiceButton';
import FileUpload from './components/FileUpload';
import { MessageCircle, Send, Mic, MicOff, Volume2, VolumeX, FileText, X } from 'lucide-react';
import axios from 'axios';

const API_URL = 'http://localhost:5000/api/v1';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [showFileUpload, setShowFileUpload] = useState(false);
  
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const synthRef = useRef(null);

  useEffect(() => {
    // Initialize Web Speech API
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = true; // Keep listening until manually stopped
      recognitionRef.current.interimResults = true; // Show interim results
      recognitionRef.current.lang = 'en-US';

      let finalTranscript = '';

      recognitionRef.current.onresult = (event) => {
        let interimTranscript = '';
        
        // Process all results
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            finalTranscript += transcript + ' ';
          } else {
            interimTranscript += transcript;
          }
        }
        
        // Update input with both final and interim results
        setInputText(finalTranscript + interimTranscript);
      };

      recognitionRef.current.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        
        // Don't stop listening for these errors, let user manually stop
        if (event.error === 'no-speech') {
          // Just continue listening
          return;
        } else if (event.error === 'audio-capture') {
          alert('No microphone found. Please check your microphone connection.');
          setIsListening(false);
        } else if (event.error === 'not-allowed') {
          alert('Microphone permission denied. Please allow microphone access in your browser settings.');
          setIsListening(false);
        } else if (event.error === 'network') {
          alert('Network error. Please check your internet connection.');
          setIsListening(false);
        } else if (event.error === 'aborted') {
          // User manually stopped, this is expected
          setIsListening(false);
        } else {
          console.error('Speech recognition error:', event.error);
        }
      };

      recognitionRef.current.onend = () => {
        // Check if we should still be listening (user hasn't manually stopped)
        // This will be handled by the state, so we don't auto-restart
        // The user controls start/stop manually
      };
    } else {
      console.warn('Speech recognition not supported');
      setVoiceEnabled(false);
    }

    // Initialize Speech Synthesis
    if ('speechSynthesis' in window) {
      synthRef.current = window.speechSynthesis;
    } else {
      console.warn('Speech synthesis not supported');
    }

    // Welcome message
    setMessages([{
      id: 1,
      text: "Hello! I'm your AI medical assistant. Ask me any medical question, or use voice input by clicking the microphone button. How can I help you today?",
      isUser: false,
      timestamp: new Date()
    }]);

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      if (synthRef.current) {
        synthRef.current.cancel();
      }
    };
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async (text = null) => {
    const messageText = text || inputText.trim();
    if (!messageText) return;

    // Add user message
    const userMessage = {
      id: Date.now(),
      text: messageText,
      isUser: true,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_URL}/chat`, {
        question: messageText
      });

      const botMessage = {
        id: Date.now() + 1,
        text: response.data.answer,
        isUser: false,
        timestamp: new Date(),
        sources: response.data.sources || []
      };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      let errorText = "Sorry, I encountered an error. ";
      if (error.response) {
        errorText += `Server returned: ${error.response.status}`;
      } else if (error.request) {
        errorText += "Cannot connect to the backend server. Please make sure it's running on http://localhost:5000";
      } else {
        errorText += error.message;
      }
      
      const errorMessage = {
        id: Date.now() + 1,
        text: errorText,
        isUser: false,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const speakText = (text, messageId = null) => {
    if (!synthRef.current) return;

    // Cancel any ongoing speech
    synthRef.current.cancel();
    setIsSpeaking(false);

    // Remove disclaimer for speech (it's already in text)
    const textToSpeak = text.split('⚠️')[0].trim();

    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.rate = 0.9;
    utterance.pitch = 1;
    utterance.volume = 1;

    utterance.onstart = () => {
      setIsSpeaking(true);
      // Update message speaking state if messageId provided
      if (messageId) {
        setMessages(prev => prev.map(msg => 
          msg.id === messageId ? { ...msg, isSpeaking: true } : { ...msg, isSpeaking: false }
        ));
      }
    };
    utterance.onend = () => {
      setIsSpeaking(false);
      if (messageId) {
        setMessages(prev => prev.map(msg => 
          msg.id === messageId ? { ...msg, isSpeaking: false } : msg
        ));
      }
    };
    utterance.onerror = () => {
      setIsSpeaking(false);
      if (messageId) {
        setMessages(prev => prev.map(msg => 
          msg.id === messageId ? { ...msg, isSpeaking: false } : msg
        ));
      }
    };

    synthRef.current.speak(utterance);
  };

  const startListening = () => {
    if (!recognitionRef.current) {
      alert('Voice input is not supported in your browser. Please use Chrome or Edge for best results.');
      return;
    }

    if (isListening) {
      return; // Already listening
    }

    try {
      // Request microphone permission first
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ audio: true })
          .then(() => {
            setInputText(''); // Clear previous input
            recognitionRef.current.start();
            setIsListening(true);
          })
          .catch((err) => {
            console.error('Microphone permission denied:', err);
            alert('Microphone permission is required for voice input. Please allow microphone access and try again.');
          });
      } else {
        // Fallback for browsers without getUserMedia
        setInputText('');
        recognitionRef.current.start();
        setIsListening(true);
      }
    } catch (e) {
      console.error('Error starting recognition:', e);
      try {
        setInputText('');
        recognitionRef.current.start();
        setIsListening(true);
      } catch (err) {
        alert('Could not start voice recognition. Please try again or use text input.');
      }
    }
  };

  const stopListening = () => {
    if (!recognitionRef.current || !isListening) {
      return;
    }

    try {
      recognitionRef.current.stop();
      setIsListening(false);
    } catch (e) {
      console.error('Error stopping recognition:', e);
      setIsListening(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="app">
      <div className="app-container">
        {/* Header */}
        <header className="app-header">
          <div className="header-content">
            <MessageCircle className="header-icon" size={28} />
            <h1>Medical Chatbot</h1>
            <span className="header-subtitle">AI-Powered Health Assistant</span>
          </div>
          <button
            className="upload-toggle-button"
            onClick={() => setShowFileUpload(!showFileUpload)}
            title="Upload PDF or text files"
          >
            <FileText size={20} />
          </button>
        </header>

        {/* File Upload Section */}
        {showFileUpload && (
          <div className="file-upload-section">
            <div className="file-upload-header">
              <h3>Upload Documents</h3>
              <button
                className="close-upload-button"
                onClick={() => setShowFileUpload(false)}
              >
                <X size={20} />
              </button>
            </div>
            <FileUpload
              onUploadSuccess={(data) => {
                // Show success message
                const successMessage = {
                  id: Date.now(),
                  text: `File "${data.filename}" uploaded successfully! ${data.chunks_processed} chunks added to knowledge base. You can now ask questions about this document.`,
                  isUser: false,
                  timestamp: new Date()
                };
                setMessages(prev => [...prev, successMessage]);
              }}
            />
          </div>
        )}

        {/* Chat Messages */}
        <div className="chat-container">
          <div className="messages">
            {messages.map((message) => (
              <ChatMessage 
                key={message.id} 
                message={message} 
                onSpeak={() => speakText(message.text, message.id)}
                isSpeaking={message.isSpeaking || false}
              />
            ))}
            {isLoading && (
              <div className="message bot-message loading">
                <div className="loading-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <div className="input-container">
          <div className="input-wrapper">
            <textarea
              className="message-input"
              placeholder={isListening ? "Listening... Speak your question, then click microphone again to stop" : "Type your medical question here or use voice input..."}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyPress={handleKeyPress}
              rows={1}
              disabled={isListening}
            />
            <div className="input-actions">
              <VoiceButton
                isListening={isListening}
                onClick={isListening ? stopListening : startListening}
                disabled={!voiceEnabled}
              />
              <button
                className="send-button"
                onClick={() => handleSendMessage()}
                disabled={!inputText.trim() || isLoading || isListening}
                title="Send message"
              >
                <Send size={20} />
              </button>
            </div>
          </div>
          <div className="input-footer">
            <span className="voice-status">
              {isListening ? (
                <span className="listening-indicator">
                  <Mic size={14} className="pulse-icon" /> Listening... Click microphone again to stop
                </span>
              ) : (
                <span>Click microphone to start voice input</span>
              )}
            </span>
            <span className="disclaimer">
              ⚠️ For educational purposes only. Consult healthcare professionals for medical advice.
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;

