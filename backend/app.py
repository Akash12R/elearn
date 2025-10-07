from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import os
import json
import uuid
import logging
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
import PyPDF2
import io
import requests
from pathlib import Path
import sqlite3
from contextlib import contextmanager
import hashlib
from config import config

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

# AI Service Configuration
class AIService:
    """Simple AI service that provides educational responses"""
    
    @staticmethod
    def ask_question(question, context=None):
        """Generate an educational response to a question"""
        # This is a simple rule-based response system
        # In a real application, you would integrate with OpenAI, Hugging Face, or other AI services
        
        question_lower = question.lower()
        
        # Educational topics responses
        if any(word in question_lower for word in ['photosynthesis', 'plant', 'chlorophyll']):
            return {
                "answer": """Photosynthesis is the process by which plants convert light energy into chemical energy. Here's how it works:

**The Process:**
1. **Light Absorption**: Chlorophyll in leaves captures sunlight
2. **Water Uptake**: Roots absorb water from the soil
3. **Carbon Dioxide**: Plants take in CO2 through stomata
4. **Chemical Reaction**: 6CO2 + 6H2O + light energy → C6H12O6 + 6O2
5. **Energy Storage**: Glucose is produced and oxygen is released

**Key Components:**
- Chloroplasts: Where photosynthesis occurs
- Chlorophyll: Green pigment that captures light
- Stomata: Pores that allow gas exchange

**Importance:**
- Produces oxygen for all life on Earth
- Forms the base of food chains
- Removes CO2 from atmosphere

Would you like me to explain any specific part in more detail?"""
            }
        
        elif any(word in question_lower for word in ['calculus', 'derivative', 'integral']):
            return {
                "answer": """Calculus is a branch of mathematics that deals with rates of change and accumulation. Here are the key concepts:

**Differential Calculus (Derivatives):**
- Measures instantaneous rate of change
- Slope of tangent line at a point
- Used for optimization problems
- Basic rules: Power rule, Product rule, Chain rule

**Integral Calculus:**
- Measures accumulation and area under curves
- Reverse process of differentiation
- Definite integrals: ∫[a to b] f(x)dx
- Applications: Area, volume, physics problems

**Fundamental Theorem of Calculus:**
Links derivatives and integrals: d/dx ∫[a to x] f(t)dt = f(x)

**Common Applications:**
- Physics: Motion, forces, energy
- Economics: Marginal analysis
- Engineering: Optimization
- Biology: Population models

What specific calculus topic would you like me to explain further?"""
            }
        
        elif any(word in question_lower for word in ['physics', 'force', 'motion', 'newton']):
            return {
                "answer": """Physics is the study of matter, energy, and their interactions. Here are fundamental concepts:

**Newton's Laws of Motion:**
1. **First Law (Inertia)**: Objects at rest stay at rest, moving objects stay moving unless acted upon by force
2. **Second Law**: F = ma (Force equals mass times acceleration)
3. **Third Law**: For every action, there's an equal and opposite reaction

**Key Physics Concepts:**
- **Energy**: Ability to do work (Kinetic + Potential)
- **Momentum**: p = mv (mass × velocity)
- **Work**: W = F × d (Force × distance)
- **Power**: Rate of doing work (P = W/t)

**Conservation Laws:**
- Energy cannot be created or destroyed
- Momentum is conserved in closed systems
- Mass-energy equivalence: E = mc²

**Applications:**
- Engineering design
- Space exploration  
- Electronics and technology
- Medical imaging

Which physics topic interests you most? I can provide more specific explanations!"""
            }
        
        elif any(word in question_lower for word in ['chemistry', 'atom', 'molecule', 'reaction']):
            return {
                "answer": """Chemistry is the science of matter and its transformations. Here are core concepts:

**Atomic Structure:**
- Protons: Positive charge, in nucleus
- Neutrons: No charge, in nucleus  
- Electrons: Negative charge, orbit nucleus
- Atomic number = number of protons

**Chemical Bonding:**
- **Ionic**: Transfer of electrons (metal + nonmetal)
- **Covalent**: Sharing of electrons (nonmetals)
- **Metallic**: Sea of delocalized electrons

**Chemical Reactions:**
- Reactants → Products
- Conservation of mass and energy
- Types: Synthesis, decomposition, single/double replacement

**Periodic Table:**
- Elements organized by atomic number
- Groups: Similar chemical properties
- Periods: Same number of electron shells

**States of Matter:**
- Solid: Fixed shape and volume
- Liquid: Fixed volume, variable shape
- Gas: Variable shape and volume
- Plasma: Ionized gas

What chemistry topic would you like to explore further?"""
            }
        
        else:
            # Generic educational response
            return {
                "answer": f"""I'd be happy to help you learn about "{question}"! 

**Study Approach:**
1. **Break it down**: Divide complex topics into smaller parts
2. **Active recall**: Test yourself regularly
3. **Connect concepts**: Link new information to what you know
4. **Practice problems**: Apply knowledge through exercises
5. **Teach others**: Explain concepts to reinforce learning

**Learning Tips:**
- Use multiple sources and perspectives
- Create visual aids like diagrams or mind maps
- Form study groups for discussion
- Take regular breaks to avoid fatigue
- Review material at spaced intervals

**Research Suggestions:**
- Look up reliable educational sources
- Check textbooks and academic papers
- Watch educational videos
- Use interactive learning tools

Would you like me to help you break down this topic into smaller, manageable parts? Or do you have a specific aspect you'd like to focus on?"""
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
        response = AIService.ask_question(question)
        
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
        quiz_data = AIService.generate_quiz(text_content, difficulty, question_count)
        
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
if __name__ == '__main__':
    init_db()
    logger.info("BeyondChats Learning Hub API starting...")
    logger.info(f"Upload directory: {app.config['UPLOAD_FOLDER']}")
    app.run(host='0.0.0.0', port=8080, debug=True)