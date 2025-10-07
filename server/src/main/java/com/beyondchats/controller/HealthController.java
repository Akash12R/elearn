package com.beyondchats.controller;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "*")
public class HealthController {

    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> health() {
        Map<String, Object> response = new HashMap<>();
        response.put("status", "UP");
        response.put("message", "BeyondChats Learning Hub API is running");
        response.put("timestamp", LocalDateTime.now().toString());
        response.put("version", "2.0.0");
        response.put("services", Map.of(
            "pdf_upload", "available",
            "quiz_generation", "available", 
            "chatbot", "available",
            "file_serving", "available"
        ));
        
        return ResponseEntity.ok(response);
    }
    
    @GetMapping("/info")
    public ResponseEntity<Map<String, Object>> info() {
        Map<String, Object> response = new HashMap<>();
        response.put("application", "BeyondChats Learning Hub");
        response.put("description", "AI-powered study companion with PDF analysis, quiz generation, and chatbot assistance");
        response.put("version", "2.0.0");
        response.put("endpoints", Map.of(
            "health", "/api/health",
            "pdfs", "/api/pdfs",
            "quiz", "/api/quiz/generate",
            "chatbot", "/api/chatbot/ask",
            "progress", "/api/progress"
        ));
        
        return ResponseEntity.ok(response);
    }
}