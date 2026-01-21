from __future__ import annotations
from typing import Dict, Tuple, Optional, List
from collections import deque
import time, heapq
from puzzle import Board, h_manhattan, h_misplaced

def _reconstruct(parent: Dict[Tuple[int,...], Optional[Tuple[Tuple[int,...], str]]], goal: Tuple[int,...]) -> str:
    path = []
    s = goal
    while parent[s] is not None:
        s, a = parent[s]
        path.append(a)
    return "".join(reversed(path))

def bfs(start: Board):
    t0 = time.time()
    q = deque([start.state]); parent = {start.state: None}; expanded = 0
    while q:
        s = q.popleft(); expanded += 1
        b = Board(s)
        if b.is_goal():
            p = _reconstruct(parent, s)
            return {"algo":"bfs","steps":len(p),"expanded":expanded,"time":time.time()-t0,"path":p}
        for nb,a in b.successors():
            if nb.state not in parent:
                parent[nb.state] = (s,a); q.append(nb.state)
    return {"algo":"bfs","steps":-1,"expanded":expanded,"time":time.time()-t0,"path":""}

def dfs(start: Board, limit: int=64):
    t0 = time.time()
    stack = [(start.state,0)]; parent = {start.state: None}; expanded = 0
    while stack:
        s,d = stack.pop(); expanded += 1
        b = Board(s)
        if b.is_goal():
            p = _reconstruct(parent, s)
            return {"algo":"dfs","steps":len(p),"expanded":expanded,"time":time.time()-t0,"path":p}
        if d < limit:
            for nb,a in reversed(list(b.successors())):
                if nb.state not in parent:
                    parent[nb.state] = (s,a); stack.append((nb.state,d+1))
    return {"algo":"dfs","steps":-1,"expanded":expanded,"time":time.time()-t0,"path":""}

def astar(start: Board, heuristic: str="manhattan"):
    h = h_manhattan if heuristic=="manhattan" else h_misplaced
    t0 = time.time()
    g = {start.state:0}; parent = {start.state: None}; pq = [(h(start), start.state)]; expanded = 0
    while pq:
        f,s = heapq.heappop(pq); expanded += 1
        b = Board(s)
        if b.is_goal():
            p = _reconstruct(parent, s)
            return {"algo":"astar","heuristic":heuristic,"steps":len(p),"expanded":expanded,"time":time.time()-t0,"path":p}
        for nb,a in b.successors():
            ns = nb.state; ng = g[s] + 1
            if ns not in g or ng < g[ns]:
                g[ns] = ng; parent[ns] = (s,a); heapq.heappush(pq,(ng + h(nb), ns))
    return {"algo":"astar","heuristic":heuristic,"steps":-1,"expanded":expanded,"time":time.time()-t0,"path":""}

def ida_star(start: Board, heuristic: str="manhattan"):
    h = h_manhattan if heuristic=="manhattan" else h_misplaced
    t0 = time.time(); bound = h(start)
    path: List[Tuple[Tuple[int,...], str]] = [(start.state,"")]; expanded = 0
    def search(g: int, bound: int):
        nonlocal expanded
        s,_ = path[-1]; b = Board(s); f = g + h(b)
        if f > bound: return f, None
        if b.is_goal(): return f, "".join(a for _,a in path[1:])
        mn = float("inf")
        for nb,a in b.successors():
            if len(path)>=2 and nb.state == path[-2][0]: continue
            path.append((nb.state,a)); expanded += 1
            t,sol = search(g+1, bound)
            if sol is not None: return t, sol
            if t < mn: mn = t
            path.pop()
        return mn, None
    while True:
        t,sol = search(0,bound)
        if sol is not None:
            return {"algo":"ida*","heuristic":heuristic,"steps":len(sol),"expanded":expanded,"time":time.time()-t0,"path":sol}
        if t == float("inf"):
            return {"algo":"ida*","heuristic":heuristic,"steps":-1,"expanded":expanded,"time":time.time()-t0,"path":""}
        bound = t
