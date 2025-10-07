package com.beyondchats.controller;

import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

@RestController
@RequestMapping("/api/chatbot")
@CrossOrigin(origins = "*")
public class ChatbotController {

    // Note: Replace with your actual OpenAI API key
    private final String OPENAI_API_KEY = "YOUR_OPENAI_API_KEY_HERE";
    
    // Enhanced educational responses for common study topics
    private final Map<String, List<String>> educationalResponses = new HashMap<String, List<String>>() {{
        put("math", Arrays.asList(
            "Mathematics is all about patterns and logical thinking! Break complex problems into smaller steps. What specific math topic would you like help with?",
            "Great question about math! Remember: practice makes perfect. Try solving similar problems and look for patterns. What's challenging you?",
            "Math can be tricky, but every problem has a solution! Let's approach this systematically. What concept are you working on?"
        ));
        
        put("science", Arrays.asList(
            "Science is fascinating! It's all about understanding how the world works. What scientific concept would you like to explore?",
            "Science questions are awesome! Remember to think about cause and effect. What specific area of science interests you?",
            "Great scientific curiosity! Let's explore this together. What phenomenon or concept would you like to understand better?"
        ));
        
        put("history", Arrays.asList(
            "History helps us understand the present! Every event has context and consequences. What historical topic interests you?",
            "Historical knowledge is valuable for understanding patterns in human behavior. What period or event would you like to discuss?",
            "History is full of interesting stories and lessons! What would you like to learn about from the past?"
        ));
        
        put("literature", Arrays.asList(
            "Literature opens windows to different worlds and perspectives! What text or author are you studying?",
            "Reading literature develops critical thinking and empathy. What literary work would you like to discuss?",
            "Great choice exploring literature! Stories teach us about human nature. What are you reading?"
        ));
        
        put("programming", Arrays.asList(
            "Programming is like solving puzzles with logic! Start with understanding the problem, then break it into steps. What are you building?",
            "Coding is creative problem-solving! Remember: every expert was once a beginner. What programming concept needs clarification?",
            "Programming teaches logical thinking and persistence! What coding challenge are you working on?"
        ));
    }};

    @PostMapping("/ask")
    public Map<String, String> ask(@RequestBody Map<String, String> request) throws Exception {
        String question = request.get("question");
        
        if (question == null || question.trim().isEmpty()) {
            return Map.of("answer", "I'd be happy to help! Please ask me a specific question about your studies.");
        }
        
        // Try to get AI response first
        try {
            if (!OPENAI_API_KEY.equals("YOUR_OPENAI_API_KEY_HERE") && !OPENAI_API_KEY.isEmpty()) {
                String aiResponse = getOpenAIResponse(question);
                if (aiResponse != null && !aiResponse.isEmpty()) {
                    return Map.of("answer", aiResponse);
                }
            }
        } catch (Exception e) {
            System.out.println("OpenAI API call failed, using fallback response: " + e.getMessage());
        }
        
        // Fallback to intelligent educational responses
        String response = generateEducationalResponse(question);
        return Map.of("answer", response);
    }
    
    private String getOpenAIResponse(String question) throws Exception {
        RestTemplate restTemplate = new RestTemplate();
        String url = "https://api.openai.com/v1/chat/completions";

        Map<String, Object> body = Map.of(
            "model", "gpt-3.5-turbo",
            "messages", List.of(
                Map.of("role", "system", "content", "You are an helpful AI tutor for students. Provide clear, educational explanations and encourage learning."),
                Map.of("role", "user", "content", question)
            ),
            "max_tokens", 500,
            "temperature", 0.7
        );

        var headers = new org.springframework.http.HttpHeaders();
        headers.setBearerAuth(OPENAI_API_KEY);
        headers.set("Content-Type", "application/json");

        var entity = new org.springframework.http.HttpEntity<>(body, headers);
        var response = restTemplate.postForObject(url, entity, String.class);

        ObjectMapper mapper = new ObjectMapper();
        JsonNode root = mapper.readTree(response);
        return root.path("choices").get(0).path("message").path("content").asText();
    }
    
    private String generateEducationalResponse(String question) {
        String lowerQuestion = question.toLowerCase();
        Random random = new Random();
        
        // Check for subject keywords and respond accordingly
        for (Map.Entry<String, List<String>> entry : educationalResponses.entrySet()) {
            if (lowerQuestion.contains(entry.getKey())) {
                List<String> responses = entry.getValue();
                return responses.get(random.nextInt(responses.size()));
            }
        }
        
        // Check for specific study-related keywords
        if (lowerQuestion.contains("help") || lowerQuestion.contains("explain")) {
            return "I'd be happy to help explain concepts! Could you be more specific about what topic you'd like me to explain? For example, are you working on math, science, history, literature, or programming?";
        }
        
        if (lowerQuestion.contains("study") || lowerQuestion.contains("learn")) {
            return "Great that you're focused on studying! Here are some effective study strategies:\n\n• Break material into smaller chunks\n• Use active recall by testing yourself\n• Create connections between concepts\n• Practice regularly rather than cramming\n\nWhat subject are you studying?";
        }
        
        if (lowerQuestion.contains("quiz") || lowerQuestion.contains("test") || lowerQuestion.contains("exam")) {
            return "Preparing for assessments is smart! Here are some tips:\n\n• Review your notes regularly\n• Create practice questions\n• Form study groups\n• Get enough sleep before exams\n• Manage test anxiety with breathing exercises\n\nWhat subject is your upcoming test on?";
        }
        
        if (lowerQuestion.contains("homework") || lowerQuestion.contains("assignment")) {
            return "Homework is great practice for reinforcing learning! Here's how to approach it effectively:\n\n• Start early to avoid rushing\n• Break large assignments into smaller tasks\n• Ask questions if you're stuck\n• Double-check your work\n\nWhat assignment are you working on?";
        }
        
        // Default educational response
        String[] generalResponses = {
            "That's an interesting question! I'm here to help with your studies. Could you provide more context about what you're learning?",
            "I'd love to help you learn! Could you tell me more about the specific topic or subject you're working on?",
            "Great question! Learning is a journey of curiosity. What subject or concept would you like to explore together?",
            "I'm your AI study assistant! I can help with explanations, study strategies, and answering questions. What would you like to work on?",
            "Education is empowering! Whether it's math, science, history, literature, or any other subject, I'm here to help. What's on your mind?"
        };
        
        return generalResponses[random.nextInt(generalResponses.length)];
    }
}
