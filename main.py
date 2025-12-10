from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional

from engine import WorkflowEngine
from nodes_text_summary import (
    split_text,
    summarize_chunks,
    merge_summaries,
    refine_summary,
)


app = FastAPI(title="Mini Workflow Engine - Text Summarizer")

engine = WorkflowEngine()


# --------- register nodes (tool registry) ---------

engine.register_node("split_text", split_text)
engine.register_node("summarize_chunks", summarize_chunks)
engine.register_node("merge_summaries", merge_summaries)
engine.register_node("refine_summary", refine_summary)


# --------- create a default text-summarizer graph ---------

DEFAULT_GRAPH_NODES = [
    "split_text",
    "summarize_chunks",
    "merge_summaries",
    "refine_summary",
]

DEFAULT_GRAPH_EDGES = {
    "split_text": "summarize_chunks",
    "summarize_chunks": "merge_summaries",
    "merge_summaries": "refine_summary",
    "refine_summary": None,
}

DEFAULT_GRAPH_ID = engine.create_graph(
    nodes=DEFAULT_GRAPH_NODES,
    edges=DEFAULT_GRAPH_EDGES,
)


class GraphCreateRequest(BaseModel):
    nodes: list[str]
    edges: Dict[str, Optional[str]]


class GraphCreateResponse(BaseModel):
    graph_id: str


class RunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]


class RunResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    execution_log: list[str]
    status: str
    error: Optional[str] = None


class SummarizeRequest(BaseModel):
    text: str
    target_length: int = 200
    max_chunk_words: int = 60
    chunk_summary_words: int = 20


class SummarizeResponse(BaseModel):
    summary: str
    execution_log: list[str]


@app.post("/graph/create", response_model=GraphCreateResponse)
def create_graph(payload: GraphCreateRequest):
    try:
        graph_id = engine.create_graph(nodes=payload.nodes, edges=payload.edges)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    return GraphCreateResponse(graph_id=graph_id)


@app.post("/graph/run", response_model=RunResponse)
def run_graph(payload: RunRequest):
    try:
        run = engine.start_run(
            graph_id=payload.graph_id,
            initial_state=payload.initial_state,
        )
    except KeyError as ke:
        raise HTTPException(status_code=404, detail=str(ke))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return RunResponse(
        run_id=run.run_id,
        final_state=run.state,
        execution_log=run.log,
        status=run.status,
        error=run.error,
    )


@app.get("/graph/state/{run_id}", response_model=RunResponse)
def get_run_state(run_id: str):
    try:
        run = engine.get_run(run_id)
    except KeyError as ke:
        raise HTTPException(status_code=404, detail=str(ke))

    return RunResponse(
        run_id=run.run_id,
        final_state=run.state,
        execution_log=run.log,
        status=run.status,
        error=run.error,
    )


@app.post("/summarize", response_model=SummarizeResponse)
def summarize(payload: SummarizeRequest):
    initial_state: Dict[str, Any] = {
        "text": payload.text,
        "target_length": payload.target_length,
        "max_chunk_words": payload.max_chunk_words,
        "chunk_summary_words": payload.chunk_summary_words,
    }

    run = engine.start_run(graph_id=DEFAULT_GRAPH_ID, initial_state=initial_state)
    summary = str(run.state.get("summary", ""))
    return SummarizeResponse(summary=summary, execution_log=run.log)
