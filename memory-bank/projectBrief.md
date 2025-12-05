# Project Brief: AdultingOS V2

## Purpose
A fresh implementation of the AdultingOS platform, designed to assist young adults with life administrative tasks, benefits discovery, and financial planning via an AI-enhanced interface.

## Goals
- **Robust Backend**: Django REST Framework (DRF) for core business logic, user management, and data persistence (PostgreSQL).
- **AI Integration**: Dedicated FastAPI microservice for the "Conversational Guidance Navigator" and "Document Intelligence Hub".
- **Cross-Platform Frontend**: React Native (Mobile First) and/or React (Web) - focusing on a "Steel Thread" integration first.
- **DevEx**: Fully containerized environment using Docker Compose for easy local development.

## Strategy (Restart)
This project is a reboot of the original `adulting-os-dockerized`. The goal is to implement the features cleanly, following the "Project Workflow and Implementation Plan" starting from Phase 1 (Foundation).

## Core Features (Planned)
1. **User Identity**: Secure auth (Register/Login/Profile).
2. **Document Hub**: OCR/NER pipeline for processing user documents (W-2, etc.).
3. **Benefits Forecaster**: Rules/ML engine to predict eligibility.
4. **Assistant**: Chatbot for guidance.
