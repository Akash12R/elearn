# BeyondChats Learning Hub - Python Backend

A comprehensive Python Flask backend for the BeyondChats e-learning platform with AI-powered features.

## Features

- 📚 **PDF Management**: Upload, store, and serve PDF documents
- 🤖 **AI Chatbot**: Educational AI assistant for answering questions
- 🧠 **Quiz Generator**: Generate quizzes from PDF content
- 📊 **Progress Tracking**: Track user learning progress and analytics
- 🔍 **Health Monitoring**: API health checks and status monitoring

## API Endpoints

### Health Check
- `GET /api/health` - Check API status

### PDF Management
- `GET /api/pdfs` - Get list of uploaded PDFs
- `POST /api/pdfs/upload` - Upload a new PDF file
- `GET /api/pdfs/<filename>` - Download/view specific PDF

### AI Chatbot
- `POST /api/chatbot/ask` - Ask questions to the AI assistant

### Quiz System
- `POST /api/quiz/generate` - Generate quiz from PDF content
- `POST /api/quiz/submit` - Submit quiz answers and get score

### Progress Tracking
- `GET /api/progress` - Get user progress and analytics

## Setup Instructions

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

   The API will be available at: `http://localhost:8080`

### Directory Structure
```
backend/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── uploads/           # PDF storage directory
│   └── pdfs/         # Uploaded PDF files
├── elearn.db         # SQLite database (created automatically)
└── README.md         # This file
```

## Database Schema

The application uses SQLite with the following tables:

- **pdfs**: Store PDF metadata and file information
- **quiz_attempts**: Track quiz scores and attempts
- **chat_history**: Store chatbot conversation history
- **user_progress**: Log user actions for analytics

## Configuration

Key configuration settings in `app.py`:

- `MAX_CONTENT_LENGTH`: 50MB (maximum file upload size)
- `UPLOAD_FOLDER`: 'uploads/pdfs' (PDF storage location)
- `DATABASE`: 'elearn.db' (SQLite database file)

## AI Features

### Chatbot Functionality
The AI assistant provides educational responses on topics like:
- Science (Physics, Chemistry, Biology)
- Mathematics (Calculus, Algebra)
- General study tips and learning strategies

### Quiz Generation
- Generates multiple-choice questions from PDF content
- Supports different difficulty levels (Easy, Medium, Hard)
- Provides instant scoring and feedback

## Error Handling

The API includes comprehensive error handling for:
- File upload errors (size, format, duplicates)
- Database connection issues
- Invalid request parameters
- Missing files or resources

## Security Features

- File type validation (PDF only)
- Secure filename handling
- File hash verification for duplicates
- CORS enabled for frontend integration

## Development

### Adding New Features
1. Add new routes in `app.py`
2. Update database schema if needed
3. Test with the frontend
4. Update this README

### Debugging
- Set `debug=True` in `app.run()` for development
- Check console logs for detailed error messages
- Use the `/api/health` endpoint to verify API status

## Production Deployment

For production deployment:
1. Set `debug=False`
2. Use a production WSGI server (gunicorn, uWSGI)
3. Configure proper logging
4. Set up database backups
5. Implement authentication if required

## API Response Format

All API responses follow this format:

**Success Response:**
```json
{
  "data": {...},
  "message": "Success message"
}
```

**Error Response:**
```json
{
  "error": "Error description"
}
```

## Troubleshooting

**Common Issues:**

1. **Port already in use:**
   - Change the port in `app.run(port=XXXX)`
   - Or kill the process using port 8080

2. **Module not found errors:**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt`

3. **File upload fails:**
   - Check file size (max 50MB)
   - Ensure file is PDF format
   - Verify upload directory exists and is writable

4. **Database errors:**
   - Delete `elearn.db` to reset database
   - Restart the application to recreate tables

## Support

For issues or questions:
1. Check the console logs for error messages
2. Verify all dependencies are installed
3. Ensure the frontend is pointing to the correct API URL
4. Test individual endpoints using tools like Postman or curl

## License

This project is part of the BeyondChats FSWD assignment.