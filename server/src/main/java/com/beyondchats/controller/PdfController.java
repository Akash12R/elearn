package com.beyondchats.controller;

import java.io.File;
import java.io.IOException;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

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

    private final String UPLOAD_DIR = "src/main/resources/static/pdfs/";

    @PostMapping("/upload")
    public String uploadPdf(@RequestParam("file") MultipartFile file) throws IOException {
        if (!file.getContentType().equals("application/pdf")) return "Only PDF files allowed!";
        File dir = new File(UPLOAD_DIR);
        if (!dir.exists()) dir.mkdirs();
        file.transferTo(new File(UPLOAD_DIR + file.getOriginalFilename()));
        return "PDF uploaded successfully!";
    }

    @GetMapping
    public List<String> getPdfs() {
        File dir = new File(UPLOAD_DIR);
        if (!dir.exists()) return List.of();
        return Arrays.stream(dir.listFiles())
                     .filter(f -> f.getName().endsWith(".pdf"))
                     .map(File::getName)
                     .collect(Collectors.toList());
    }
}
