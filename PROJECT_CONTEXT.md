# EconAgent Project Context

## Project Name
EconAgent Visualization & Decision Validation System

## Project Goal
- Provide interpretability and transparency for agent-based economic simulations
- Explain agent decisions, not control or optimize them

## Core Principles (MUST NOT BE VIOLATED)
1. Signal, not judgment
2. Hint-based UI, not alert-based UI
3. Statistical context over single-point explanation
4. Agent decides, system explains, human interprets

## Current Phase
Phase 2 – Decision Validation

## System Overview
Agent Decision → Economic Model → Validator → Visualization

## Frontend Module
DecisionValidationView.jsx
- Purpose: visualize how an agent’s decision compares to model-level distributions
- No right/wrong labels
- No recommendations

## Backend
Validator only produces statistical signals
(no advice, no optimization, no policy suggestions)

## Conversation Rule for Claude
- Do not change project goals or principles
- Only work on the task explicitly assigned
- If unclear, ask before generating code
