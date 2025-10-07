package com.beyondchats.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/progress")
@CrossOrigin(origins = "*")
public class ProgressController {

    // In-memory storage for demo purposes (use database in production)
    private Map<String, Map<String, Object>> userProgress = new HashMap<>();
    private List<Map<String, Object>> quizResults = new ArrayList<>();
    private List<Map<String, Object>> studySessions = new ArrayList<>();

    @PostMapping("/quiz")
    public ResponseEntity<Map<String, Object>> recordQuizResult(@RequestBody Map<String, Object> request) {
        try {
            String userId = (String) request.getOrDefault("userId", "anonymous");
            String pdfName = (String) request.get("pdfName");
            Integer score = Integer.parseInt(request.get("score").toString());
            Integer correct = Integer.parseInt(request.get("correct").toString());
            Integer total = Integer.parseInt(request.get("total").toString());
            Integer timeTaken = Integer.parseInt(request.get("timeTaken").toString());

            Map<String, Object> result = new HashMap<>();
            result.put("userId", userId);
            result.put("pdfName", pdfName);
            result.put("score", score);
            result.put("correct", correct);
            result.put("total", total);
            result.put("timeTaken", timeTaken);
            result.put("timestamp", LocalDateTime.now().toString());
            result.put("id", UUID.randomUUID().toString());

            quizResults.add(result);
            updateUserProgress(userId, "quiz", result);

            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("message", "Quiz result recorded successfully");
            response.put("resultId", result.get("id"));

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of(
                "success", false,
                "error", "Failed to record quiz result: " + e.getMessage()
            ));
        }
    }

    @PostMapping("/study-session")
    public ResponseEntity<Map<String, Object>> recordStudySession(@RequestBody Map<String, Object> request) {
        try {
            String userId = (String) request.getOrDefault("userId", "anonymous");
            String activity = (String) request.get("activity"); // "pdf_view", "quiz_take", "chat_session"
            String resourceName = (String) request.get("resourceName");
            Integer duration = Integer.parseInt(request.getOrDefault("duration", 0).toString());

            Map<String, Object> session = new HashMap<>();
            session.put("userId", userId);
            session.put("activity", activity);
            session.put("resourceName", resourceName);
            session.put("duration", duration);
            session.put("timestamp", LocalDateTime.now().toString());
            session.put("id", UUID.randomUUID().toString());

            studySessions.add(session);
            updateUserProgress(userId, "study_time", session);

            return ResponseEntity.ok(Map.of(
                "success", true,
                "message", "Study session recorded",
                "sessionId", session.get("id")
            ));

        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of(
                "success", false,
                "error", "Failed to record study session: " + e.getMessage()
            ));
        }
    }

    @GetMapping("/{userId}")
    public ResponseEntity<Map<String, Object>> getUserProgress(@PathVariable String userId) {
        try {
            Map<String, Object> progress = userProgress.getOrDefault(userId, createDefaultProgress(userId));
            
            // Get recent quiz results
            List<Map<String, Object>> recentQuizzes = quizResults.stream()
                .filter(quiz -> userId.equals(quiz.get("userId")))
                .sorted((a, b) -> ((String)b.get("timestamp")).compareTo((String)a.get("timestamp")))
                .limit(10)
                .collect(Collectors.toList());

            // Get recent study sessions
            List<Map<String, Object>> recentSessions = studySessions.stream()
                .filter(session -> userId.equals(session.get("userId")))
                .sorted((a, b) -> ((String)b.get("timestamp")).compareTo((String)a.get("timestamp")))
                .limit(20)
                .collect(Collectors.toList());

            // Calculate statistics
            Map<String, Object> stats = calculateStats(userId);

            Map<String, Object> response = new HashMap<>();
            response.put("progress", progress);
            response.put("recentQuizzes", recentQuizzes);
            response.put("recentSessions", recentSessions);
            response.put("statistics", stats);

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of(
                "success", false,
                "error", "Failed to get user progress: " + e.getMessage()
            ));
        }
    }

    @GetMapping("/stats/{userId}")
    public ResponseEntity<Map<String, Object>> getUserStats(@PathVariable String userId) {
        Map<String, Object> stats = calculateStats(userId);
        return ResponseEntity.ok(stats);
    }

    @GetMapping("/leaderboard")
    public ResponseEntity<List<Map<String, Object>>> getLeaderboard() {
        List<Map<String, Object>> leaderboard = userProgress.entrySet().stream()
            .map(entry -> {
                Map<String, Object> user = new HashMap<>();
                user.put("userId", entry.getKey());
                user.put("averageScore", entry.getValue().getOrDefault("averageScore", 0));
                user.put("totalQuizzes", entry.getValue().getOrDefault("totalQuizzes", 0));
                user.put("totalStudyTime", entry.getValue().getOrDefault("totalStudyTime", 0));
                return user;
            })
            .sorted((a, b) -> {
                Double scoreA = ((Number) a.getOrDefault("averageScore", 0)).doubleValue();
                Double scoreB = ((Number) b.getOrDefault("averageScore", 0)).doubleValue();
                return scoreB.compareTo(scoreA);
            })
            .limit(10)
            .collect(Collectors.toList());

        return ResponseEntity.ok(leaderboard);
    }

    private void updateUserProgress(String userId, String type, Map<String, Object> data) {
        Map<String, Object> progress = userProgress.getOrDefault(userId, createDefaultProgress(userId));

        if ("quiz".equals(type)) {
            int totalQuizzes = (Integer) progress.getOrDefault("totalQuizzes", 0) + 1;
            double currentAverage = ((Number) progress.getOrDefault("averageScore", 0.0)).doubleValue();
            int newScore = (Integer) data.get("score");
            double newAverage = ((currentAverage * (totalQuizzes - 1)) + newScore) / totalQuizzes;

            progress.put("totalQuizzes", totalQuizzes);
            progress.put("averageScore", Math.round(newAverage * 100.0) / 100.0);
            progress.put("lastQuizScore", newScore);
            progress.put("lastActivity", LocalDateTime.now().toString());

            // Update best score
            int bestScore = (Integer) progress.getOrDefault("bestScore", 0);
            if (newScore > bestScore) {
                progress.put("bestScore", newScore);
            }
        }

        if ("study_time".equals(type)) {
            int duration = (Integer) data.getOrDefault("duration", 0);
            int totalStudyTime = (Integer) progress.getOrDefault("totalStudyTime", 0) + duration;
            progress.put("totalStudyTime", totalStudyTime);
            progress.put("lastActivity", LocalDateTime.now().toString());
        }

        userProgress.put(userId, progress);
    }

    private Map<String, Object> createDefaultProgress(String userId) {
        Map<String, Object> progress = new HashMap<>();
        progress.put("userId", userId);
        progress.put("totalQuizzes", 0);
        progress.put("averageScore", 0.0);
        progress.put("bestScore", 0);
        progress.put("totalStudyTime", 0);
        progress.put("lastActivity", LocalDateTime.now().toString());
        progress.put("joinDate", LocalDateTime.now().toString());
        return progress;
    }

    private Map<String, Object> calculateStats(String userId) {
        List<Map<String, Object>> userQuizzes = quizResults.stream()
            .filter(quiz -> userId.equals(quiz.get("userId")))
            .collect(Collectors.toList());

        List<Map<String, Object>> userSessions = studySessions.stream()
            .filter(session -> userId.equals(session.get("userId")))
            .collect(Collectors.toList());

        Map<String, Object> stats = new HashMap<>();
        
        // Quiz statistics
        if (!userQuizzes.isEmpty()) {
            double avgScore = userQuizzes.stream()
                .mapToInt(quiz -> (Integer) quiz.get("score"))
                .average()
                .orElse(0.0);
            
            int maxScore = userQuizzes.stream()
                .mapToInt(quiz -> (Integer) quiz.get("score"))
                .max()
                .orElse(0);
            
            stats.put("averageScore", Math.round(avgScore * 100.0) / 100.0);
            stats.put("maxScore", maxScore);
            stats.put("totalQuizzes", userQuizzes.size());
            
            // Performance trend (last 5 quizzes vs previous 5)
            if (userQuizzes.size() >= 10) {
                List<Map<String, Object>> sorted = userQuizzes.stream()
                    .sorted((a, b) -> ((String)a.get("timestamp")).compareTo((String)b.get("timestamp")))
                    .collect(Collectors.toList());
                
                double recentAvg = sorted.stream()
                    .skip(Math.max(0, sorted.size() - 5))
                    .mapToInt(quiz -> (Integer) quiz.get("score"))
                    .average()
                    .orElse(0.0);
                
                double previousAvg = sorted.stream()
                    .limit(Math.max(0, sorted.size() - 5))
                    .skip(Math.max(0, sorted.size() - 10))
                    .mapToInt(quiz -> (Integer) quiz.get("score"))
                    .average()
                    .orElse(0.0);
                
                stats.put("performanceTrend", recentAvg > previousAvg ? "improving" : 
                         recentAvg < previousAvg ? "declining" : "stable");
                stats.put("trendValue", Math.round((recentAvg - previousAvg) * 100.0) / 100.0);
            }
        } else {
            stats.put("averageScore", 0.0);
            stats.put("maxScore", 0);
            stats.put("totalQuizzes", 0);
        }
        
        // Study time statistics
        int totalMinutes = userSessions.stream()
            .mapToInt(session -> (Integer) session.getOrDefault("duration", 0))
            .sum();
        
        stats.put("totalStudyTime", totalMinutes);
        stats.put("totalStudyHours", Math.round((totalMinutes / 60.0) * 100.0) / 100.0);
        stats.put("totalSessions", userSessions.size());
        
        if (!userSessions.isEmpty()) {
            double avgSessionLength = userSessions.stream()
                .mapToInt(session -> (Integer) session.getOrDefault("duration", 0))
                .average()
                .orElse(0.0);
            stats.put("averageSessionLength", Math.round(avgSessionLength * 100.0) / 100.0);
        }

        return stats;
    }
}
