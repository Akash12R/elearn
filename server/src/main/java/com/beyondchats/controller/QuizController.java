package com.beyondchats.controller;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/quiz")
@CrossOrigin(origins = "*")
public class QuizController {

    private final Random random = new Random();

    // Sample question templates for different subjects
    private final Map<String, List<Map<String, Object>>> questionTemplates = new HashMap<String, List<Map<String, Object>>>() {{
        put("general", Arrays.asList(
            Map.of(
                "question", "Based on the document content, what is the primary focus of this material?",
                "options", Arrays.asList("Theoretical concepts", "Practical applications", "Historical overview", "Future predictions"),
                "correct", 1,
                "explanation", "Most educational documents focus on practical applications to help students apply knowledge."
            ),
            Map.of(
                "question", "What methodology is most commonly recommended in this type of document?",
                "options", Arrays.asList("Trial and error", "Systematic approach", "Random sampling", "Intuitive methods"),
                "correct", 1,
                "explanation", "Systematic approaches are typically recommended in educational materials for consistent results."
            ),
            Map.of(
                "question", "Which of the following best describes the document's approach to learning?",
                "options", Arrays.asList("Memorization-based", "Interactive and engaging", "Purely theoretical", "Test-focused"),
                "correct", 1,
                "explanation", "Modern educational materials emphasize interactive and engaging learning methods."
            ),
            Map.of(
                "question", "What is the recommended strategy for understanding complex topics in this document?",
                "options", Arrays.asList("Skip difficult parts", "Break into smaller components", "Memorize everything", "Read once quickly"),
                "correct", 1,
                "explanation", "Breaking complex topics into smaller, manageable components is a proven learning strategy."
            ),
            Map.of(
                "question", "According to best practices, how should students approach the material?",
                "options", Arrays.asList("Passively read through", "Actively engage and practice", "Only during exams", "Memorize key points"),
                "correct", 1,
                "explanation", "Active engagement and practice lead to better understanding and retention of material."
            )
        ));
        
        put("technology", Arrays.asList(
            Map.of(
                "question", "In technology documents, what is typically the most important consideration?",
                "options", Arrays.asList("Cost efficiency", "User experience", "Technical complexity", "Market trends"),
                "correct", 1,
                "explanation", "User experience is crucial in technology design and implementation."
            ),
            Map.of(
                "question", "What principle is fundamental in software development according to most guides?",
                "options", Arrays.asList("Write code fast", "Test thoroughly", "Use latest technology", "Minimize documentation"),
                "correct", 1,
                "explanation", "Thorough testing is essential for reliable software development."
            ),
            Map.of(
                "question", "Which approach is recommended for learning new technologies?",
                "options", Arrays.asList("Learn everything at once", "Focus on fundamentals first", "Jump to advanced topics", "Only read documentation"),
                "correct", 1,
                "explanation", "Building a strong foundation with fundamentals is key to mastering new technologies."
            )
        ));
        
        put("science", Arrays.asList(
            Map.of(
                "question", "What is the most important aspect of the scientific method?",
                "options", Arrays.asList("Speed of research", "Reproducibility", "Complexity of equipment", "Number of variables"),
                "correct", 1,
                "explanation", "Reproducibility ensures that scientific findings can be verified and trusted."
            ),
            Map.of(
                "question", "In scientific studies, what should always be considered?",
                "options", Arrays.asList("Personal opinions", "Control variables", "Popular beliefs", "Quick results"),
                "correct", 1,
                "explanation", "Control variables are essential for valid scientific experiments and accurate results."
            ),
            Map.of(
                "question", "How should scientific data be presented?",
                "options", Arrays.asList("With personal bias", "Objectively and clearly", "Only positive results", "In complex terms"),
                "correct", 1,
                "explanation", "Scientific data must be presented objectively and clearly for proper understanding and evaluation."
            )
        ));
    }};

    @PostMapping("/generate")
    public ResponseEntity<?> generateQuiz(@RequestBody Map<String, Object> request) {
        try {
            String pdfName = (String) request.get("pdfName");
            Integer questionCount = request.containsKey("questionCount") ? 
                Integer.parseInt(request.get("questionCount").toString()) : 10;
            String difficulty = request.containsKey("difficulty") ? 
                (String) request.get("difficulty") : "medium";
            String questionType = request.containsKey("questionType") ? 
                (String) request.get("questionType") : "multiple-choice";

            if (pdfName == null || pdfName.trim().isEmpty()) {
                return ResponseEntity.badRequest().body(createErrorResponse("PDF name is required"));
            }

            // Limit question count
            questionCount = Math.max(5, Math.min(questionCount, 25));

            List<Map<String, Object>> questions = generateQuestions(pdfName, questionCount, difficulty, questionType);

            Map<String, Object> quiz = new HashMap<>();
            quiz.put("questions", questions);
            quiz.put("metadata", Map.of(
                "pdfName", pdfName,
                "questionCount", questions.size(),
                "difficulty", difficulty,
                "questionType", questionType,
                "generated", LocalDateTime.now().toString(),
                "instructions", "Select the best answer for each question. You can review and change your answers before submitting."
            ));

            return ResponseEntity.ok(quiz);

        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(createErrorResponse("Failed to generate quiz: " + e.getMessage()));
        }
    }

    private List<Map<String, Object>> generateQuestions(String pdfName, int count, String difficulty, String questionType) {
        List<Map<String, Object>> questions = new ArrayList<>();
        
        // Determine question category based on PDF name
        String category = determineCategory(pdfName);
        List<Map<String, Object>> templateQuestions = questionTemplates.getOrDefault(category, questionTemplates.get("general"));

        // Generate questions
        for (int i = 0; i < count; i++) {
            Map<String, Object> baseQuestion = templateQuestions.get(i % templateQuestions.size());
            Map<String, Object> question = new HashMap<>(baseQuestion);
            
            // Customize question based on PDF name and difficulty
            customizeQuestion(question, pdfName, difficulty, i + 1);
            
            questions.add(question);
        }

        return questions;
    }

    private String determineCategory(String pdfName) {
        String lowerName = pdfName.toLowerCase();
        
        if (lowerName.contains("tech") || lowerName.contains("programming") || 
            lowerName.contains("software") || lowerName.contains("computer")) {
            return "technology";
        }
        
        if (lowerName.contains("science") || lowerName.contains("biology") || 
            lowerName.contains("chemistry") || lowerName.contains("physics")) {
            return "science";
        }
        
        return "general";
    }

    private void customizeQuestion(Map<String, Object> question, String pdfName, String difficulty, int questionNumber) {
        // Add document-specific context to the question
        String originalQuestion = (String) question.get("question");
        String customizedQuestion = originalQuestion.replace("this document", "\"" + pdfName + "\"")
                                                   .replace("this material", "the content in \"" + pdfName + "\"");
        
        // Adjust difficulty
        if ("hard".equals(difficulty)) {
            customizedQuestion = "Advanced: " + customizedQuestion + " Consider multiple factors in your analysis.";
        } else if ("easy".equals(difficulty)) {
            customizedQuestion = "Basic: " + customizedQuestion;
        }

        question.put("question", questionNumber + ". " + customizedQuestion);
        
        // Add some variation to explanations
        String explanation = (String) question.get("explanation");
        question.put("explanation", explanation + " This applies to the concepts discussed in " + pdfName + ".");
    }

    private Map<String, Object> createErrorResponse(String message) {
        Map<String, Object> response = new HashMap<>();
        response.put("success", false);
        response.put("error", message);
        response.put("timestamp", LocalDateTime.now().toString());
        return response;
    }
}
