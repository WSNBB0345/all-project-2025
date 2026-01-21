from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
import random

GOAL = (1,2,3,4,5,6,7,8,0)
GOAL_POS = {v:i for i,v in enumerate(GOAL)}
MOVES = {"U":-3,"D":3,"L":-1,"R":1}

def can_move(i: int, a: str) -> bool:
    return (a=="U" and i>=3) or (a=="D" and i<=5) or (a=="L" and i%3!=0) or (a=="R" and i%3!=2)

@dataclass(frozen=True)
class Board:
    state: Tuple[int,...]
    def is_goal(self) -> bool: return self.state == GOAL
    def zero_index(self) -> int: return self.state.index(0)
    def successors(self):
        zi = self.zero_index()
        for a, d in MOVES.items():
            if can_move(zi, a):
                s = list(self.state); j = zi + d
                s[zi], s[j] = s[j], s[zi]
                yield Board(tuple(s)), a

def h_misplaced(b: 'Board') -> int:
    return sum(1 for i,v in enumerate(b.state) if v and v!=GOAL[i])

def h_manhattan(b: 'Board') -> int:
    dist = 0
    for i,v in enumerate(b.state):
        if v==0: continue
        gi = GOAL_POS[v]
        dist += abs(gi//3 - i//3) + abs(gi%3 - i%3)
    return dist

def is_solvable(state: Tuple[int,...]) -> bool:
    arr = [x for x in state if x!=0]
    inv = 0
    for i in range(len(arr)):
        for j in range(i+1,len(arr)):
            if arr[i] > arr[j]: inv += 1
    return inv % 2 == 0

def shuffle_state(steps: int=50) -> Tuple[int,...]:
    b = Board(GOAL)
    for _ in range(steps):
        b,_ = random.choice(list(b.successors()))
    return b.state
