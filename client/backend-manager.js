// Backend Integration Test and Setup
// This script tests the backend connection and sets up the environment

class BackendManager {
    constructor() {
        this.baseURL = 'http://localhost:8080';
        this.isConnected = false;
        this.retryCount = 0;
        this.maxRetries = 5;
    }

    async testConnection() {
        try {
            console.log('🔍 Testing backend connection...');
            
            // Create a promise that rejects after timeout
            const timeoutPromise = new Promise((_, reject) => 
                setTimeout(() => reject(new Error('Connection timeout')), 5000)
            );
            
            // Race between fetch and timeout
            const response = await Promise.race([
                fetch(`${this.baseURL}/api/health`, {
                    method: 'GET',
                    headers: {
                        'Accept': 'application/json',
                        'Content-Type': 'application/json'
                    }
                }),
                timeoutPromise
            ]);

            if (response.ok) {
                const data = await response.json();
                console.log('✅ Backend connected successfully!', data);
                this.isConnected = true;
                this.showConnectionStatus(true, data);
                return true;
            } else {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
        } catch (error) {
            console.log('❌ Backend connection failed:', error.message);
            this.isConnected = false;
            this.showConnectionStatus(false, error);
            return false;
        }
    }

    showConnectionStatus(connected, data) {
        // Remove existing status
        const existingStatus = document.getElementById('backend-status');
        if (existingStatus) {
            existingStatus.remove();
        }

        // Create status banner
        const status = document.createElement('div');
        status.id = 'backend-status';
        status.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            z-index: 10000;
            padding: 0.75rem 1rem;
            text-align: center;
            font-weight: 600;
            font-size: 0.9rem;
            ${connected 
                ? 'background: linear-gradient(135deg, #10b981, #059669); color: white;' 
                : 'background: linear-gradient(135deg, #ef4444, #dc2626); color: white;'
            }
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            animation: slideDown 0.3s ease;
        `;

        if (connected) {
            status.innerHTML = `
                <div style="display: flex; align-items: center; justify-content: center; gap: 0.5rem;">
                    <span>🚀</span>
                    <span>Backend Connected - ${data.service} v${data.version}</span>
                    <button onclick="document.getElementById('backend-status').remove()" 
                            style="background: rgba(255,255,255,0.2); border: none; color: white; 
                                   padding: 0.25rem 0.5rem; border-radius: 4px; margin-left: 1rem; cursor: pointer;">
                        ✕
                    </button>
                </div>
            `;
            // Auto-hide success message after 5 seconds
            setTimeout(() => {
                if (document.getElementById('backend-status')) {
                    status.style.animation = 'slideUp 0.3s ease';
                    setTimeout(() => status.remove(), 300);
                }
            }, 5000);
        } else {
            status.innerHTML = `
                <div style="display: flex; align-items: center; justify-content: center; gap: 0.5rem;">
                    <span>⚠️</span>
                    <span>Backend Disconnected - Please start the Python backend</span>
                    <button onclick="backendManager.retryConnection()" 
                            style="background: rgba(255,255,255,0.2); border: none; color: white; 
                                   padding: 0.25rem 0.75rem; border-radius: 4px; margin-left: 1rem; cursor: pointer;">
                        Retry
                    </button>
                </div>
            `;
        }

        document.body.insertBefore(status, document.body.firstChild);

        // Add CSS for animations
        if (!document.getElementById('backend-status-css')) {
            const css = document.createElement('style');
            css.id = 'backend-status-css';
            css.textContent = `
                @keyframes slideDown {
                    from { transform: translateY(-100%); }
                    to { transform: translateY(0); }
                }
                @keyframes slideUp {
                    from { transform: translateY(0); }
                    to { transform: translateY(-100%); }
                }
            `;
            document.head.appendChild(css);
        }
    }

    async retryConnection() {
        if (this.retryCount < this.maxRetries) {
            this.retryCount++;
            console.log(`🔄 Retrying connection (${this.retryCount}/${this.maxRetries})...`);
            await this.testConnection();
        } else {
            console.log('❌ Max retries reached. Please check if the backend is running.');
            this.showBackendInstructions();
        }
    }

    showBackendInstructions() {
        const instructions = document.createElement('div');
        instructions.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            padding: 2rem;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 500px;
            width: 90%;
            z-index: 10001;
            text-align: center;
            font-family: system-ui, -apple-system, sans-serif;
        `;

        instructions.innerHTML = `
            <h3 style="color: #ef4444; margin-bottom: 1rem;">🔧 Backend Setup Required</h3>
            <p style="margin-bottom: 1.5rem; line-height: 1.6;">
                The Python backend is not running. Please follow these steps:
            </p>
            <div style="text-align: left; background: #f8f9fa; padding: 1rem; border-radius: 8px; margin-bottom: 1.5rem;">
                <strong>Steps to start backend:</strong><br>
                1. Open Command Prompt/Terminal<br>
                2. Navigate to: <code>cd backend</code><br>
                3. Run: <code>start.bat</code> (Windows) or <code>python app.py</code><br>
                4. Wait for "Running on http://localhost:8080"<br>
                5. Refresh this page
            </div>
            <div style="display: flex; gap: 1rem; justify-content: center;">
                <button onclick="this.parentElement.parentElement.remove()" 
                        style="padding: 0.75rem 1.5rem; background: #6b7280; color: white; border: none; border-radius: 8px; cursor: pointer;">
                    Close
                </button>
                <button onclick="backendManager.testConnection(); this.parentElement.parentElement.remove()" 
                        style="padding: 0.75rem 1.5rem; background: #3b82f6; color: white; border: none; border-radius: 8px; cursor: pointer;">
                    Test Again
                </button>
            </div>
        `;

        // Add backdrop
        const backdrop = document.createElement('div');
        backdrop.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0,0,0,0.5);
            z-index: 10000;
        `;
        backdrop.onclick = () => {
            backdrop.remove();
            instructions.remove();
        };

        document.body.appendChild(backdrop);
        document.body.appendChild(instructions);
    }

    // Enhanced API methods with better error handling
    async uploadPDF(file, onProgress = null) {
        if (!this.isConnected) {
            throw new Error('Backend not connected');
        }

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch(`${this.baseURL}/api/pdfs/upload`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || `Upload failed: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Upload error:', error);
            throw error;
        }
    }

    async getPDFs() {
        if (!this.isConnected) {
            throw new Error('Backend not connected');
        }

        try {
            const response = await fetch(`${this.baseURL}/api/pdfs`);
            if (!response.ok) {
                throw new Error(`Failed to fetch PDFs: ${response.statusText}`);
            }
            return await response.json();
        } catch (error) {
            console.error('Error fetching PDFs:', error);
            throw error;
        }
    }

    async askChatbot(question) {
        if (!this.isConnected) {
            throw new Error('Backend not connected');
        }

        try {
            const response = await fetch(`${this.baseURL}/api/chatbot/ask`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question })
            });

            if (!response.ok) {
                throw new Error(`Chatbot error: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Chatbot error:', error);
            throw error;
        }
    }

    async generateQuiz(pdfName, options = {}) {
        if (!this.isConnected) {
            throw new Error('Backend not connected');
        }

        try {
            const response = await fetch(`${this.baseURL}/api/quiz/generate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    pdfName,
                    difficulty: options.difficulty || 'medium',
                    questionCount: options.questionCount || 10
                })
            });

            if (!response.ok) {
                throw new Error(`Quiz generation failed: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Quiz generation error:', error);
            throw error;
        }
    }

    async submitQuiz(answers, pdfName, options = {}) {
        if (!this.isConnected) {
            throw new Error('Backend not connected');
        }

        try {
            const response = await fetch(`${this.baseURL}/api/quiz/submit`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    answers,
                    pdfName,
                    difficulty: options.difficulty || 'medium',
                    timeTaken: options.timeTaken || 0
                })
            });

            if (!response.ok) {
                throw new Error(`Quiz submission failed: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Quiz submission error:', error);
            throw error;
        }
    }

    async getProgress() {
        if (!this.isConnected) {
            throw new Error('Backend not connected');
        }

        try {
            const response = await fetch(`${this.baseURL}/api/progress`);
            if (!response.ok) {
                throw new Error(`Failed to fetch progress: ${response.statusText}`);
            }
            return await response.json();
        } catch (error) {
            console.error('Progress fetch error:', error);
            throw error;
        }
    }
}

// Initialize backend manager
const backendManager = new BackendManager();

// Test connection when page loads
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Page loaded, initializing backend connection...');
    // Test connection immediately and then retry if needed
    backendManager.testConnection();
    
    // Also test after a delay in case backend takes time to start
    setTimeout(() => {
        if (!backendManager.isConnected) {
            console.log('⏰ Retrying connection after delay...');
            backendManager.testConnection();
        }
    }, 2000);
    
    // Set up periodic health check
    setInterval(() => {
        if (!backendManager.isConnected) {
            backendManager.testConnection();
        }
    }, 10000); // Check every 10 seconds if disconnected
});

// Make it globally available
window.backendManager = backendManager;

// Update the existing API object to use backendManager
if (window.BeyondChats && window.BeyondChats.API) {
    window.BeyondChats.API = {
        async getPdfs() {
            return backendManager.getPDFs();
        },
        async uploadPdf(file) {
            return backendManager.uploadPDF(file);
        },
        async askChatbot(question) {
            return backendManager.askChatbot(question);
        },
        async generateQuiz(pdfName, options) {
            return backendManager.generateQuiz(pdfName, options);
        }
    };
}