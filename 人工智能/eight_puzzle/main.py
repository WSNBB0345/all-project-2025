import argparse
from puzzle import Board, is_solvable, shuffle_state
from search import bfs, dfs, astar, ida_star

def parse_state(s: str):
    nums = tuple(int(x) for x in s.split(","))
    assert len(nums)==9 and set(nums)==set(range(9)), "必须是 0~8 的排列，长度 9"
    return nums

def print_board_cn(s):
    for i, v in enumerate(s):
        print(" " if v==0 else v, end=" ")
        if i % 3 == 2:
            print()
    print()

def show_sequence_boards(start, path):
    from puzzle import MOVES
    s = list(start)
    print_board_cn(s)
    idx = s.index(0)
    for a in path:
        j = idx + MOVES[a]
        s[idx], s[j] = s[j], s[idx]
        idx = j
        print_board_cn(s)

def main():
    ap = argparse.ArgumentParser(description="8-puzzle solver")
    ap.add_argument("--start", type=str, help="起始状态：1,2,3,4,0,6,7,5,8")
    ap.add_argument("--shuffle", type=int, default=0, help="从目标随机打乱 n 步（可解）")
    ap.add_argument("--algo", choices=["bfs","dfs","astar","ida"], default="astar")
    ap.add_argument("--heuristic", choices=["manhattan","misplaced"], default="manhattan")
    ap.add_argument("--fix", action="store_true", help="若不可解则自动修正为可解")
    args = ap.parse_args()

    if args.shuffle and args.start:
        ap.error("--shuffle 与 --start 不能同时使用")
    start = parse_state(args.start) if args.start else (shuffle_state(args.shuffle) if args.shuffle else (1,2,3,4,0,6,7,5,8))

    if not is_solvable(start):
        if args.fix:
            s = list(start); i=j=None
            for k,v in enumerate(s):
                if v!=0:
                    if i is None: i = k
                    elif j is None: j = k; break
            s[i], s[j] = s[j], s[i]; start = tuple(s)
            print("给定状态不可解，已自动修正为：", start)
        else:
            print("给定状态不可解。可加入 --fix 自动修正。"); return

    b = Board(start)
    if args.algo=="bfs": res = bfs(b)
    elif args.algo=="dfs": res = dfs(b)
    elif args.algo=="astar": res = astar(b, args.heuristic)
    else: res = ida_star(b, args.heuristic)

    algo_name = {"bfs":"BFS","dfs":"DFS","astar":"A*","ida":"IDA*"}.get(args.algo, args.algo.upper())
    steps = res.get("steps", 0)
    print(f"{algo_name}解法步骤（共{steps}步）：")
    show_sequence_boards(start, res.get("path",""))

if __name__ == "__main__":
    main()
