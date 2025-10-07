package com.beyondchats.controller;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDateTime;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/pdfs")
@CrossOrigin(origins = "*")
public class PdfController {

    private final String UPLOAD_DIR = "uploads/pdfs/";
    private final String STATIC_DIR = "src/main/resources/static/pdfs/";
    private final long MAX_FILE_SIZE = 50 * 1024 * 1024; // 50MB

    @PostMapping("/upload")
    public ResponseEntity<?> uploadPdf(@RequestParam("file") MultipartFile file) {
        try {
            // Validation
            if (file.isEmpty()) {
                return ResponseEntity.badRequest().body(createErrorResponse("Please select a file to upload"));
            }

            if (!"application/pdf".equals(file.getContentType())) {
                return ResponseEntity.badRequest().body(createErrorResponse("Only PDF files are allowed"));
            }

            if (file.getSize() > MAX_FILE_SIZE) {
                return ResponseEntity.badRequest().body(createErrorResponse("File size must be less than 50MB"));
            }

            String originalFilename = file.getOriginalFilename();
            if (originalFilename == null || originalFilename.trim().isEmpty()) {
                return ResponseEntity.badRequest().body(createErrorResponse("Invalid filename"));
            }

            // Ensure directories exist
            File uploadDir = new File(UPLOAD_DIR);
            if (!uploadDir.exists()) {
                uploadDir.mkdirs();
            }

            File staticDir = new File(STATIC_DIR);
            if (!staticDir.exists()) {
                staticDir.mkdirs();
            }

            // Save to both directories
            String sanitizedFilename = sanitizeFilename(originalFilename);
            
            // Save to uploads directory
            Path uploadPath = Paths.get(UPLOAD_DIR + sanitizedFilename);
            Files.write(uploadPath, file.getBytes());
            
            // Save to static directory for serving
            Path staticPath = Paths.get(STATIC_DIR + sanitizedFilename);
            Files.write(staticPath, file.getBytes());

            Map<String, Object> response = new HashMap<>();
            response.put("message", "PDF uploaded successfully");
            response.put("filename", sanitizedFilename);
            response.put("size", file.getSize());
            response.put("uploadTime", LocalDateTime.now().toString());
            response.put("success", true);

            return ResponseEntity.ok(response);

        } catch (IOException e) {
            e.printStackTrace();
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(createErrorResponse("Failed to upload file: " + e.getMessage()));
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(createErrorResponse("Unexpected error occurred"));
        }
    }

    @GetMapping
    public ResponseEntity<List<Map<String, Object>>> getPdfs() {
        try {
            File dir = new File(STATIC_DIR);
            if (!dir.exists()) {
                return ResponseEntity.ok(List.of());
            }

            List<Map<String, Object>> pdfList = Arrays.stream(dir.listFiles())
                    .filter(f -> f.getName().toLowerCase().endsWith(".pdf"))
                    .map(file -> {
                        Map<String, Object> fileInfo = new HashMap<>();
                        fileInfo.put("name", file.getName());
                        fileInfo.put("size", file.length());
                        fileInfo.put("lastModified", file.lastModified());
                        return fileInfo;
                    })
                    .collect(Collectors.toList());

            return ResponseEntity.ok(pdfList);

        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(List.of());
        }
    }

    // Alternative endpoint for simple list (backward compatibility)
    @GetMapping("/names")
    public ResponseEntity<List<String>> getPdfNames() {
        try {
            File dir = new File(STATIC_DIR);
            if (!dir.exists()) {
                return ResponseEntity.ok(List.of());
            }

            List<String> pdfNames = Arrays.stream(dir.listFiles())
                    .filter(f -> f.getName().toLowerCase().endsWith(".pdf"))
                    .map(File::getName)
                    .collect(Collectors.toList());

            return ResponseEntity.ok(pdfNames);

        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(List.of());
        }
    }

    private String sanitizeFilename(String filename) {
        // Remove potentially dangerous characters and keep it simple
        String sanitized = filename.replaceAll("[^a-zA-Z0-9._-]", "_");
        
        // Ensure it ends with .pdf
        if (!sanitized.toLowerCase().endsWith(".pdf")) {
            sanitized += ".pdf";
        }
        
        // Limit length
        if (sanitized.length() > 100) {
            String extension = ".pdf";
            String nameWithoutExt = sanitized.substring(0, sanitized.lastIndexOf("."));
            sanitized = nameWithoutExt.substring(0, 100 - extension.length()) + extension;
        }
        
        return sanitized;
    }

    private Map<String, Object> createErrorResponse(String message) {
        Map<String, Object> response = new HashMap<>();
        response.put("success", false);
        response.put("error", message);
        response.put("timestamp", LocalDateTime.now().toString());
        return response;
    }
}
