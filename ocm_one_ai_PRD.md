# Product Requirements Document (PRD): OCM AI Co-Pilot

**Version:** 1.0  
**Date:** August 14, 2025  
**Author:** Kim, Lead Architect  
**Status:** In Review

## 1. Vision & Executive Summary

The OCM AI Co-Pilot is a standalone, intelligent workspace designed to serve as the central AI brain for the entire OCM ecosystem. Its mission is to **automate complex, repetitive analytical tasks** while ensuring **100% data integrity** through a mandatory human-in-the-loop workflow.

Instead of a simple chatbot, the Co-Pilot is an **interactive partner** for our users. It will analyze complex financial documents, propose actions, learn from user corrections, and ultimately serve as a powerful force multiplier, dramatically increasing the speed and accuracy of our core business processes.

This document outlines the initial implementation, focusing on the "AI-Assisted Cell Marking" feature for Stage 1 of the OCM One v2 project, while establishing the foundational architecture for all future AI capabilities.

## 2. The Problem: The Manual Bottleneck

Our financial workflows, such as the month-end rollforward process, involve highly repetitive, detail-oriented tasks. Manually creating and verifying processing templates for 17+ unique Excel worksheet structures is time-consuming, prone to human error, and does not scale. A single mistake in this preparatory stage can lead to significant data integrity issues downstream. We need a system that can automate the analytical "heavy lifting" without sacrificing the precision required for financial data.

## 3. The Solution: A Human-Supervised AI Workspace

The OCM AI Co-Pilot will solve this by introducing a two-stage workflow:

1.  **AI-Powered Analysis:** The Co-Pilot will use local, privacy-preserving Large Language Models (LLMs) to analyze raw Excel files with the understanding of an expert accountant. It will propose a set of actions, such as marking specific cells for data entry, date updates, or reference.
2.  **Mandatory Human Verification:** The AI's proposal is presented in a dedicated "Review Workspace." A human user—the ultimate authority—reviews, modifies, and gives final approval to the AI's work. **No AI-generated action is finalized without explicit human consent.**

This combination leverages the speed and scale of AI with the contextual knowledge and accountability of our human experts.

## 4. Key Features & User Flow (Milestone 0 -> 3)

### 4.1. Feature: AI-Assisted Cell Marking for Rollforward Templates

This is the flagship feature for the initial release.

*   **User Story:** "As a Financial Analyst, I want to upload a clean month-end Excel report and have the AI automatically mark all the necessary cells for the next month's rollforward, so that I can simply review and approve the markings instead of finding them all manually."

*   **User Flow:**
    1.  The user initiates the "AI Mark File" task from the Co-Pilot UI, specifying a source Excel file.
    2.  The Co-Pilot's backend orchestrates the AI analysis using a local LLM. The AI does not modify the original file.
    3.  A new, marked version of the Excel file is created and appears as a "Review Task" in the user's queue.
    4.  The user opens the review interface, examines the AI's markings, and makes any necessary corrections (e.g., manually un-coloring a cell the AI marked incorrectly).
    5.  The user clicks "Approve". The now-perfectly-marked file is finalized and becomes the input for the next stage: deterministic template generation.

### 4.2. Feature: The AI Learning Loop

The Co-Pilot is designed to improve over time.

*   **User Story:** "As an AI Supervisor, I want the system to learn from my corrections, so that the AI makes fewer mistakes in the future and the review process becomes faster."

*   **Mechanism:**
    1.  When a user submits a corrected file, the Co-Pilot backend automatically performs a "diff" between the AI's proposal and the human's final version.
    2.  Each correction is translated into a "memory" (e.g., "In the 'PBT' worksheet, cell G15 should not be marked for data entry because it is a sub-total.").
    3.  These memories are stored in a specialized Vector Database.
    4.  Before the AI analyzes a new file, it retrieves relevant memories from this database, effectively giving it a set of custom instructions based on past feedback. This process is known as Retrieval-Augmented Generation (RAG).

## 5. Technical Architecture & Stack

The Co-Pilot is architected as a **standalone, containerized application** to ensure modularity, scalability, and clear separation from the core OCM One v2 application.

| Component                 | Technology Choices                                       | Justification                                                                                                                              |
| ------------------------- | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **Backend API**           | **FastAPI (Python 3.11+)**                               | High performance, async capabilities for AI tasks, and maintains consistency with our existing OCM backend stack.                      |
| **Frontend UI**           | **React (with Vite) & Shadcn/UI**                        | Provides a modern, high-performance foundation for a fully custom workspace. Shadcn/UI allows for unique, tailored components.     |
| **Containerization**      | **Docker & Docker Compose**                              | Guarantees a reproducible environment and simplifies deployment. The Co-Pilot will run in its own isolated Docker network.           |
| **Local LLM Provider**    | **LM Studio / Ollama**                                   | Ensures data privacy by keeping financial data on-premises. The OpenAI-compatible API provides a standard, easy-to-use interface. |
| **Operational Database**  | **PostgreSQL**                                           | A separate PostgreSQL container will manage the Co-Pilot's internal state (task queues, review history), ensuring modularity.        |
| **AI Memory**             | **ChromaDB**                                             | A lightweight, open-source vector database perfect for our RAG-based learning loop. It is easy to deploy and manage via Docker.  |
| **AI Orchestration**      | **LlamaIndex / LangChain**                               | These frameworks will be used to build the AI's reasoning capabilities, especially for complex data querying in future stages. |

### System Interaction Diagram

```mermaid
graph TD
    subgraph OCM One v2 Stack
        A[OCM Frontend]
        B[OCM Backend API]
        C[OCM Main PostgreSQL]
    end

    subgraph OCM AI Co-Pilot Stack (Separate docker-compose.yml)
        F[Co-Pilot Frontend]
        G[Co-Pilot Core API]
        H[Co-Pilot's Own PostgreSQL]
        I[Vector DB (ChromaDB)]
        J[LLM Provider (LM Studio)]
    end

    A -- Deep Link --> F;
    F -- API Calls --> G;
    G <--> H;
    G <--> I;
    G <--> J;

    B -- Owns & manages --> C;

    G -- Toolbelt calls Read-Only API --> B;
```

**Communication is strictly API-driven.** The Co-Pilot accesses OCM data via secure, read-only endpoints provided by the main application's backend. It **never** connects directly to the main production database.

## 6. Non-Goals (What We Are Not Building Initially)

*   **Fully Autonomous Agents:** The AI will not take any action without explicit human approval.
*   **Direct Production Database Access:** The AI will not have write-access or direct read-access to the main OCM database.
*   **Cloud LLM Integration:** For this initial version, all AI processing will be strictly local to ensure data privacy.
*   **Complex UI Features:** The initial UI will be simple and functional, focused on the core review workflow. Advanced dashboards and analytics will come in later versions.

## 7. Success Metrics

*   **Task Success Rate:** >90% of AI cell marking proposals are approved by the user with only minor corrections.
*   **Time to Completion:** Reduce the time required to prepare a rollforward template by at least 75% compared to the manual process.
*   **User Adoption:** All analysts responsible for the rollforward process are actively using the Co-Pilot for their weekly tasks.
*   **AI Improvement:** A measurable reduction in the number of human corrections required per task over a one-month period.

---