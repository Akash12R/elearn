package com.beyondchats.controller;

import java.util.List;
import java.util.Map;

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

    private final String OPENAI_API_KEY = "YOUR_OPENAI_API_KEY";

    @PostMapping("/ask")
    public Map<String, String> ask(@RequestBody Map<String, String> request) throws Exception {
        String question = request.get("question");

        RestTemplate restTemplate = new RestTemplate();
        String url = "https://api.openai.com/v1/chat/completions";

        Map<String, Object> body = Map.of(
            "model", "gpt-3.5-turbo",
            "messages", List.of(Map.of("role", "user", "content", question))
        );

        var headers = new org.springframework.http.HttpHeaders();
        headers.setBearerAuth(OPENAI_API_KEY);
        headers.set("Content-Type", "application/json");

        var entity = new org.springframework.http.HttpEntity<>(body, headers);
        var response = restTemplate.postForObject(url, entity, String.class);

        ObjectMapper mapper = new ObjectMapper();
        JsonNode root = mapper.readTree(response);
        String answer = root.path("choices").get(0).path("message").path("content").asText();

        return Map.of("answer", answer);
    }
}
