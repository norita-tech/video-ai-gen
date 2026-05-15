# 🎬 AI Movie Generator Project

## 🧠 Project Vision
This project aims to build a full AI-powered movie creation platform capable of generating long-form cinematic content with consistent characters, environments, and narrative structure.

The system must go beyond simple clip generation and support full storytelling pipelines.

---

## 🏗️ Core Principles

1. **Modularity First**
Every system must be separable:
- Story
- Characters
- Scenes
- Video generation
- Rendering

2. **Consistency is Critical**
Maintain:
- Character identity across scenes
- Environment continuity
- Voice and tone consistency

3. **Memory-Driven Generation**
All outputs must reference:
- prior scenes
- character profiles
- story state

4. **User Control**
Users must be able to:
- edit scripts
- override scenes
- regenerate specific parts

---

## 🧱 Core Systems

### Story Engine
- Generates structured scripts
- Outputs scenes with metadata:
  - location
  - characters
  - mood
  - actions

### Character Engine
Stores:
- appearance description
- reference images (future)
- voice profile
- personality traits

### Scene Engine
Transforms structured scenes into:
- video prompts
- camera directions
- lighting instructions

---

## 🎥 Video Pipeline Rules

- Each scene must:
  - reference character IDs
  - reference environment IDs
- Avoid regenerating from scratch when possible
- Prefer incremental updates

---

## 🧩 Architecture Preferences

- Backend: Python (FastAPI preferred)
- Async-first design
- Queue-based processing for video generation
- Use workers for heavy tasks

---

## 📦 Data Models (initial)

### Character
- id
- name
- description
- visual_style
- voice_profile

### Scene
- id
- script
- characters[]
- environment
- camera_instructions

### Project
- id
- title
- scenes[]
- assets

---

## ⚠️ Important Constraints

- Video generation is slow → must be async
- Costs can scale → design for batching & caching
- Outputs must be editable

---

## 🧠 Claude Behavior Rules

- Always think in systems, not just code
- Avoid one-off scripts
- Prefer reusable modules
- Suggest improvements proactively
- Keep responses structured and actionable

---

## 🚀 Current Focus

Design and implement:
1. System architecture
2. Backend foundation
3. Story + Scene pipeline