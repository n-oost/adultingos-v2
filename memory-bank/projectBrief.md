# Project Brief: AdultingOS V2

## Purpose
A fresh implementation of the AdultingOS platform, currently focused on an **AI-driven document assistant**. This tool simplifies government forms through automated completion, plain language explanations, and OCR document analysis.

## Goals
- **Robust Backend**: Django REST Framework (DRF) for core business logic and data persistence.
- **AI Integration**: FastAPI microservice for OCR, document analysis, and plain language generation.
- **Modern Frontend**: React (Vite) for a responsive, guided user experience.
- **DevEx**: Fully containerized environment using Docker Compose.

## Core Features (Current Focus)
1.  **Automated Form Completion**: Wizard-style workflows that map to official PDF forms.
2.  **Plain Language Explanations**: AI-driven simplification of complex terms and instructions.
3.  **Document Upload & OCR**: Uploading documents (IDs, etc.) to auto-fill form data.
4.  **Real-time Validation**: Immediate feedback to ensure data accuracy.

## Strategy
This project is a reboot of the original `adulting-os-dockerized`. The immediate priority is the **AI Document Assistant** workflow, ensuring users can easily navigate, understand, and complete complex government documentation.