# NexusAgent – Real-Time AI-Driven IT Support Automation Platform

NexusAgent connects WhatsApp and Email channels to an AI backend that automatically analyzes issues, validates output using strict guardrails, and creates IT support tickets in real-time.

## Features
- **Multi-Channel Ingestion**: Real-time webhooks for WhatsApp (Twilio) and Email.
- **Agentic AI Extraction**: Uses Gemini 1.5 Pro to extract category, urgency, and sentiment.
- **Strict Guardrails**: JSON schema validation and AI-driven relevance checks.
- **Admin Dashboard**: Premium React dashboard with live polling for new tickets.
- **Instant Acknowledgment**: Automatic replies sent back to users.

## Tech Stack
- **Backend**: FastAPI, SQLModel (SQLite), Google Gemini API.
- **Frontend**: Vite, React, Tailwind CSS, Lucide Icons.

## Setup Instructions

### 1. Backend Setup
1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create and active a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables:
   - Copy `.env.example` to `.env`.
   - Add your `GEMINI_API_KEY`.
5. Run the server:
   ```bash
   python main.py
   ```

### 2. Frontend Setup
1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

## Live Demo (Hackathon Flow)
1. Ensure the Backend and Frontend are running.
2. Simulate a WhatsApp message using the provided test script:
   ```bash
   python test_webhook.py "My internet is very slow in the conference room"
   ```
3. Open the Dashboard (`http://localhost:5173`).
4. Watch the ticket appear live!
5. Check the "Guardrail & Activity" panel to see the AI processing logs.

## Real Integration Steps
- **WhatsApp**: Use Twilio Sandbox. Set the Sandbox Webhook URL to your public URL (e.g., via ngrok) pointing to `/webhooks/whatsapp`.
- **Email**: Set your email service provider's webhook to point to `/webhooks/email`.
# NexusAgent
