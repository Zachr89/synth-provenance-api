# synth-provenance-api

A FastAPI-based compliance proxy that wraps AI video/image generation endpoints (Replicate, HuggingFace, local models) and automatically injects C2PA content credentials, visible/invisible watermarks, and audit trails. Solves the urgent gap between exploding video generation adoption and EU AI Act Annex III enforcement (Q3 2026). Works as a drop-in replacement for direct model API calls.
