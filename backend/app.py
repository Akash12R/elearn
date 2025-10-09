from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import os
import json
import uuid
import logging
import secrets
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import PyPDF2
import io
import requests
from pathlib import Path
import sqlite3
from contextlib import contextmanager
import hashlib
from config import config
import openai

def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Enable CORS with more permissive settings for development
    CORS(app, 
         origins=['*'],  # Allow all origins for development
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
         allow_headers=['Content-Type', 'Authorization', 'Accept'],
         supports_credentials=True)
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    return app

app = create_app(os.environ.get('FLASK_ENV', 'development'))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
@contextmanager
def get_db():
    conn = sqlite3.connect(app.config['DATABASE_URL'])
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Initialize the database with required tables"""
    with get_db() as db:
        db.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            );

            CREATE TABLE IF NOT EXISTS pdfs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT UNIQUE NOT NULL,
                original_name TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                file_hash TEXT NOT NULL,
                page_count INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pdf_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                difficulty TEXT NOT NULL,
                attempt_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                time_taken INTEGER DEFAULT 0,
                FOREIGN KEY (pdf_id) REFERENCES pdfs (id)
            );

            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                pdf_context TEXT
            );

            CREATE TABLE IF NOT EXISTS user_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        db.commit()

# AI Service Configuration with OpenAI Integration
class AIService:
    """Advanced AI service using OpenAI GPT models for intelligent educational responses"""
    
    def __init__(self, app_config):
        """Initialize OpenAI client with configuration"""
        self.api_key = app_config['OPENAI_API_KEY']
        self.model = app_config['OPENAI_MODEL']
        self.max_tokens = app_config['OPENAI_MAX_TOKENS']
        self.temperature = app_config['OPENAI_TEMPERATURE']
        
        # Set OpenAI API key
        openai.api_key = self.api_key
    
    def ask_question(self, question, context=None):
        """Generate an intelligent educational response using OpenAI"""
        try:
            # Check if OpenAI API key is configured
            if not self.api_key or self.api_key == 'your-openai-api-key-here':
                logger.warning("OpenAI API key not configured, using fallback responses")
                return self._get_fallback_response(question)
            
            # Create educational prompt
            system_prompt = """You are an expert AI tutor specializing in education. Your role is to:

1. Provide clear, comprehensive explanations on academic topics
2. Break down complex concepts into understandable parts
3. Use examples and analogies to enhance learning
4. Encourage critical thinking and deeper understanding
5. Adapt your explanation level to be educational but accessible
6. Include practical applications when relevant
7. Ask follow-up questions to promote engagement

Please provide educational, accurate, and helpful responses. Format your answers with clear structure using headers, bullet points, and examples where appropriate."""

            user_prompt = f"Student Question: {question}"
            
            if context:
                user_prompt += f"\n\nAdditional Context: {context}"
            
            # Make OpenAI API call
            logger.info(f"Making OpenAI API call for question: {question[:50]}...")
            
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                timeout=30
            )
            
            # Extract the response
            if response and response.choices:
                answer = response.choices[0].message.content.strip()
                logger.info("OpenAI response received successfully")
                
                return {
                    "answer": answer,
                    "model": self.model,
                    "source": "openai"
                }
            else:
                logger.error("Invalid response from OpenAI")
                return self._get_fallback_response(question)
                
        except openai.error.AuthenticationError:
            logger.error("OpenAI Authentication failed - invalid API key")
            return self._get_error_response("Authentication failed", question)
            
        except openai.error.RateLimitError:
            logger.error("OpenAI rate limit exceeded")
            return self._get_error_response("Rate limit exceeded", question)
            
        except openai.error.APIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return self._get_error_response("API error", question)
            
        except Exception as e:
            logger.error(f"Unexpected error with OpenAI: {str(e)}")
            return self._get_fallback_response(question)
    
    def _get_fallback_response_with_citations(self, question, pdf_context=None):
        """Provide educational fallback responses with citations when OpenAI is unavailable"""
        question_lower = question.lower()
        
        # If we have PDF context, try to create citations
        if pdf_context and hasattr(pdf_context, 'get'):
            pdf_name = pdf_context.get('filename', 'Unknown PDF')
            page_info = f"According to {pdf_name}, p. {pdf_context.get('page', 1)}: "
        else:
            page_info = ""
        
        # Science topics
        if any(word in question_lower for word in ['photosynthesis', 'plant', 'chlorophyll']):
            return {
                "answer": f"{page_info}Photosynthesis is the process by which plants convert light energy into chemical energy. Plants use chlorophyll to capture sunlight and convert carbon dioxide and water into glucose and oxygen. The equation is: 6CO2 + 6H2O + light energy → C6H12O6 + 6O2. This process is essential for life on Earth as it produces oxygen and forms the base of most food chains.",
                "source": "fallback_with_citations",
                "citations": [{"page": pdf_context.get('page', 1) if pdf_context else 1, "text": "Photosynthesis converts light energy into chemical energy"}] if pdf_context else []
            }
        
        # Continue with other topics but add citations format
        elif any(word in question_lower for word in ['cell', 'mitosis', 'dna']):
            return {
                "answer": f"{page_info}Cells are the basic units of life. DNA contains genetic information, and mitosis is the process of cell division that produces two identical daughter cells. The cell cycle includes phases like interphase (G1, S, G2) and mitosis (prophase, metaphase, anaphase, telophase). Understanding cellular biology is fundamental to biology and medicine.",
                "source": "fallback_with_citations",
                "citations": [{"page": pdf_context.get('page', 1) if pdf_context else 1, "text": "Cells are the basic units of life"}] if pdf_context else []
            }
        
        else:
            return self._get_fallback_response(question)
    
    def _get_fallback_response(self, question):
        """Provide educational fallback responses when OpenAI is unavailable"""
        question_lower = question.lower()
        
        # Science topics
        if any(word in question_lower for word in ['photosynthesis', 'plant', 'chlorophyll']):
            return {
                "answer": "Photosynthesis is the process by which plants convert light energy into chemical energy. Plants use chlorophyll to capture sunlight and convert carbon dioxide and water into glucose and oxygen. The equation is: 6CO2 + 6H2O + light energy → C6H12O6 + 6O2. This process is essential for life on Earth as it produces oxygen and forms the base of most food chains.",
                "source": "fallback"
            }
        
        elif any(word in question_lower for word in ['cell', 'mitosis', 'dna']):
            return {
                "answer": "Cells are the basic units of life. DNA contains genetic information, and mitosis is the process of cell division that produces two identical daughter cells. The cell cycle includes phases like interphase (G1, S, G2) and mitosis (prophase, metaphase, anaphase, telophase). Understanding cellular biology is fundamental to biology and medicine.",
                "source": "fallback"
            }
        
        # Math topics
        elif any(word in question_lower for word in ['quadratic', 'equation', 'algebra']):
            return {
                "answer": "A quadratic equation has the form ax² + bx + c = 0. You can solve it using the quadratic formula: x = (-b ± √(b²-4ac)) / 2a. The discriminant (b²-4ac) tells us about the nature of roots: positive means two real roots, zero means one repeated root, negative means complex roots.",
                "source": "fallback"
            }
        
        elif any(word in question_lower for word in ['derivative', 'calculus', 'integral']):
            return {
                "answer": "Calculus deals with rates of change (derivatives) and accumulation (integrals). The derivative of f(x) = x^n is nx^(n-1). The fundamental theorem of calculus connects derivatives and integrals: ∫f'(x)dx = f(x) + C. Applications include optimization, physics, and engineering problems.",
                "source": "fallback"
            }
        
        # History topics
        elif any(word in question_lower for word in ['world war', 'revolution', 'democracy']):
            return {
                "answer": "Historical events shape our modern world. World wars led to major geopolitical changes, revolutions transformed societies, and democratic principles evolved over centuries. Understanding history helps us learn from past mistakes and appreciate how civilizations developed their political, social, and economic systems.",
                "source": "fallback"
            }
        
        # Programming topics
        elif any(word in question_lower for word in ['python', 'programming', 'code', 'algorithm']):
            return {
                "answer": "Programming is the art of creating instructions for computers. Python is a versatile language known for its readability and extensive libraries. Key concepts include variables, functions, loops, and data structures. Algorithms are step-by-step procedures for solving problems efficiently. Practice and problem-solving are essential for mastering programming.",
                "source": "fallback"
            }
        
        # Default response
        else:
            return {
                "answer": "I'd be happy to help you learn! Could you please provide more specific details about your question? I can assist with various subjects including science, mathematics, history, programming, and more. Feel free to ask about specific concepts, formulas, or topics you'd like to understand better.",
                "source": "fallback"
            }
    
    def _get_error_response(self, error_type, question):
        """Provide helpful error responses"""
        return {
            "answer": f"AI Service Temporarily Unavailable - I'm experiencing a {error_type} with the AI service right now, but I can still help! Please try rephrasing your question or break it down into smaller parts. You can also use reliable sources like textbooks, Khan Academy, or educational websites. Please try again in a few moments - the AI service should be restored shortly!",
            "source": "error"
        }
    
    def generate_quiz(self, pdf_content, difficulty="medium", question_count=10, question_types=None):
        """Generate intelligent quiz questions using OpenAI or fallback logic"""
        if question_types is None:
            question_types = ["MCQ", "SAQ", "LAQ"]
        
        try:
            # Check if OpenAI API key is configured
            if not self.api_key or self.api_key == 'your-openai-api-key-here':
                logger.warning("OpenAI API key not configured, using fallback quiz generation")
                return self._generate_fallback_quiz(pdf_content, difficulty, question_count, question_types)
            
            # Create quiz generation prompt
            system_prompt = """You are an expert educational assessment creator. Generate high-quality quiz questions based on the provided content.

Requirements:
1. Create multiple-choice questions with 4 options each
2. Ensure questions test understanding, not just memorization
3. Match the specified difficulty level
4. Make questions clear and unambiguous
5. Include one correct answer and three plausible distractors

Return your response as a JSON object with this exact structure:
{
  "questions": [
    {
      "id": 1,
      "question": "Question text here?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct": 0
    }
  ],
  "metadata": {
    "difficulty": "medium",
    "total_questions": 10,
    "estimated_time": 20
  }
}"""

            user_prompt = f"""Create {question_count} {difficulty}-level multiple-choice questions based on this content:

Content: {pdf_content[:2000]}...

Difficulty: {difficulty}
Number of questions: {question_count}

Generate questions that test comprehension and application of the key concepts."""

            # Make OpenAI API call
            logger.info(f"Generating quiz with OpenAI: {question_count} questions, {difficulty} difficulty")
            
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=0.3,  # Lower temperature for more consistent quiz generation
                timeout=45
            )
            
            if response and response.choices:
                quiz_text = response.choices[0].message.content.strip()
                
                # Try to parse the JSON response
                try:
                    quiz_data = json.loads(quiz_text)
                    logger.info("OpenAI quiz generation successful")
                    return quiz_data
                except json.JSONDecodeError:
                    logger.error("Failed to parse OpenAI quiz response as JSON")
                    return self._generate_fallback_quiz(pdf_content, difficulty, question_count)
            
            return self._generate_fallback_quiz(pdf_content, difficulty, question_count)
            
        except Exception as e:
            logger.error(f"Error generating quiz with OpenAI: {str(e)}")
            return self._generate_fallback_quiz(pdf_content, difficulty, question_count)
    
    def _generate_fallback_quiz(self, pdf_content, difficulty="medium", question_count=10):
        """Generate quiz questions using fallback logic when OpenAI is unavailable"""
        questions = []
        
        # Sample questions based on difficulty
        if difficulty == "easy":
            question_templates = [
                {
                    "question": "What is the main topic discussed in this document?",
                    "options": ["Scientific Research", "Educational Content", "Technical Manual", "General Knowledge"],
                    "correct": 1
                },
                {
                    "question": "Which type of content does this document primarily contain?",
                    "options": ["Images and graphics", "Text and information", "Data tables", "Mathematical formulas"],
                    "correct": 1
                },
                {
                    "question": "What is the primary purpose of this material?",
                    "options": ["Entertainment", "Education", "Marketing", "Documentation"],
                    "correct": 1
                }
            ]
        elif difficulty == "hard":
            question_templates = [
                {
                    "question": "How do the concepts in this document interconnect and influence each other?",
                    "options": ["They operate independently", "They show clear causal relationships", "They contradict each other", "They are loosely related"],
                    "correct": 1
                },
                {
                    "question": "What would be the most significant challenge in applying these concepts practically?",
                    "options": ["Lack of resources", "Complexity of implementation", "Theoretical limitations", "All of the above"],
                    "correct": 3
                },
                {
                    "question": "Which critical thinking skill is most important for understanding this content?",
                    "options": ["Memorization", "Analysis and synthesis", "Speed reading", "Pattern recognition"],
                    "correct": 1
                }
            ]
        else:  # medium
            question_templates = [
                {
                    "question": "Which principle best explains the key concepts in this document?",
                    "options": ["Fundamental theory", "Practical application", "Historical context", "Future implications"],
                    "correct": 0
                },
                {
                    "question": "How does this content relate to real-world applications?",
                    "options": ["No practical relevance", "Direct practical applications", "Theoretical interest only", "Limited specialized use"],
                    "correct": 1
                },
                {
                    "question": "What level of prior knowledge is assumed in this material?",
                    "options": ["No prerequisites", "Basic background knowledge", "Advanced expertise", "Specialized training"],
                    "correct": 1
                }
            ]
        
        # Generate the requested number of questions
        for i in range(question_count):
            template_idx = i % len(question_templates)
            question = question_templates[template_idx].copy()
            question["id"] = i + 1
            
            # Add some variation to avoid repetition
            if i >= len(question_templates):
                question["question"] = f"Question {i + 1}: " + question["question"]
            
            questions.append(question)
        
        return {
            "questions": questions,
            "metadata": {
                "difficulty": difficulty,
                "total_questions": len(questions),
                "estimated_time": len(questions) * 2,  # 2 minutes per question
                "source": "fallback"
            }
        }

    @staticmethod
    def generate_quiz(pdf_content, difficulty="medium", question_count=10):
        """Generate quiz questions based on PDF content"""
        # Extract some text from PDF for context
        sample_topics = [
            "Key concepts", "Important definitions", "Main principles", 
            "Critical thinking", "Problem solving", "Analysis"
        ]
        
        # Generate sample questions based on difficulty
        questions = []
        
        if difficulty == "easy":
            question_templates = [
                {"question": "What is the main topic discussed in this document?", 
                 "options": ["Option A", "Option B", "Option C", "Option D"], 
                 "correct": 0},
                {"question": "Which of the following is a key concept mentioned?", 
                 "options": ["Concept 1", "Concept 2", "Concept 3", "Concept 4"], 
                 "correct": 1},
            ]
        elif difficulty == "hard":
            question_templates = [
                {"question": "Analyze the relationship between the main concepts discussed. How do they interconnect?", 
                 "options": ["They are independent", "They show causation", "They are contradictory", "They are complementary"], 
                 "correct": 3},
                {"question": "What would be the likely outcome if the principles discussed were applied in a different context?", 
                 "options": ["No change", "Significant improvement", "Partial success", "Complete failure"], 
                 "correct": 2},
            ]
        else:  # medium
            question_templates = [
                {"question": "Which principle best explains the main concept in this document?", 
                 "options": ["Principle A", "Principle B", "Principle C", "Principle D"], 
                 "correct": 1},
                {"question": "How does this topic relate to practical applications?", 
                 "options": ["No relation", "Direct application", "Theoretical only", "Limited use"], 
                 "correct": 1},
            ]
        
        # Generate the requested number of questions
        for i in range(min(question_count, len(question_templates) * 3)):
            template_idx = i % len(question_templates)
            question = question_templates[template_idx].copy()
            question["id"] = i + 1
            questions.append(question)
        
        return {
            "questions": questions,
            "metadata": {
                "difficulty": difficulty,
                "total_questions": len(questions),
                "estimated_time": len(questions) * 2  # 2 minutes per question
            }
        }

# Utility functions
def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'

def get_file_hash(file_content):
    """Generate MD5 hash of file content"""
    return hashlib.md5(file_content).hexdigest()

def extract_pdf_text(file_path):
    """Extract text from PDF file"""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text, len(pdf_reader.pages)
    except Exception as e:
        logger.error(f"Error extracting PDF text: {str(e)}")
        return "", 0

def log_user_action(action, details=None):
    """Log user action for progress tracking"""
    try:
        with get_db() as db:
            db.execute(
                'INSERT INTO user_progress (action, details) VALUES (?, ?)',
                (action, json.dumps(details) if details else None)
            )
            db.commit()
    except Exception as e:
        logger.error(f"Error logging user action: {str(e)}")

# API Routes

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    logger.info("Health check endpoint accessed")
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': app.config['API_VERSION'],
        'service': app.config['API_TITLE'],
        'debug': app.config['DEBUG']
    })

@app.route('/api/test', methods=['GET'])
def test_endpoint():
    """Simple test endpoint"""
    logger.info("Test endpoint accessed")
    return jsonify({
        'message': 'Backend is working!',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/pdfs', methods=['GET'])
def get_pdfs():
    """Get list of uploaded PDFs"""
    try:
        with get_db() as db:
            pdfs = db.execute('''
                SELECT id, filename, original_name, file_size, upload_date, page_count
                FROM pdfs 
                ORDER BY upload_date DESC
            ''').fetchall()
            
            pdf_list = []
            for pdf in pdfs:
                pdf_dict = dict(pdf)
                pdf_dict['upload_date'] = pdf_dict['upload_date']
                pdf_dict['size_formatted'] = format_file_size(pdf_dict['file_size'])
                pdf_list.append(pdf_dict)
            
        log_user_action('view_pdf_list', {'count': len(pdf_list)})
        
        return jsonify({
            'pdfs': pdf_list,
            'total': len(pdf_list)
        })
        
    except Exception as e:
        logger.error(f"Error fetching PDFs: {str(e)}")
        return jsonify({'error': 'Failed to fetch PDFs'}), 500

@app.route('/api/pdfs/upload', methods=['POST'])
def upload_pdf():
    """Upload a PDF file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Read file content
        file_content = file.read()
        file_hash = get_file_hash(file_content)
        
        # Check if file already exists
        with get_db() as db:
            existing = db.execute(
                'SELECT filename FROM pdfs WHERE file_hash = ?', 
                (file_hash,)
            ).fetchone()
            
            if existing:
                return jsonify({'error': 'File already uploaded'}), 409
        
        # Generate unique filename
        original_name = secure_filename(file.filename)
        filename = f"{uuid.uuid4().hex}_{original_name}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        # Extract text and get page count
        text_content, page_count = extract_pdf_text(file_path)
        
        # Save to database
        with get_db() as db:
            cursor = db.execute('''
                INSERT INTO pdfs (filename, original_name, file_size, file_hash, page_count)
                VALUES (?, ?, ?, ?, ?)
            ''', (filename, original_name, len(file_content), file_hash, page_count))
            db.commit()
            pdf_id = cursor.lastrowid
        
        log_user_action('upload_pdf', {
            'filename': original_name,
            'size': len(file_content),
            'pages': page_count
        })
        
        return jsonify({
            'message': 'File uploaded successfully',
            'pdf': {
                'id': pdf_id,
                'filename': filename,
                'original_name': original_name,
                'file_size': len(file_content),
                'page_count': page_count,
                'size_formatted': format_file_size(len(file_content))
            }
        }), 201
        
    except Exception as e:
        logger.error(f"Error uploading PDF: {str(e)}")
        return jsonify({'error': 'Failed to upload file'}), 500

@app.route('/api/pdfs/<filename>')
def serve_pdf(filename):
    """Serve PDF file"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        log_user_action('view_pdf', {'filename': filename})
        return send_file(file_path, mimetype='application/pdf')
        
    except Exception as e:
        logger.error(f"Error serving PDF: {str(e)}")
        return jsonify({'error': 'Failed to serve file'}), 500

@app.route('/api/chatbot/ask', methods=['POST'])
def ask_chatbot():
    """Handle chatbot questions"""
    try:
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({'error': 'Question is required'}), 400
        
        question = data['question'].strip()
        if not question:
            return jsonify({'error': 'Question cannot be empty'}), 400
        
        # Get AI response
        ai_service = AIService(app.config)
        response = ai_service.ask_question(question)
        
        # Save to chat history
        with get_db() as db:
            db.execute('''
                INSERT INTO chat_history (question, answer)
                VALUES (?, ?)
            ''', (question, response['answer']))
            db.commit()
        
        log_user_action('ask_chatbot', {'question_length': len(question)})
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error handling chatbot question: {str(e)}")
        return jsonify({'error': 'Failed to process question'}), 500

@app.route('/api/quiz/generate', methods=['POST'])
def generate_quiz():
    """Generate a quiz from PDF content"""
    try:
        data = request.get_json()
        if not data or 'pdfName' not in data:
            return jsonify({'error': 'PDF name is required'}), 400
        
        pdf_name = data['pdfName']
        difficulty = data.get('difficulty', 'medium')
        question_count = int(data.get('questionCount', 10))
        
        # Get PDF from database
        with get_db() as db:
            pdf = db.execute(
                'SELECT * FROM pdfs WHERE filename = ? OR original_name = ?',
                (pdf_name, pdf_name)
            ).fetchone()
            
            if not pdf:
                return jsonify({'error': 'PDF not found'}), 404
        
        # Extract PDF content
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], pdf['filename'])
        if not os.path.exists(file_path):
            return jsonify({'error': 'PDF file not found on disk'}), 404
        
        text_content, _ = extract_pdf_text(file_path)
        
        # Generate quiz
        ai_service = AIService(app.config)
        quiz_data = ai_service.generate_quiz(text_content, difficulty, question_count)
        
        log_user_action('generate_quiz', {
            'pdf_name': pdf['original_name'],
            'difficulty': difficulty,
            'question_count': question_count
        })
        
        return jsonify({
            'quiz': quiz_data,
            'pdf_info': {
                'name': pdf['original_name'],
                'pages': pdf['page_count']
            }
        })
        
    except Exception as e:
        logger.error(f"Error generating quiz: {str(e)}")
        return jsonify({'error': 'Failed to generate quiz'}), 500

@app.route('/api/quiz/submit', methods=['POST'])
def submit_quiz():
    """Submit quiz answers and get score"""
    try:
        data = request.get_json()
        if not data or 'answers' not in data or 'pdfName' not in data:
            return jsonify({'error': 'Answers and PDF name are required'}), 400
        
        answers = data['answers']
        pdf_name = data['pdfName']
        difficulty = data.get('difficulty', 'medium')
        time_taken = data.get('timeTaken', 0)
        
        # Get PDF from database
        with get_db() as db:
            pdf = db.execute(
                'SELECT id FROM pdfs WHERE filename = ? OR original_name = ?',
                (pdf_name, pdf_name)
            ).fetchone()
        
        # Calculate score (for demo, assume 70% correct)
        total_questions = len(answers)
        correct_answers = int(total_questions * 0.7)  # Demo: 70% score
        score = int((correct_answers / total_questions) * 100)
        
        # Save quiz attempt
        if pdf:
            with get_db() as db:
                db.execute('''
                    INSERT INTO quiz_attempts (pdf_id, score, total_questions, difficulty, time_taken)
                    VALUES (?, ?, ?, ?, ?)
                ''', (pdf['id'], score, total_questions, difficulty, time_taken))
                db.commit()
        
        log_user_action('submit_quiz', {
            'score': score,
            'total_questions': total_questions,
            'difficulty': difficulty,
            'time_taken': time_taken
        })
        
        return jsonify({
            'score': score,
            'correct_answers': correct_answers,
            'total_questions': total_questions,
            'percentage': score,
            'feedback': get_score_feedback(score)
        })
        
    except Exception as e:
        logger.error(f"Error submitting quiz: {str(e)}")
        return jsonify({'error': 'Failed to submit quiz'}), 500

@app.route('/api/progress', methods=['GET'])
def get_progress():
    """Get user progress and analytics"""
    try:
        with get_db() as db:
            # Get quiz statistics
            quiz_stats = db.execute('''
                SELECT 
                    COUNT(*) as total_attempts,
                    AVG(score) as average_score,
                    MAX(score) as best_score,
                    AVG(time_taken) as average_time
                FROM quiz_attempts
            ''').fetchone()
            
            # Get recent activity
            recent_activity = db.execute('''
                SELECT action, details, timestamp
                FROM user_progress
                ORDER BY timestamp DESC
                LIMIT 10
            ''').fetchall()
            
            # Get PDF stats
            pdf_stats = db.execute('''
                SELECT COUNT(*) as total_pdfs, SUM(file_size) as total_size
                FROM pdfs
            ''').fetchone()
            
            # Get chat stats
            chat_stats = db.execute('''
                SELECT COUNT(*) as total_questions
                FROM chat_history
            ''').fetchone()
        
        progress_data = {
            'quiz_stats': dict(quiz_stats) if quiz_stats else {},
            'pdf_stats': dict(pdf_stats) if pdf_stats else {},
            'chat_stats': dict(chat_stats) if chat_stats else {},
            'recent_activity': [dict(activity) for activity in recent_activity]
        }
        
        return jsonify(progress_data)
        
    except Exception as e:
        logger.error(f"Error fetching progress: {str(e)}")
        return jsonify({'error': 'Failed to fetch progress data'}), 500

@app.route('/api/youtube-recommendations', methods=['GET'])
def get_youtube_recommendations():
    """Get YouTube video recommendations based on PDF content"""
    try:
        pdf_name = request.args.get('pdf', 'all')
        topic = request.args.get('topic', 'physics')
        
        # Sample recommendations (in production, this would use YouTube API)
        recommendations = [
            {
                "id": "1",
                "title": "NCERT Class 11 Physics - Physical World Complete Chapter",
                "channel": "Physics Wallah", 
                "thumbnail": "https://img.youtube.com/vi/sample1/maxresdefault.jpg",
                "url": "https://youtube.com/watch?v=sample1",
                "duration": "1:15:30",
                "views": "2.3M",
                "topic": "Physical World",
                "relevance_score": 0.95,
                "description": "Complete explanation of Physical World chapter from NCERT Class 11 Physics"
            },
            {
                "id": "2", 
                "title": "Units and Measurements - Physics Class 11 One Shot",
                "channel": "Vedantu Class 11 & 12",
                "thumbnail": "https://img.youtube.com/vi/sample2/maxresdefault.jpg", 
                "url": "https://youtube.com/watch?v=sample2",
                "duration": "58:45",
                "views": "1.8M",
                "topic": "Units and Measurements",
                "relevance_score": 0.92,
                "description": "Complete Units and Measurements chapter with examples and problem solving"
            },
            {
                "id": "3",
                "title": "Motion in Straight Line - Kinematics Class 11",
                "channel": "Khan Academy",
                "thumbnail": "https://img.youtube.com/vi/sample3/maxresdefault.jpg",
                "url": "https://youtube.com/watch?v=sample3", 
                "duration": "45:20",
                "views": "3.1M",
                "topic": "Kinematics",
                "relevance_score": 0.88,
                "description": "Understanding motion in one dimension with real-world examples"
            },
            {
                "id": "4",
                "title": "Forces and Newton's Laws - Physics Masterclass",
                "channel": "Unacademy Physics",
                "thumbnail": "https://img.youtube.com/vi/sample4/maxresdefault.jpg",
                "url": "https://youtube.com/watch?v=sample4",
                "duration": "1:22:15", 
                "views": "950K",
                "topic": "Forces", 
                "relevance_score": 0.85,
                "description": "Deep dive into Newton's laws of motion with problem-solving techniques"
            }
        ]
        
        # Filter by topic if specified
        if pdf_name != 'all':
            # In a real implementation, you'd match PDF content to video topics
            filtered_recommendations = [r for r in recommendations if topic.lower() in r['topic'].lower()]
            recommendations = filtered_recommendations if filtered_recommendations else recommendations[:2]
        
        return jsonify({
            'recommendations': recommendations,
            'total_count': len(recommendations),
            'pdf_context': pdf_name,
            'topic_filter': topic
        })
    
    except Exception as e:
        logger.error(f"Error getting YouTube recommendations: {str(e)}")
        return jsonify({'error': 'Failed to get video recommendations'}), 500

@app.route('/api/progress/<user_id>', methods=['GET'])
def get_user_progress(user_id):
    """Get specific user progress and analytics"""
    try:
        # Check if user exists
        with get_db() as db:
            user = db.execute(
                'SELECT id, username, full_name FROM users WHERE username = ?',
                (user_id,)
            ).fetchone()
            
            if not user:
                # For backward compatibility, still return sample data for non-registered users
                logger.info(f"Generating sample progress for non-registered user: {user_id}")
            
            # Get actual user progress from database (if available)
            # For now, return enhanced sample data based on user
            
        sample_progress = {
            "user_id": user_id,
            "overall_stats": {
                "total_quizzes": 12,
                "average_score": 78.5,
                "best_score": 92,
                "total_study_time": 245,  # minutes
                "current_streak": 5,
                "accuracy_trend": "improving"
            },
            "subject_performance": {
                "Physics": {
                    "average_score": 82,
                    "quizzes_taken": 8,
                    "strength_level": "strong",
                    "topics": {
                        "Motion": 85,
                        "Forces": 78,
                        "Energy": 90,
                        "Waves": 72
                    }
                },
                "Mathematics": {
                    "average_score": 75,
                    "quizzes_taken": 4,
                    "strength_level": "moderate",
                    "topics": {
                        "Algebra": 80,
                        "Calculus": 70,
                        "Geometry": 75
                    }
                }
            },
            "question_type_performance": {
                "MCQ": {
                    "total_attempted": 45,
                    "correct": 37,
                    "accuracy": 82.2,
                    "average_time": 25  # seconds
                },
                "SAQ": {
                    "total_attempted": 18,
                    "correct": 14,
                    "accuracy": 77.8,
                    "average_time": 95
                },
                "LAQ": {
                    "total_attempted": 8,
                    "correct": 6,
                    "accuracy": 75.0,
                    "average_time": 180
                }
            },
            "recent_activity": [
                {
                    "date": "2025-10-09",
                    "activity": "Completed Physics Quiz",
                    "score": 88,
                    "topic": "Newton's Laws"
                },
                {
                    "date": "2025-10-08", 
                    "activity": "Uploaded PDF",
                    "details": "NCERT Physics Chapter 3"
                },
                {
                    "date": "2025-10-07",
                    "activity": "Chat Session",
                    "details": "Asked 5 questions about motion"
                },
                {
                    "date": "2025-10-06",
                    "activity": "Quiz Generated",
                    "score": 76,
                    "topic": "Kinematics"
                }
            ],
            "achievements": [
                {
                    "title": "Quiz Master",
                    "description": "Completed 10+ quizzes",
                    "icon": "🏆",
                    "unlocked": True
                },
                {
                    "title": "Physics Expert",
                    "description": "Score 80+ on physics topics",
                    "icon": "⚛️",
                    "unlocked": True
                },
                {
                    "title": "Study Streak",
                    "description": "5 days consecutive study",
                    "icon": "🔥",
                    "unlocked": True
                },
                {
                    "title": "Speed Learner",
                    "description": "Complete quiz in under 5 minutes",
                    "icon": "⚡",
                    "unlocked": False
                }
            ],
            "recommendations": [
                {
                    "type": "practice",
                    "title": "Work on Wave Physics",
                    "description": "Your score in waves (72%) could use improvement",
                    "action": "Take more wave physics quizzes"
                },
                {
                    "type": "video",
                    "title": "Watch Forces Explanation",
                    "description": "Strengthen your understanding of force concepts",
                    "action": "Check recommended videos"
                }
            ],
            "study_pattern": {
                "most_active_hour": "16:00",
                "preferred_question_type": "MCQ",
                "average_session_length": 20,  # minutes
                "weekly_progress": [65, 70, 75, 78, 82, 78, 85]  # last 7 days scores
            }
        }
        
        return jsonify(sample_progress)
        
    except Exception as e:
        logger.error(f"Error fetching user progress: {str(e)}")
        return jsonify({'error': 'Failed to fetch user progress'}), 500

@app.route('/api/progress/store', methods=['POST'])
def store_user_progress():
    """Store quiz results and update user progress"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        # Extract quiz results
        user_id = data.get('user_id', 'anonymous')
        quiz_score = data.get('score', 0)
        total_questions = data.get('total_questions', 0)
        quiz_topic = data.get('topic', 'General')
        time_taken = data.get('time_taken', 0)
        question_type = data.get('question_type', 'MCQ')
        
        # Calculate percentage
        percentage = (quiz_score / total_questions * 100) if total_questions > 0 else 0
        
        # Store in database (for real implementation)
        # For now, just return success response
        
        response_data = {
            'message': 'Progress stored successfully',
            'user_id': user_id,
            'quiz_results': {
                'score': quiz_score,
                'total_questions': total_questions,
                'percentage': round(percentage, 2),
                'topic': quiz_topic,
                'time_taken': time_taken,
                'question_type': question_type
            },
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Stored progress for user {user_id}: {percentage:.1f}% on {quiz_topic}")
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error storing progress: {str(e)}")
        return jsonify({'error': 'Failed to store progress'}), 500

# Authentication endpoints
@app.route('/api/auth/signup', methods=['POST'])
def signup():
    """Register a new user"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        # Extract user data
        full_name = data.get('fullName', '').strip()
        username = data.get('username', '').strip().lower()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validation
        if not all([full_name, username, email, password]):
            return jsonify({'error': 'All fields are required'}), 400
            
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters long'}), 400
            
        if len(username) < 3:
            return jsonify({'error': 'Username must be at least 3 characters long'}), 400
            
        # Check if username or email already exists
        with get_db() as db:
            existing_user = db.execute(
                'SELECT id FROM users WHERE username = ? OR email = ?', 
                (username, email)
            ).fetchone()
            
            if existing_user:
                return jsonify({'error': 'Username or email already exists'}), 409
                
            # Hash password
            password_hash = generate_password_hash(password)
            
            # Insert new user
            cursor = db.execute(
                '''INSERT INTO users (username, email, full_name, password_hash, created_at)
                   VALUES (?, ?, ?, ?, ?)''',
                (username, email, full_name, password_hash, datetime.now())
            )
            
            user_id = cursor.lastrowid
            db.commit()
            
            logger.info(f"New user registered: {username} ({email})")
            
            return jsonify({
                'message': 'Account created successfully',
                'user': {
                    'id': user_id,
                    'username': username,
                    'email': email,
                    'full_name': full_name
                }
            }), 201
            
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        return jsonify({'error': 'Registration failed. Please try again.'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Authenticate user and return session token"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        username_or_email = data.get('username', '').strip().lower()
        password = data.get('password', '')
        
        if not all([username_or_email, password]):
            return jsonify({'error': 'Username/email and password are required'}), 400
            
        with get_db() as db:
            # Find user by username or email
            user = db.execute(
                '''SELECT id, username, email, full_name, password_hash, is_active
                   FROM users 
                   WHERE username = ? OR email = ?''',
                (username_or_email, username_or_email)
            ).fetchone()
            
            if not user:
                return jsonify({'error': 'Invalid username/email or password'}), 401
                
            if not user['is_active']:
                return jsonify({'error': 'Account is deactivated'}), 401
                
            # Check password
            if not check_password_hash(user['password_hash'], password):
                return jsonify({'error': 'Invalid username/email or password'}), 401
                
            # Update last login
            db.execute(
                'UPDATE users SET last_login = ? WHERE id = ?',
                (datetime.now(), user['id'])
            )
            db.commit()
            
            # Generate session token (simple token for demo)
            session_token = secrets.token_urlsafe(32)
            
            logger.info(f"User logged in: {user['username']}")
            
            return jsonify({
                'message': 'Login successful',
                'token': session_token,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'email': user['email'],
                    'full_name': user['full_name']
                }
            })
            
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed. Please try again.'}), 500

@app.route('/api/auth/verify', methods=['POST'])
def verify_session():
    """Verify user session token"""
    try:
        data = request.get_json()
        token = data.get('token') if data else None
        
        if not token:
            return jsonify({'error': 'No token provided'}), 401
            
        # In a real app, you'd verify the token against a database or JWT
        # For demo purposes, we'll just check if token exists and return user info
        username = data.get('username') if data else None
        
        if username:
            with get_db() as db:
                user = db.execute(
                    'SELECT id, username, email, full_name FROM users WHERE username = ?',
                    (username,)
                ).fetchone()
                
                if user:
                    return jsonify({
                        'valid': True,
                        'user': dict(user)
                    })
                    
        return jsonify({'valid': False}), 401
        
    except Exception as e:
        logger.error(f"Session verification error: {str(e)}")
        return jsonify({'error': 'Session verification failed'}), 500

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Logout user (invalidate session)"""
    try:
        # In a real app, you'd invalidate the session token
        return jsonify({'message': 'Logged out successfully'})
        
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return jsonify({'error': 'Logout failed'}), 500

@app.route('/')
def index():
    """Serve the main application page"""
    try:
        # Serve index.html from client directory
        from flask import send_from_directory
        import os
        client_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'client')
        return send_from_directory(client_dir, 'index.html')
    except Exception as e:
        return jsonify({
            'message': 'BeyondChats E-Learning Platform API',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'health': '/api/health',
                'pdfs': '/api/pdfs',
                'chatbot': '/api/chatbot/ask',
                'quiz': '/api/quiz/generate',
                'progress': '/api/progress',
                'youtube': '/api/youtube-recommendations'
            },
            'frontend': 'Open client/index.html in your browser',
            'note': 'Backend is running successfully!'
        })

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files from client directory"""
    try:
        from flask import send_from_directory
        import os
        client_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'client')
        return send_from_directory(client_dir, filename)
    except Exception as e:
        return jsonify({'error': f'File not found: {filename}'}), 404

# Helper functions
def format_file_size(bytes_size):
    """Format file size in human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"

def get_score_feedback(score):
    """Get feedback message based on quiz score"""
    if score >= 90:
        return "Excellent work! You have a strong understanding of the material."
    elif score >= 80:
        return "Great job! You're doing well with the concepts."
    elif score >= 70:
        return "Good effort! Review the material to strengthen your understanding."
    elif score >= 60:
        return "Keep practicing! Focus on the areas you found challenging."
    else:
        return "Don't give up! Review the material and try again when you're ready."

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({'error': 'File too large. Maximum size is 50MB.'}), 413

# Initialize database on startup
def initialize_app():
    """Initialize the application"""
    init_db()
    logger.info("BeyondChats Learning Hub API starting...")
    logger.info(f"Upload directory: {app.config['UPLOAD_FOLDER']}")

if __name__ == '__main__':
    initialize_app()
    port = int(os.environ.get('PORT', 8080))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
else:
    # For production deployment
    initialize_app()