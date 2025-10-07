package com.beyondchats.controller;

import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/progress")
@CrossOrigin(origins = "*")
public class ProgressController {

    private Map<String, Integer> userProgress = new HashMap<>();

    @PostMapping("/update")
    public String updateProgress(@RequestBody Map<String, String> req) {
        String user = req.get("user");
        int score = Integer.parseInt(req.get("score"));
        userProgress.put(user, score);
        return "Progress updated!";
    }

    @GetMapping("/{user}")
    public int getProgress(@PathVariable String user) {
        return userProgress.getOrDefault(user, 0);
    }
}
