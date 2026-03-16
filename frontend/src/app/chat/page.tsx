'use client';

import { useState, useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Send, 
  Mic, 
  Upload, 
  Image as ImageIcon, 
  FileSpreadsheet,
  LogOut,
  Menu,
  X,
  Loader2
} from 'lucide-react';
import toast from 'react-hot-toast';
import { useVendorStore } from '@/lib/store';
import { chatAPI, type ChatMessage } from '@/lib/api';
import { cn, formatTime, fileToBase64 } from '@/lib/utils';

export default function ChatPage() {
  const router = useRouter();
  const { vendorId, vendorName, email, isAuthenticated, logout } = useVendorStore();
  
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [uploadType, setUploadType] = useState<'image' | 'excel' | null>(null);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, router]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!input.trim() || !vendorId || !vendorName) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await chatAPI.sendMessage(
        input,
        vendorId,
        vendorName,
        messages
      );

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Handle payment link if present
      if (response.payment_link && response.order_id) {
        toast.success('Payment link generated!');
      }
    } catch (error) {
      toast.error('Failed to send message');
      console.error(error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file || !vendorId || !vendorName) return;

    setIsLoading(true);

    try {
      const base64Data = await fileToBase64(file);

      let response;
      if (uploadType === 'image') {
        response = await chatAPI.uploadImage(
          base64Data,
          file.name,
          vendorId,
          vendorName,
          messages
        );
      } else if (uploadType === 'excel') {
        response = await chatAPI.uploadExcel(
          base64Data,
          file.name,
          vendorId,
          vendorName,
          messages
        );
      }

      if (response) {
        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: response.response,
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, assistantMessage]);
        toast.success('File processed successfully!');
      }
    } catch (error) {
      toast.error('Failed to process file');
      console.error(error);
    } finally {
      setIsLoading(false);
      setUploadType(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className="flex h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Sidebar */}
      <AnimatePresence>
        {isSidebarOpen && (
          <motion.div
            initial={{ x: -300 }}
            animate={{ x: 0 }}
            exit={{ x: -300 }}
            className="fixed inset-y-0 left-0 z-50 w-80 bg-white shadow-2xl lg:relative lg:translate-x-0"
          >
            <div className="flex h-full flex-col">
              {/* Header */}
              <div className="flex items-center justify-between border-b p-6">
                <div>
                  <h2 className="text-xl font-bold text-gray-900">
                    {vendorName}
                  </h2>
                  <p className="text-sm text-gray-500">{vendorId}</p>
                </div>
                <button
                  onClick={() => setIsSidebarOpen(false)}
                  className="lg:hidden"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>

              {/* Menu Items */}
              <div className="flex-1 overflow-y-auto p-4">
                <nav className="space-y-2">
                  <button className="w-full rounded-lg bg-blue-50 px-4 py-3 text-left text-blue-700 hover:bg-blue-100">
                    💬 Chat
                  </button>
                  <button className="w-full rounded-lg px-4 py-3 text-left text-gray-700 hover:bg-gray-100">
                    📦 My Orders
                  </button>
                  <button className="w-full rounded-lg px-4 py-3 text-left text-gray-700 hover:bg-gray-100">
                    📊 Analytics
                  </button>
                  <button className="w-full rounded-lg px-4 py-3 text-left text-gray-700 hover:bg-gray-100">
                    ⚙️ Settings
                  </button>
                </nav>
              </div>

              {/* Logout */}
              <div className="border-t p-4">
                <button
                  onClick={handleLogout}
                  className="flex w-full items-center gap-2 rounded-lg px-4 py-3 text-red-600 hover:bg-red-50"
                >
                  <LogOut className="h-5 w-5" />
                  Logout
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main Chat Area */}
      <div className="flex flex-1 flex-col">
        {/* Header */}
        <div className="flex items-center justify-between border-b bg-white px-6 py-4 shadow-sm">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setIsSidebarOpen(!isSidebarOpen)}
              className="lg:hidden"
            >
              <Menu className="h-6 w-6" />
            </button>
            <div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                Varun Beverages
              </h1>
              <p className="text-sm text-gray-500">AI Vendor Assistant</p>
            </div>
          </div>
          <div className="hidden lg:flex items-center gap-4">
            <span className="text-sm text-gray-600">{vendorName}</span>
            <button
              onClick={handleLogout}
              className="rounded-lg px-4 py-2 text-sm text-red-600 hover:bg-red-50"
            >
              Logout
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6">
          <div className="mx-auto max-w-4xl space-y-6">
            <AnimatePresence>
              {messages.map((message, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className={cn(
                    'flex',
                    message.role === 'user' ? 'justify-end' : 'justify-start'
                  )}
                >
                  <div
                    className={cn(
                      'max-w-[80%] rounded-2xl px-6 py-4 shadow-md',
                      message.role === 'user'
                        ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white'
                        : 'bg-white text-gray-900'
                    )}
                  >
                    <div className="whitespace-pre-wrap break-words">
                      {message.content}
                    </div>
                    {message.timestamp && (
                      <div
                        className={cn(
                          'mt-2 text-xs',
                          message.role === 'user'
                            ? 'text-blue-100'
                            : 'text-gray-400'
                        )}
                      >
                        {formatTime(new Date(message.timestamp))}
                      </div>
                    )}
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>

            {isLoading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex justify-start"
              >
                <div className="rounded-2xl bg-white px-6 py-4 shadow-md">
                  <div className="flex items-center gap-2">
                    <Loader2 className="h-5 w-5 animate-spin text-blue-600" />
                    <span className="text-gray-600">Typing...</span>
                  </div>
                </div>
              </motion.div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <div className="border-t bg-white p-6">
          <div className="mx-auto max-w-4xl">
            <div className="flex items-end gap-4">
              {/* Upload Buttons */}
              <div className="flex gap-2">
                <button
                  onClick={() => {
                    setUploadType('image');
                    fileInputRef.current?.click();
                  }}
                  className="rounded-lg p-3 text-gray-600 hover:bg-gray-100"
                  title="Upload Image"
                >
                  <ImageIcon className="h-5 w-5" />
                </button>
                <button
                  onClick={() => {
                    setUploadType('excel');
                    fileInputRef.current?.click();
                  }}
                  className="rounded-lg p-3 text-gray-600 hover:bg-gray-100"
                  title="Upload Excel"
                >
                  <FileSpreadsheet className="h-5 w-5" />
                </button>
                <button
                  className="rounded-lg p-3 text-gray-600 hover:bg-gray-100"
                  title="Voice Input"
                >
                  <Mic className="h-5 w-5" />
                </button>
              </div>

              {/* Text Input */}
              <div className="flex-1">
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSendMessage();
                    }
                  }}
                  placeholder="Type your message..."
                  className="w-full resize-none rounded-xl border border-gray-300 px-4 py-3 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  rows={1}
                />
              </div>

              {/* Send Button */}
              <button
                onClick={handleSendMessage}
                disabled={!input.trim() || isLoading}
                className="rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 p-3 text-white shadow-lg hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Send className="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Hidden File Input */}
      <input
        ref={fileInputRef}
        type="file"
        accept={uploadType === 'image' ? 'image/*' : '.xlsx,.xls,.csv'}
        onChange={handleFileUpload}
        className="hidden"
      />
    </div>
  );
}
