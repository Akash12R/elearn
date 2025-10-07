# 🎓 BeyondChats Learning Hub

A comprehensive AI-powered e-learning platform built with Python Flask backend and modern web frontend. This platform provides intelligent study assistance, PDF management, quiz generation, and progress tracking for enhanced learning experiences.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-green.svg)
![Flask](https://img.shields.io/badge/flask-2.3+-red.svg)
![Frontend](https://img.shields.io/badge/frontend-HTML5%2FCSS3%2FJS-orange.svg)

## 🌟 Features

### 📚 **PDF Management System**
- Upload and store PDF documents securely
- Real-time PDF viewing and analysis
- File deduplication and metadata extraction
- Organized document library with search capabilities

### 🤖 **AI Study Assistant**
- Intelligent chatbot for educational queries
- Context-aware responses on various subjects
- Study tips and learning strategies
- 24/7 availability for instant help

### 🧠 **Smart Quiz Generation**
- Auto-generate quizzes from PDF content
- Multiple difficulty levels (Easy, Medium, Hard)
- Various question types (Multiple Choice, True/False)
- Instant scoring with detailed feedback

### 📊 **Progress Analytics**
- Track learning progress over time
- Quiz performance statistics
- Study session analytics
- Personalized insights and recommendations

### 🎥 **Video Recommendations**
- Curated educational content
- Topic-based video suggestions
- Integration with learning materials

## 🏗️ System Architecture

```
BeyondChats Learning Hub
├── Backend (Python Flask)
│   ├── RESTful API Server
│   ├── SQLite Database
│   ├── AI Service Integration
│   └── File Management System
└── Frontend (HTML5/CSS3/JavaScript)
    ├── Responsive Web Interface
    ├── Real-time API Communication
    ├── Interactive Components
    └── Modern UI/UX Design
```

## 🚀 Quick Start

### Prerequisites
- **Python 3.7+** - [Download Python](https://python.org/downloads/)
- **Modern Web Browser** - Chrome, Firefox, Safari, or Edge
- **Text Editor** - VS Code, Sublime Text, or any preferred editor

### One-Click Setup (Windows)
1. **Download** or clone this repository
2. **Run** `SETUP.bat` as Administrator
3. **Wait** for automatic setup completion
4. **Access** the application at the opened browser window

### Manual Setup

#### Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate
# Or on macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

#### Frontend Setup
Simply open `client/index.html` in your web browser, or serve it through a local web server:

```bash
# Using Python's built-in server
cd client
python -m http.server 3000

# Then visit: http://localhost:3000
```

## 📁 Project Structure

```
elearn/
├── 📄 README.md                 # Project documentation
├── 🔧 SETUP.bat                 # Automated setup script
├── 📂 backend/                  # Python Flask backend
│   ├── 🐍 app.py                # Main Flask application
│   ├── ⚙️ config.py             # Configuration settings
│   ├── 📋 requirements.txt      # Python dependencies
│   ├── 🚀 start.bat             # Backend startup script
│   ├── 📊 elearn.db             # SQLite database (auto-generated)
│   └── 📁 uploads/              # File storage directory
│       └── 📁 pdfs/             # PDF documents storage
└── 📂 client/                   # Frontend application
    ├── 🏠 index.html             # Main homepage
    ├── 💬 chatbot.html           # AI chatbot interface
    ├── 📚 notes.html             # PDF viewer and notes
    ├── 🧠 quiz.html              # Quiz generation and taking
    ├── 📊 progress.html          # Analytics dashboard
    ├── 🎥 videos.html            # Video recommendations
    ├── 🎨 style.css              # Styling and themes
    ├── ⚡ script.js              # Core JavaScript functionality
    └── 🔗 backend-manager.js     # Backend integration layer
```

## 🔌 API Documentation

### Authentication
Currently, no authentication is required. All endpoints are publicly accessible.

### Base URL
```
http://localhost:8080
```

### Endpoints

#### Health Check
```http
GET /api/health
```
Returns system status and version information.

#### PDF Management
```http
GET /api/pdfs                    # List all PDFs
POST /api/pdfs/upload            # Upload new PDF
GET /api/pdfs/{filename}         # Download/view PDF
```

#### AI Chatbot
```http
POST /api/chatbot/ask
Content-Type: application/json
{
  "question": "Explain photosynthesis"
}
```

#### Quiz System
```http
POST /api/quiz/generate          # Generate quiz from PDF
POST /api/quiz/submit            # Submit quiz answers
```

#### Analytics
```http
GET /api/progress                # Get user progress data
```

## 🛠️ Configuration

### Backend Configuration (`backend/config.py`)
```python
# File upload limits
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB

# Database settings
DATABASE_URL = 'elearn.db'

# API settings
API_VERSION = '1.0.0'
CORS_ORIGINS = ['http://localhost:3000']
```

### Frontend Configuration (`client/script.js`)
```javascript
const CONFIG = {
  API_BASE_URL: 'http://localhost:8080',
  APP_NAME: 'BeyondChats Learning Hub',
  VERSION: '2.0.0'
};
```

## 🎯 Key Features Explained

### 1. **Intelligent PDF Processing**
- **Text Extraction**: Uses PyPDF2 for accurate text extraction
- **Metadata Storage**: Stores file information, hash, and page count
- **Duplicate Prevention**: Hash-based duplicate file detection
- **Secure Storage**: Organized file system with UUID naming

### 2. **AI-Powered Chatbot**
- **Educational Focus**: Specialized responses for academic subjects
- **Context Awareness**: Understands educational terminology
- **Multi-Subject Support**: Physics, Chemistry, Biology, Mathematics
- **Study Strategies**: Provides learning tips and techniques

### 3. **Dynamic Quiz Generation**
- **Content Analysis**: Analyzes PDF content for question generation
- **Adaptive Difficulty**: Questions scale with selected difficulty level
- **Instant Feedback**: Immediate scoring with explanatory feedback
- **Progress Tracking**: Records attempts and performance metrics

### 4. **Comprehensive Analytics**
- **Performance Metrics**: Tracks quiz scores and completion rates
- **Usage Statistics**: Monitors feature usage and engagement
- **Learning Insights**: Identifies strengths and improvement areas
- **Historical Data**: Maintains complete activity history

## 🎨 UI/UX Features

### **Modern Design**
- Clean, intuitive interface design
- Responsive layout for all devices
- Dark/light theme compatibility
- Accessibility-focused components

### **Interactive Elements**
- Real-time feedback and notifications
- Smooth animations and transitions
- Drag-and-drop file uploads
- Progressive loading indicators

### **User Experience**
- Keyboard shortcuts for power users
- Auto-save functionality
- Offline capability indicators
- Error handling with helpful messages

## 🧪 Testing

### Backend Testing
```bash
# Test API endpoints
curl http://localhost:8080/api/health

# Test file upload
curl -X POST -F "file=@sample.pdf" http://localhost:8080/api/pdfs/upload
```

### Frontend Testing
- Open browser developer tools
- Check console for any JavaScript errors
- Test all interactive features
- Verify responsive design on different screen sizes

## 🚨 Troubleshooting

### Common Issues

#### **Backend Won't Start**
```bash
# Check Python version
python --version

# Verify dependencies
pip list

# Check port availability
netstat -an | find "8080"
```

#### **Frontend Can't Connect**
1. Verify backend is running at `http://localhost:8080`
2. Check browser console for CORS errors
3. Ensure `backend-manager.js` is loaded properly
4. Test API endpoints directly

#### **File Upload Fails**
- Check file size (max 50MB)
- Verify file is PDF format
- Ensure `uploads/pdfs` directory exists
- Check disk space availability

#### **Database Issues**
```bash
# Reset database
cd backend
del elearn.db
python -c "from app import init_db; init_db()"
```

## 🔒 Security Considerations

### Current Implementation
- File type validation (PDF only)
- Secure filename handling
- SQL injection prevention
- Input sanitization

### Production Recommendations
- Implement user authentication
- Add rate limiting
- Enable HTTPS
- Regular security audits
- Input validation enhancement

## 📈 Performance Optimization

### Backend Optimizations
- Database connection pooling
- File caching mechanisms
- API response compression
- Background task processing

### Frontend Optimizations
- Asset minification
- Lazy loading implementation
- Service worker for caching
- Image optimization

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add comments for complex logic
- Test all changes thoroughly
- Update documentation as needed

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

**BeyondChats Development Team**
- Full Stack Web Development Assignment
- AI-Powered Educational Technology

## 🙏 Acknowledgments

- **Flask Community** - For the excellent web framework
- **PyPDF2 Developers** - For PDF processing capabilities
- **Educational Technology Research** - For learning methodology insights
- **Open Source Community** - For inspiration and best practices

## 📞 Support

For support and questions:

1. **Check Documentation** - Review this README and inline comments
2. **Search Issues** - Look through existing GitHub issues
3. **Create Issue** - Submit detailed bug reports or feature requests
4. **Community Forum** - Join discussions with other users

## 🎯 Future Roadmap

### Version 2.0 (Planned)
- [ ] User authentication and profiles
- [ ] Advanced AI integration (GPT-4, Gemini)
- [ ] Mobile application development
- [ ] Collaborative study features
- [ ] Advanced analytics dashboard

### Version 3.0 (Vision)
- [ ] Machine learning recommendations
- [ ] Multi-language support
- [ ] Video conference integration
- [ ] Blockchain-based certificates
- [ ] AR/VR learning modules

---

**Made with ❤️ for BeyondChats FSWD Assignment**

*Empowering students with AI-powered learning technology*