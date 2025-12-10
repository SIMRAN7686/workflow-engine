from typing import Callable, Dict, List, Optional, Any
from pydantic import BaseModel
from uuid import uuid4


State = Dict[str, Any]
NodeFunc = Callable[[State], Optional[str]]  # returns next node name or None


class GraphDefinition(BaseModel):
    nodes: List[str]
    edges: Dict[str, Optional[str]]  # node -> next node name or None
    start_node: str


class RunState(BaseModel):
    run_id: str
    graph_id: str
    state: State
    log: List[str]
    status: str  # "running" | "completed" | "failed"
    error: Optional[str] = None


class WorkflowEngine:
    """
    Very small workflow engine:
    - Keeps a registry of node functions
    - Executes them in a graph order
    - Node can override next step by returning a node name
    """

    def __init__(self) -> None:
        self._graphs: Dict[str, GraphDefinition] = {}
        self._runs: Dict[str, RunState] = {}
        self._tools: Dict[str, NodeFunc] = {}

    # ---------- tool / node registry ----------

    def register_node(self, name: str, func: NodeFunc) -> None:
        self._tools[name] = func

    # ---------- graph management ----------

    def create_graph(self, nodes: List[str], edges: Dict[str, Optional[str]]) -> str:
        if not nodes:
            raise ValueError("Graph must have at least one node")

        start_node = nodes[0]

        # Very light validation
        for node in nodes:
            if node not in edges:
                # if edge missing, assume it is terminal
                edges[node] = None

        graph_id = str(uuid4())
        graph = GraphDefinition(nodes=nodes, edges=edges, start_node=start_node)
        self._graphs[graph_id] = graph
        return graph_id

    def get_graph(self, graph_id: str) -> GraphDefinition:
        graph = self._graphs.get(graph_id)
        if not graph:
            raise KeyError(f"Graph {graph_id} not found")
        return graph

    # ---------- run execution ----------

    def start_run(self, graph_id: str, initial_state: Optional[State] = None) -> RunState:
        graph = self.get_graph(graph_id)
        run_id = str(uuid4())
        state: State = initial_state.copy() if initial_state else {}
        run = RunState(
            run_id=run_id,
            graph_id=graph_id,
            state=state,
            log=[],
            status="running",
        )
        self._runs[run_id] = run

        # execute synchronously for now
        self._execute_run(run, graph)
        return run

    def _execute_run(self, run: RunState, graph: GraphDefinition) -> None:
        current = graph.start_node

        try:
            while current is not None:
                run.log.append(current)

                func = self._tools.get(current)
                if func is None:
                    raise RuntimeError(f"No node function registered for '{current}'")

                # Node can update state and optionally return next node name
                next_override = func(run.state)

                if isinstance(next_override, str):
                    current = next_override
                else:
                    current = graph.edges.get(current)

            run.status = "completed"
        except Exception as exc:
            run.status = "failed"
            run.error = str(exc)

    def get_run(self, run_id: str) -> RunState:
        run = self._runs.get(run_id)
        if not run:
            raise KeyError(f"Run {run_id} not found")
        return run
