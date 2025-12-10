Mini Workflow Engine – Text Summarization Pipeline

This project implements a minimal, modular workflow engine in Python, along with a real example use-case:
a multi-step text summarization pipeline built using FastAPI.

The assignment demonstrates understanding of:

Workflow graphs (nodes + edges)

State passing between nodes

Dynamic execution flow

Simple branching and iteration

Tools/nodes registry

REST API design with FastAPI

Architecture Overview

1. Workflow Engine

A lightweight engine that can:

Register node functions

Create workflow graphs

Execute nodes in order

Pass and modify state throughout the run

Handle dynamic next-step overrides

Maintain logs for each run

Files:

engine.py — core engine

nodes_text_summary.py — node implementations

main.py — API layer + default graph setup

Summarization Workflow

The default workflow graph runs the following nodes:

split_text
Breaks input text into chunks.

summarize_chunks
Creates short summaries for each chunk.

merge_summaries
Combines chunk summaries into one intermediate summary.

refine_summary
Iteratively trims the summary to meet a target length.
(This step may run multiple times → loop)

API Endpoints (FastAPI)
POST /summarize

Runs the default summarization pipeline.

Example request:

{
  "text": "Your long input text here...",
  "target_length": 200,
  "max_chunk_words": 60,
  "chunk_summary_words": 20
}


Example response:

{
  "summary": "Final compressed summary...",
  "execution_log": [
    "split_text",
    "summarize_chunks",
    "merge_summaries",
    "refine_summary",
    "refine_summary"
  ]
}

POST /graph/run

Runs any workflow by graph_id.

GET /graph/state/{run_id}

Fetches final state, logs, and execution status.

How to Run Locally
pip install fastapi "uvicorn[standard]" pydantic
uvicorn main:app --reload

API Docs will be available at:
http://127.0.0.1:8000/docs

Project Structure
workflow-engine/
│── engine.py
│── main.py
│── nodes_text_summary.py

Key Features

Modular workflow engine

Node registry

Dynamic state updates

Looping logic via node return values

Clean and extensible design

Production-ready FastAPI server

Future Enhancements

Async workflow execution

Branching graphs

Node-level error recovery

Persistent run storage

Parallel node execution

Web UI for designing graphs

 Author

Built by Simran Singh
B.Tech CSE — Backend & AI Engineering Enthusiast
