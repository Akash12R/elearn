package com.beyondchats.controller;

import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/quiz")
@CrossOrigin(origins = "*")
public class QuizController {

    @PostMapping("/generate")
    public Map<String, Object> generateQuiz(@RequestBody Map<String, String> request) {
        String pdfName = request.get("pdfName");

        // Mock quiz generation (replace later with real PDF parsing)
        return Map.of(
            "pdf", pdfName,
            "questions", List.of(
                Map.of("q", "What is AI?", "options", List.of("Option A", "Option B", "Option C"), "answer", "Option A"),
                Map.of("q", "Define ML.", "options", List.of("A", "B", "C"), "answer", "A")
            )
        );
    }
}
