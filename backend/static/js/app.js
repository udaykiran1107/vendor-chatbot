// API Configuration
const API_URL = window.location.origin;

// State Management
let vendorId = localStorage.getItem('vendor_id');
let vendorName = localStorage.getItem('vendor_name');
let vendorEmail = localStorage.getItem('vendor_email');
let chatHistory = [];
let pendingEmail = '';
let pendingName = '';

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    checkPaymentSuccess();
    
    if (vendorId) {
        showChatInterface();
        loadChatHistory();
    }
    
    // Add input animation
    const messageInput = document.getElementById('messageInput');
    if (messageInput) {
        messageInput.addEventListener('input', () => {
            if (messageInput.value.trim()) {
                messageInput.style.transform = 'scale(1.01)';
            } else {
                messageInput.style.transform = 'scale(1)';
            }
        });
    }
    
    // Add button ripple effect
    document.querySelectorAll('.btn-primary, .btn-secondary, .quick-btn, #sendBtn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.style.position = 'absolute';
            ripple.style.borderRadius = '50%';
            ripple.style.background = 'rgba(255, 255, 255, 0.5)';
            ripple.style.transform = 'scale(0)';
            ripple.style.animation = 'ripple 0.6s ease-out';
            ripple.style.pointerEvents = 'none';
            
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(ripple);
            
            setTimeout(() => ripple.remove(), 600);
        });
    });
    
    // Add ripple animation
    const rippleStyle = document.createElement('style');
    rippleStyle.textContent = `
        @keyframes ripple {
            to {
                transform: scale(4);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(rippleStyle);
});

// Check for payment success in URL
function checkPaymentSuccess() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('payment') === 'success') {
        const returnedVendorId = urlParams.get('vendor_id');
        const returnedVendorName = urlParams.get('vendor_name');
        const returnedVendorEmail = urlParams.get('vendor_email');
        
        if (returnedVendorId) {
            vendorId = returnedVendorId;
            vendorName = returnedVendorName || vendorName;
            vendorEmail = returnedVendorEmail || vendorEmail;
            
            localStorage.setItem('vendor_id', vendorId);
            if (vendorName) localStorage.setItem('vendor_name', vendorName);
            if (vendorEmail) localStorage.setItem('vendor_email', vendorEmail);
            
            // Clear URL parameters
            window.history.replaceState({}, document.title, window.location.pathname);
            
            showChatInterface();
            addMessage('✅ Payment successful! Your order has been confirmed.', 'bot');
        }
    }
}

// Show Login Form
function showLoginForm() {
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('registerForm').style.display = 'none';
    document.getElementById('otpForm').style.display = 'none';
    clearMessages();
}

// Show Register Form
function showRegisterForm() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('registerForm').style.display = 'block';
    document.getElementById('otpForm').style.display = 'none';
    clearMessages();
}

// Show OTP Form
function showOTPForm() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('registerForm').style.display = 'none';
    document.getElementById('otpForm').style.display = 'block';
    document.getElementById('otpEmailDisplay').textContent = `OTP sent to ${pendingEmail}`;
    clearMessages();
}

// Clear all messages
function clearMessages() {
    const messages = ['loginError', 'registerError', 'registerSuccess', 'otpError', 'otpSuccess'];
    messages.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.textContent = '';
            el.style.display = 'none';
        }
    });
}

// Handle Login
async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('loginEmail').value.trim();
    const vendor_id = document.getElementById('loginVendorId').value.trim();
    
    if (!email || !vendor_id) {
        showError('loginError', 'Please fill in all fields');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/vendor/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, vendor_id })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            vendorId = data.vendor_id;
            vendorName = data.name;
            vendorEmail = data.email;
            
            localStorage.setItem('vendor_id', vendorId);
            localStorage.setItem('vendor_name', vendorName);
            localStorage.setItem('vendor_email', vendorEmail);
            
            showChatInterface();
        } else {
            showError('loginError', data.error || 'Invalid credentials');
        }
    } catch (error) {
        showError('loginError', 'Connection error. Please check your internet connection.');
    }
}

// Handle Register
async function handleRegister(event) {
    event.preventDefault();
    
    const name = document.getElementById('registerName').value.trim();
    const email = document.getElementById('registerEmail').value.trim();
    
    if (!name || !email) {
        showError('registerError', 'Please fill in all fields');
        return;
    }
    
    pendingName = name;
    pendingEmail = email;
    
    try {
        const response = await fetch(`${API_URL}/vendor/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showSuccess('registerSuccess', `OTP sent to ${email}! Check your inbox.`);
            
            // Show OTP in console for testing
            if (data.otp) {
                console.log('🔐 Test OTP:', data.otp);
            }
            
            setTimeout(() => {
                showOTPForm();
            }, 2000);
        } else {
            showError('registerError', data.error || 'Registration failed');
        }
    } catch (error) {
        showError('registerError', 'Connection error. Please try again.');
    }
}

// Handle OTP Verification
async function handleOTPVerify(event) {
    event.preventDefault();
    
    const code = document.getElementById('otpCode').value.trim();
    
    if (!code) {
        showError('otpError', 'Please enter the OTP code');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/vendor/verify`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                name: pendingName, 
                email: pendingEmail, 
                code 
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showSuccess('otpSuccess', 'Account created successfully! Logging you in...');
            
            vendorId = data.vendor_id;
            vendorName = data.name;
            vendorEmail = data.email;
            
            localStorage.setItem('vendor_id', vendorId);
            localStorage.setItem('vendor_name', vendorName);
            localStorage.setItem('vendor_email', vendorEmail);
            
            setTimeout(() => {
                showChatInterface();
            }, 1500);
        } else {
            showError('otpError', data.error || 'Invalid OTP');
        }
    } catch (error) {
        showError('otpError', 'Connection error. Please try again.');
    }
}

// Resend OTP
async function resendOTP() {
    try {
        const response = await fetch(`${API_URL}/vendor/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: pendingName, email: pendingEmail })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showSuccess('otpSuccess', 'OTP resent successfully!');
            
            if (data.otp) {
                console.log('🔐 Test OTP:', data.otp);
            }
        } else {
            showError('otpError', 'Failed to resend OTP');
        }
    } catch (error) {
        showError('otpError', 'Connection error. Please try again.');
    }
}

// Show Chat Interface
function showChatInterface() {
    const authContainer = document.getElementById('authContainer');
    const chatContainer = document.getElementById('chatContainer');
    
    // Fade out auth
    authContainer.style.transition = 'all 0.5s ease';
    authContainer.style.opacity = '0';
    authContainer.style.transform = 'scale(0.9)';
    
    setTimeout(() => {
        authContainer.style.display = 'none';
        chatContainer.style.display = 'flex';
        chatContainer.style.opacity = '0';
        chatContainer.style.transform = 'scale(0.9)';
        
        document.getElementById('userName').textContent = vendorName;
        document.getElementById('userId').textContent = vendorId;
        
        // Load chat history if exists
        const savedHistory = localStorage.getItem('chat_history');
        if (savedHistory) {
            chatHistory = JSON.parse(savedHistory);
            renderChatHistory();
        }
        
        // Fade in chat
        setTimeout(() => {
            chatContainer.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
            chatContainer.style.opacity = '1';
            chatContainer.style.transform = 'scale(1)';
        }, 50);
        
        setTimeout(() => {
            document.getElementById('messageInput').focus();
        }, 600);
    }, 500);
}

// Render Chat History
function renderChatHistory() {
    const messagesDiv = document.getElementById('chatMessages');
    messagesDiv.innerHTML = '';
    
    if (chatHistory.length === 0) {
        // Show simple welcome message from bot
        addMessageToDOM(`Hi ${vendorName}! 👋 Welcome to Varun Beverages. I'm your AI assistant. How can I help you today?`, 'bot', false);
    } else {
        chatHistory.forEach(msg => {
            addMessageToDOM(msg.content, msg.role === 'user' ? 'user' : 'bot', false);
        });
    }
}

// Send Message
async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessage(message, 'user');
    input.value = '';
    
    // Show typing indicator
    showTyping();
    
    // Add to chat history
    chatHistory.push({ role: 'user', content: message });
    
    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message,
                vendor_id: vendorId,
                vendor_name: vendorName,
                chat_history: chatHistory
            })
        });
        
        const data = await response.json();
        
        hideTyping();
        
        if (response.ok) {
            const botResponse = data.response;
            addMessage(botResponse, 'bot');
            chatHistory.push({ role: 'assistant', content: botResponse });
            
            // Check for payment link
            if (data.payment_link) {
                addPaymentLink(data.payment_link, data.order_id);
            }
            
            // Save chat history
            saveChatHistory();
        } else {
            addMessage('Sorry, I encountered an error. Please try again.', 'bot');
        }
    } catch (error) {
        hideTyping();
        addMessage('Connection error. Please check your internet connection.', 'bot');
    }
}

// Send Quick Message
function sendQuickMessage(message) {
    document.getElementById('messageInput').value = message;
    sendMessage();
}

// Add Message to Chat
function addMessage(content, type) {
    addMessageToDOM(content, type, true);
}

// Add Message to DOM
function addMessageToDOM(content, type, scroll = true) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.style.opacity = '0';
    
    const time = new Date().toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.innerHTML = `
        <div class="message-content">
            ${formatMessage(content)}
            <div class="message-time">${time}</div>
        </div>
    `;
    
    messagesDiv.appendChild(messageDiv);
    
    // Animate message in
    setTimeout(() => {
        messageDiv.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        messageDiv.style.opacity = '1';
        messageDiv.style.transform = 'translateY(0)';
    }, 10);
    
    if (scroll) {
        setTimeout(() => {
            messagesDiv.scrollTo({
                top: messagesDiv.scrollHeight,
                behavior: 'smooth'
            });
        }, 100);
    }
}

// Add Payment Link
function addPaymentLink(paymentLink, orderId) {
    const messagesDiv = document.getElementById('chatMessages');
    const paymentDiv = document.createElement('div');
    paymentDiv.className = 'message bot';
    paymentDiv.style.opacity = '0';
    
    paymentDiv.innerHTML = `
        <div class="message-content payment-message">
            <div class="payment-link-box">
                <div class="payment-icon">💳</div>
                <h3>Payment Link Ready!</h3>
                <div class="payment-details">
                    <div class="payment-row">
                        <span class="payment-label">Order ID:</span>
                        <span class="payment-value">${orderId}</span>
                    </div>
                </div>
                <a href="${paymentLink}" target="_blank" class="payment-button">
                    <span>Complete Payment</span>
                    <span class="arrow">→</span>
                </a>
                <p class="payment-note">Your order will be confirmed after payment</p>
            </div>
        </div>
    `;
    
    messagesDiv.appendChild(paymentDiv);
    
    // Animate in
    setTimeout(() => {
        paymentDiv.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        paymentDiv.style.opacity = '1';
    }, 10);
    
    setTimeout(() => {
        messagesDiv.scrollTo({
            top: messagesDiv.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
}

// Format Message (convert markdown-like syntax to HTML)
function formatMessage(text) {
    // Convert **bold** to <strong>
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Convert URLs to clickable links
    text = text.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" style="color: #667eea;">$1</a>');
    
    // Convert line breaks
    text = text.replace(/\n/g, '<br>');
    
    return text;
}

// Show/Hide Typing Indicator
function showTyping() {
    const indicator = document.getElementById('typingIndicator');
    indicator.style.display = 'block';
    indicator.style.opacity = '0';
    setTimeout(() => {
        indicator.style.transition = 'opacity 0.3s ease';
        indicator.style.opacity = '1';
    }, 10);
    document.getElementById('sendBtn').disabled = true;
    
    // Scroll to show typing indicator
    const messagesDiv = document.getElementById('chatMessages');
    setTimeout(() => {
        messagesDiv.scrollTo({
            top: messagesDiv.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
}

function hideTyping() {
    const indicator = document.getElementById('typingIndicator');
    indicator.style.opacity = '0';
    setTimeout(() => {
        indicator.style.display = 'none';
    }, 300);
    document.getElementById('sendBtn').disabled = false;
}

// Handle Enter Key
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// Handle Logout
function handleLogout() {
    localStorage.clear();
    chatHistory = [];
    vendorId = null;
    vendorName = null;
    vendorEmail = null;
    
    // Hide chat and show login
    document.getElementById('chatContainer').style.display = 'none';
    document.getElementById('authContainer').style.display = 'block';
    showLoginForm();
    
    // Reload page to reset everything
    setTimeout(() => {
        window.location.reload();
    }, 100);
}

// Save/Load Chat History
function saveChatHistory() {
    localStorage.setItem('chat_history', JSON.stringify(chatHistory));
}

function loadChatHistory() {
    const saved = localStorage.getItem('chat_history');
    if (saved) {
        chatHistory = JSON.parse(saved);
    }
}

// Show Error
function showError(elementId, message) {
    const errorDiv = document.getElementById(elementId);
    if (errorDiv) {
        errorDiv.textContent = '❌ ' + message;
        errorDiv.style.display = 'block';
        errorDiv.style.opacity = '0';
        setTimeout(() => {
            errorDiv.style.transition = 'opacity 0.3s ease';
            errorDiv.style.opacity = '1';
        }, 10);
        
        // Shake animation
        errorDiv.style.animation = 'shake 0.5s ease';
        
        setTimeout(() => {
            errorDiv.style.opacity = '0';
            setTimeout(() => {
                errorDiv.style.display = 'none';
            }, 300);
        }, 5000);
    }
}

// Show Success
function showSuccess(elementId, message) {
    const successDiv = document.getElementById(elementId);
    if (successDiv) {
        successDiv.textContent = '✅ ' + message;
        successDiv.style.display = 'block';
        successDiv.style.opacity = '0';
        setTimeout(() => {
            successDiv.style.transition = 'opacity 0.3s ease';
            successDiv.style.opacity = '1';
        }, 10);
        
        setTimeout(() => {
            successDiv.style.opacity = '0';
            setTimeout(() => {
                successDiv.style.display = 'none';
            }, 300);
        }, 5000);
    }
}

// Add shake animation to CSS dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
        20%, 40%, 60%, 80% { transform: translateX(5px); }
    }
`;
document.head.appendChild(style);
// ============================================================
// VOICE RECORDING FUNCTIONALITY
// ============================================================

let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
let recordingTimer = null;
let recordingStartTime = null;

// Initialize voice recording
function initializeVoiceRecording() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        console.warn('Voice recording not supported in this browser');
        document.getElementById('voiceBtn').style.display = 'none';
        return false;
    }
    return true;
}

// Toggle voice recording
async function toggleVoiceRecording() {
    if (!initializeVoiceRecording()) {
        addMessage('Voice recording is not supported in your browser.', 'bot');
        return;
    }

    if (isRecording) {
        stopVoiceRecording();
    } else {
        startVoiceRecording();
    }
}

// Start voice recording
async function startVoiceRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
            audio: {
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: true,
                sampleRate: 16000,  // Optimal for Whisper
                channelCount: 1     // Mono audio
            } 
        });
        
        // Try different MIME types for better compatibility
        let mimeType = 'audio/webm;codecs=opus';
        if (!MediaRecorder.isTypeSupported(mimeType)) {
            mimeType = 'audio/webm';
            if (!MediaRecorder.isTypeSupported(mimeType)) {
                mimeType = 'audio/mp4';
                if (!MediaRecorder.isTypeSupported(mimeType)) {
                    mimeType = ''; // Let browser choose
                }
            }
        }
        
        console.log('Using MIME type:', mimeType);
        
        mediaRecorder = new MediaRecorder(stream, {
            mimeType: mimeType,
            audioBitsPerSecond: 128000  // Higher quality
        });
        
        audioChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                console.log('Audio chunk size:', event.data.size);
                audioChunks.push(event.data);
            }
        };
        
        mediaRecorder.onstop = () => {
            const audioBlob = new Blob(audioChunks, { type: mimeType });
            console.log('Final audio blob size:', audioBlob.size);
            
            if (audioBlob.size < 1000) {
                addMessage('Recording too short. Please hold the microphone button longer and speak clearly.', 'bot');
                return;
            }
            
            processVoiceMessage(audioBlob);
            
            // Stop all tracks to release microphone
            stream.getTracks().forEach(track => track.stop());
        };
        
        // Record in chunks for better data availability
        mediaRecorder.start(1000); // 1 second chunks
        isRecording = true;
        recordingStartTime = Date.now();
        
        // Update UI
        updateRecordingUI(true);
        startRecordingTimer();
        
        // Auto-stop after 30 seconds to prevent very long recordings
        setTimeout(() => {
            if (isRecording) {
                stopVoiceRecording();
                addMessage('Recording stopped automatically after 30 seconds.', 'bot');
            }
        }, 30000);
        
    } catch (error) {
        console.error('Error starting voice recording:', error);
        addMessage('Unable to access microphone. Please check your permissions and try again.', 'bot');
    }
}

// Stop voice recording
function stopVoiceRecording() {
    if (mediaRecorder && isRecording) {
        const recordingDuration = Date.now() - recordingStartTime;
        
        // Ensure minimum recording duration (1 second)
        if (recordingDuration < 1000) {
            addMessage('Please hold the microphone button longer and speak your order clearly.', 'bot');
            // Don't stop recording, let user continue
            return;
        }
        
        mediaRecorder.stop();
        isRecording = false;
        
        // Update UI
        updateRecordingUI(false);
        stopRecordingTimer();
        
        console.log('Recording stopped. Duration:', recordingDuration + 'ms');
    }
}

// Update recording UI
function updateRecordingUI(recording) {
    const voiceBtn = document.getElementById('voiceBtn');
    const voiceIcon = document.getElementById('voiceIcon');
    const recordingIndicator = document.getElementById('voiceRecordingIndicator');
    
    if (recording) {
        voiceBtn.classList.add('recording');
        voiceBtn.title = 'Stop Recording';
        recordingIndicator.style.display = 'flex';
        
        // Change icon to stop
        voiceIcon.innerHTML = `
            <rect x="6" y="6" width="12" height="12" rx="2" ry="2"></rect>
        `;
    } else {
        voiceBtn.classList.remove('recording');
        voiceBtn.title = 'Voice Message';
        recordingIndicator.style.display = 'none';
        
        // Change icon back to microphone
        voiceIcon.innerHTML = `
            <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
            <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
            <line x1="12" y1="19" x2="12" y2="23"></line>
            <line x1="8" y1="23" x2="16" y2="23"></line>
        `;
    }
}

// Recording timer
function startRecordingTimer() {
    const timerElement = document.getElementById('recordingTimer');
    recordingTimer = setInterval(() => {
        const elapsed = Date.now() - recordingStartTime;
        const minutes = Math.floor(elapsed / 60000);
        const seconds = Math.floor((elapsed % 60000) / 1000);
        timerElement.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    }, 1000);
}

function stopRecordingTimer() {
    if (recordingTimer) {
        clearInterval(recordingTimer);
        recordingTimer = null;
    }
}

// Process voice message
async function processVoiceMessage(audioBlob) {
    const duration = Math.floor((Date.now() - recordingStartTime) / 1000);
    
    console.log(`Processing voice message: ${audioBlob.size} bytes, ${duration}s duration`);
    
    // Add voice message to chat
    addVoiceMessageToChat(audioBlob, duration);
    
    // Show processing indicator
    const processingId = showProcessingIndicator('Converting speech to text...');
    
    try {
        // Convert audio to base64
        const base64Audio = await blobToBase64(audioBlob);
        console.log(`Base64 audio length: ${base64Audio.length}`);
        
        // Send to backend for processing
        const response = await fetch(`${API_URL}/chat/voice`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                audio_data: base64Audio,
                vendor_id: vendorId,
                vendor_name: vendorName,
                chat_history: chatHistory
            })
        });
        
        const data = await response.json();
        console.log('Voice processing response:', data);
        
        hideProcessingIndicator(processingId);
        
        if (response.ok) {
            // Add transcribed text as user message
            if (data.transcription) {
                addMessage(`🎤 "${data.transcription}"`, 'user');
                chatHistory.push({ role: 'user', content: data.transcription });
            }
            
            // Add bot response
            const botResponse = data.response;
            addMessage(botResponse, 'bot');
            chatHistory.push({ role: 'assistant', content: botResponse });
            
            // Check for payment link
            if (data.payment_link) {
                addPaymentLink(data.payment_link, data.order_id);
            }
            
            saveChatHistory();
        } else {
            // Show specific error message from server
            const errorMsg = data.error || 'Sorry, I couldn\'t process your voice message. Please try again.';
            addMessage(errorMsg, 'bot');
            
            // If transcription failed, give helpful tips
            if (errorMsg.includes('transcribe') || errorMsg.includes('understand') || errorMsg.includes('audio')) {
                setTimeout(() => {
                    addMessage('💡 Voice Recording Tips:\n\n• Hold the microphone button and speak clearly\n• Say your order like: "I want 20 crates of Pepsi and 10 boxes of Lays"\n• Speak for at least 2-3 seconds\n• Make sure you\'re in a quiet environment\n• Check your microphone permissions', 'bot');
                }, 1000);
            }
        }
    } catch (error) {
        hideProcessingIndicator(processingId);
        console.error('Error processing voice message:', error);
        addMessage('Network error while processing voice message. Please check your connection and try again.', 'bot');
    }
}

// Add voice message to chat
function addVoiceMessageToChat(audioBlob, duration) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user';
    messageDiv.style.opacity = '0';
    
    const time = new Date().toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    const audioUrl = URL.createObjectURL(audioBlob);
    
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="voice-message">
                <div class="voice-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
                        <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
                        <line x1="12" y1="19" x2="12" y2="23"></line>
                        <line x1="8" y1="23" x2="16" y2="23"></line>
                    </svg>
                </div>
                <div class="voice-waveform" onclick="playAudio('${audioUrl}')"></div>
                <div class="voice-duration">${formatDuration(duration)}</div>
            </div>
            <div class="message-time">${time}</div>
        </div>
    `;
    
    messagesDiv.appendChild(messageDiv);
    
    // Animate message in
    setTimeout(() => {
        messageDiv.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        messageDiv.style.opacity = '1';
    }, 10);
    
    setTimeout(() => {
        messagesDiv.scrollTo({
            top: messagesDiv.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
}

// ============================================================
// FILE UPLOAD FUNCTIONALITY (IMAGE & EXCEL)
// ============================================================

// Toggle upload menu
function toggleUploadMenu() {
    const menu = document.getElementById('uploadMenu');
    const isVisible = menu.style.display !== 'none';
    
    if (isVisible) {
        menu.style.display = 'none';
    } else {
        menu.style.display = 'block';
        // Close menu when clicking outside
        setTimeout(() => {
            document.addEventListener('click', closeUploadMenuOnClickOutside);
        }, 100);
    }
}

// Close upload menu when clicking outside
function closeUploadMenuOnClickOutside(event) {
    const menu = document.getElementById('uploadMenu');
    const uploadBtn = document.getElementById('uploadBtn');
    
    if (!menu.contains(event.target) && !uploadBtn.contains(event.target)) {
        menu.style.display = 'none';
        document.removeEventListener('click', closeUploadMenuOnClickOutside);
    }
}

// Select upload type
function selectUploadType(type) {
    const menu = document.getElementById('uploadMenu');
    menu.style.display = 'none';
    document.removeEventListener('click', closeUploadMenuOnClickOutside);
    
    if (type === 'image') {
        document.getElementById('imageInput').click();
    } else if (type === 'excel') {
        document.getElementById('excelInput').click();
    }
}

// Handle file upload (unified for both image and excel)
function handleFileUpload(event, type) {
    const file = event.target.files[0];
    if (!file) return;
    
    if (type === 'image') {
        handleImageUpload(event);
    } else if (type === 'excel') {
        handleExcelUpload(event);
    }
}

// Handle image upload
function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    // Validate file type
    if (!file.type.startsWith('image/')) {
        addMessage('Please upload a valid image file.', 'bot');
        return;
    }
    
    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        addMessage('Image file is too large. Please upload an image smaller than 10MB.', 'bot');
        return;
    }
    
    // Add image to chat
    addImageMessageToChat(file);
    
    // Process image
    processImageMessage(file);
    
    // Clear input
    event.target.value = '';
}

// Handle Excel upload
function handleExcelUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    // Validate file type
    const validTypes = [
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', // .xlsx
        'application/vnd.ms-excel', // .xls
        'text/csv' // .csv
    ];
    
    if (!validTypes.includes(file.type) && !file.name.match(/\.(xlsx|xls|csv)$/i)) {
        addMessage('Please upload a valid Excel file (.xlsx, .xls) or CSV file.', 'bot');
        return;
    }
    
    // Validate file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
        addMessage('Excel file is too large. Please upload a file smaller than 5MB.', 'bot');
        return;
    }
    
    // Add Excel file to chat
    addExcelMessageToChat(file);
    
    // Process Excel file
    processExcelMessage(file);
    
    // Clear input
    event.target.value = '';
}

// Add image message to chat
function addImageMessageToChat(file) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user';
    messageDiv.style.opacity = '0';
    
    const time = new Date().toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    const imageUrl = URL.createObjectURL(file);
    
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="image-message">
                <img src="${imageUrl}" alt="Uploaded image" class="image-preview" onclick="openImageModal('${imageUrl}')">
                <div class="image-caption">📷 Order list image</div>
            </div>
            <div class="message-time">${time}</div>
        </div>
    `;
    
    messagesDiv.appendChild(messageDiv);
    
    // Animate message in
    setTimeout(() => {
        messageDiv.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        messageDiv.style.opacity = '1';
    }, 10);
    
    setTimeout(() => {
        messagesDiv.scrollTo({
            top: messagesDiv.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
}

// Process image message
async function processImageMessage(file) {
    // Show processing indicator
    const processingId = showProcessingIndicator('Analyzing image and extracting order details...');
    
    try {
        // Convert image to base64
        const base64Image = await fileToBase64(file);
        
        // Send to backend for processing
        const response = await fetch(`${API_URL}/chat/image`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                image_data: base64Image,
                vendor_id: vendorId,
                vendor_name: vendorName,
                chat_history: chatHistory
            })
        });
        
        const data = await response.json();
        
        hideProcessingIndicator(processingId);
        
        if (response.ok) {
            // Add extracted text as user message
            if (data.extracted_text) {
                addMessage(`📷 Extracted from image: "${data.extracted_text}"`, 'user');
                chatHistory.push({ role: 'user', content: data.extracted_text });
            }
            
            // Add bot response
            const botResponse = data.response;
            addMessage(botResponse, 'bot');
            chatHistory.push({ role: 'assistant', content: botResponse });
            
            // Check for payment link
            if (data.payment_link) {
                addPaymentLink(data.payment_link, data.order_id);
            }
            
            saveChatHistory();
        } else {
            // Show the actual error message from backend
            const errorMessage = data.error || 'Sorry, I couldn\'t process your image. Please try again or type your order manually.';
            addMessage(errorMessage, 'bot');
            console.error('Image processing failed:', data);
        }
    } catch (error) {
        hideProcessingIndicator(processingId);
        console.error('Error processing image:', error);
        addMessage(`Error processing image: ${error.message}. Please try again.`, 'bot');
    }
}

// Add Excel message to chat
function addExcelMessageToChat(file) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user';
    messageDiv.style.opacity = '0';
    
    const time = new Date().toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="excel-message">
                <div class="file-icon">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M14,2H6A2,2 0 0,0 4,4V20A2,2 0 0,0 6,22H18A2,2 0 0,0 20,20V8L14,2M18,20H6V4H13V9H18V20Z"></path>
                        <path d="M8,12L10,14L12,12L14,14L16,12"></path>
                    </svg>
                </div>
                <div class="file-info">
                    <div class="file-name">${file.name}</div>
                    <div class="file-size">${(file.size / 1024).toFixed(1)} KB</div>
                </div>
                <div class="file-caption">📊 Excel order sheet</div>
            </div>
            <div class="message-time">${time}</div>
        </div>
    `;
    
    messagesDiv.appendChild(messageDiv);
    
    // Animate message in
    setTimeout(() => {
        messageDiv.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        messageDiv.style.opacity = '1';
    }, 10);
    
    setTimeout(() => {
        messagesDiv.scrollTo({
            top: messagesDiv.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
}

// Process Excel message
async function processExcelMessage(file) {
    // Show processing indicator
    const processingId = showProcessingIndicator('Processing Excel file and extracting order details...');
    
    try {
        // Convert Excel file to base64
        const base64Excel = await fileToBase64(file);
        
        // Send to backend for processing
        const response = await fetch(`${API_URL}/chat/excel`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                excel_data: base64Excel,
                filename: file.name,
                vendor_id: vendorId,
                vendor_name: vendorName,
                chat_history: chatHistory
            })
        });
        
        const data = await response.json();
        
        hideProcessingIndicator(processingId);
        
        if (response.ok) {
            // Add extracted text as user message
            if (data.extracted_text) {
                addMessage(`📊 Extracted from Excel: "${data.extracted_text}"`, 'user');
                chatHistory.push({ role: 'user', content: data.extracted_text });
            }
            
            // Add bot response
            const botResponse = data.response;
            addMessage(botResponse, 'bot');
            chatHistory.push({ role: 'assistant', content: botResponse });
            
            // Check for payment link
            if (data.payment_link) {
                addPaymentLink(data.payment_link, data.order_id);
            }
            
            saveChatHistory();
        } else {
            // Show the actual error message from backend
            const errorMessage = data.error || 'Sorry, I couldn\'t process your Excel file. Please try again or type your order manually.';
            addMessage(errorMessage, 'bot');
            console.error('Excel processing failed:', data);
        }
    } catch (error) {
        hideProcessingIndicator(processingId);
        console.error('Error processing Excel:', error);
        addMessage(`Error processing Excel file: ${error.message}. Please try again.`, 'bot');
    }
}

// ============================================================
// UTILITY FUNCTIONS
// ============================================================

// Convert blob to base64
function blobToBase64(blob) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result.split(',')[1]);
        reader.onerror = reject;
        reader.readAsDataURL(blob);
    });
}

// Convert file to base64
function fileToBase64(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result.split(',')[1]);
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

// Format duration
function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

// Play audio
function playAudio(audioUrl) {
    const audio = new Audio(audioUrl);
    audio.play().catch(error => {
        console.error('Error playing audio:', error);
    });
}

// Show processing indicator
function showProcessingIndicator(message) {
    const messagesDiv = document.getElementById('chatMessages');
    const processingDiv = document.createElement('div');
    const processingId = 'processing-' + Date.now();
    
    processingDiv.id = processingId;
    processingDiv.className = 'message bot';
    processingDiv.style.opacity = '0';
    
    processingDiv.innerHTML = `
        <div class="message-content">
            <div class="processing-indicator">
                <div class="processing-spinner"></div>
                <span>${message}</span>
            </div>
        </div>
    `;
    
    messagesDiv.appendChild(processingDiv);
    
    setTimeout(() => {
        processingDiv.style.transition = 'all 0.3s ease';
        processingDiv.style.opacity = '1';
    }, 10);
    
    setTimeout(() => {
        messagesDiv.scrollTo({
            top: messagesDiv.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
    
    return processingId;
}

// Hide processing indicator
function hideProcessingIndicator(processingId) {
    const processingDiv = document.getElementById(processingId);
    if (processingDiv) {
        processingDiv.style.opacity = '0';
        setTimeout(() => {
            processingDiv.remove();
        }, 300);
    }
}

// Open image modal
function openImageModal(imageUrl) {
    const modal = document.createElement('div');
    modal.className = 'image-modal';
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.9);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 1000;
        cursor: pointer;
    `;
    
    modal.innerHTML = `
        <img src="${imageUrl}" style="max-width: 90%; max-height: 90%; border-radius: 12px;">
    `;
    
    modal.onclick = () => modal.remove();
    document.body.appendChild(modal);
}

// Initialize voice recording on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeVoiceRecording();
});