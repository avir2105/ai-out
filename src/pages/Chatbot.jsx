import { useState, useRef, useEffect } from 'react'
import { useApp } from '../context/AppContext'
import { Send, Sparkles, User, Bot, Image as ImageIcon } from 'lucide-react'
import { apiService } from '../services/api'
import ReactMarkdown from 'react-markdown'

const Chatbot = () => {
  const { user, wardrobe, chatHistory, addChatMessage } = useApp()
  const [input, setInput] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    scrollToBottom()
  }, [chatHistory, isTyping])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const handleSend = async () => {
    if (!input.trim() || !user || !user.userId) return

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: input,
      timestamp: new Date().toISOString()
    }

    addChatMessage(userMessage)
    const messageToSend = input
    setInput('')
    setIsTyping(true)

    try {
      // Prepare chat history for API
      const historyForApi = chatHistory.map(msg => ({
        role: msg.role === 'assistant' ? 'assistant' : 'user',
        content: msg.content
      }))

      // Call backend API
      const response = await apiService.sendMessage(user.userId, messageToSend, historyForApi)
      
      // Extract response content (backend returns message.content)
      const responseContent = response.message?.content || response.response || "Sorry, I couldn't generate a response."
      
      // Normalize outfit recommendations: item_id -> id
      const items = (response.outfit_recommendations || []).map(item => ({
        ...item,
        id: item.item_id || item.id
      }))
      
      const aiMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        type: items.length > 0 ? 'outfit' : 'text',
        content: responseContent,
        items: items,
        timestamp: new Date().toISOString()
      }
      
      addChatMessage(aiMessage)
    } catch (error) {
      console.error('Error sending message:', error)
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        type: 'text',
        content: `Sorry, I encountered an error: ${error.message}. Please try again.`,
        timestamp: new Date().toISOString()
      }
      addChatMessage(errorMessage)
    } finally {
      setIsTyping(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const suggestedPrompts = [
    "What should I wear to work?",
    "Show me casual outfits",
    "I have a party tonight",
    "What goes with my blue shirt?",
    "Need something for a date",
    "Help me dress for an interview"
  ]

  return (
    <div className="h-[calc(100vh-80px)] max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-col">
      {/* Header */}
      <div className="mb-4 flex-shrink-0">
        <h1 className="text-3xl md:text-4xl font-bold text-gray-800 mb-1">
          <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
            AI Stylist
          </span>
        </h1>
        <p className="text-base md:text-lg text-gray-600">Your personal fashion assistant</p>
      </div>

      {/* Chat Container */}
      <div className="flex-1 bg-white rounded-2xl shadow-lg flex flex-col overflow-hidden min-h-0">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {chatHistory.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center">
              <div className="w-20 h-20 gradient-primary rounded-2xl flex items-center justify-center mb-6">
                <Sparkles className="w-12 h-12 text-white" />
              </div>
              <h2 className="text-2xl font-bold text-gray-800 mb-3">Ready to get dressed?</h2>
              <p className="text-gray-600 mb-6 text-center max-w-md">
                Ask about outfits, occasions, or what goes with your clothes.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-2xl">
                {suggestedPrompts.map((prompt, index) => (
                  <button
                    key={index}
                    onClick={() => setInput(prompt)}
                    className="px-4 py-3 bg-gradient-to-r from-purple-50 to-pink-50 hover:from-purple-100 hover:to-pink-100 border border-purple-200 rounded-xl text-left transition-all transform hover:scale-105"
                  >
                    <p className="text-sm font-medium text-gray-700">{prompt}</p>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <>
              {chatHistory.map((message) => (
                <div
                  key={message.id}
                  className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in`}
                >
                  <div className={`flex max-w-[80%] ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'} items-start gap-3`}>
                    {/* Avatar */}
                    <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                      message.role === 'user' 
                        ? 'gradient-secondary' 
                        : 'gradient-primary'
                    }`}>
                      {message.role === 'user' ? (
                        <User className="w-6 h-6 text-white" />
                      ) : (
                        <Bot className="w-6 h-6 text-white" />
                      )}
                    </div>

                    {/* Message Content */}
                    <div className="flex-1">
                      <div className={`rounded-2xl p-4 ${
                        message.role === 'user'
                          ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white'
                          : 'bg-gray-100 text-gray-800'
                      }`}>
                        {message.role === 'user' ? (
                          <p className="whitespace-pre-wrap">{message.content}</p>
                        ) : (
                          <div className="prose prose-sm max-w-none">
                            <ReactMarkdown>{message.content}</ReactMarkdown>
                          </div>
                        )}
                      </div>

                      {/* Outfit Items */}
                      {message.type === 'outfit' && message.items && (
                        <div className="mt-3 grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
                          {message.items.map((item) => {
                            const imageUrl = item.image_url ? 
                              `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${item.image_url}` : 
                              null;
                            
                            return (
                              <div key={item.id} className="bg-white rounded-lg shadow-sm p-3 border border-gray-200 hover:shadow-md transition-shadow">
                                <div className="aspect-square rounded-md mb-2 overflow-hidden bg-gray-100">
                                  {imageUrl ? (
                                    <img 
                                      src={imageUrl} 
                                      alt={item.category}
                                      className="w-full h-full object-cover"
                                      onError={(e) => {
                                        e.target.style.display = 'none';
                                        e.target.nextSibling.style.display = 'flex';
                                      }}
                                    />
                                  ) : null}
                                  <div className={`w-full h-full flex items-center justify-center ${imageUrl ? 'hidden' : 'flex'}`}>
                                    <ImageIcon className="w-8 h-8 text-gray-400" />
                                  </div>
                                </div>
                                <p className="text-sm font-semibold text-gray-800 truncate">{item.category}</p>
                                <p className="text-xs text-gray-600 mb-1">{item.color}</p>
                                {item.style && (
                                  <p className="text-xs text-gray-500 truncate">{item.style}</p>
                                )}
                              </div>
                            );
                          })}
                        </div>
                      )}

                      <p className="text-xs text-gray-500 mt-2">
                        {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </p>
                    </div>
                  </div>
                </div>
              ))}

              {isTyping && (
                <div className="flex justify-start animate-fade-in">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-full gradient-primary flex items-center justify-center">
                      <Bot className="w-6 h-6 text-white" />
                    </div>
                    <div className="bg-gray-100 rounded-2xl p-4">
                      <div className="flex gap-2">
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>

        {/* Input Area */}
        <div className="border-t border-gray-200 p-4 bg-gray-50">
          <div className="flex items-end gap-3">
            <div className="flex-1">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="What should I wear today?"
                rows="1"
                className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-purple-600 focus:outline-none resize-none transition-colors"
                style={{ maxHeight: '120px' }}
              />
            </div>
            <button
              onClick={handleSend}
              disabled={!input.trim()}
              className={`p-3 rounded-xl transition-all flex-shrink-0 ${
                input.trim()
                  ? 'gradient-primary text-white shadow-lg hover:shadow-xl transform hover:scale-105'
                  : 'bg-gray-200 text-gray-400 cursor-not-allowed'
              }`}
            >
              <Send className="w-6 h-6" />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Chatbot

