# Eight-Puzzle (8 数码) — 中文样式输出版

运行示例：
```bash
python main.py --start 1,2,3,4,0,6,7,5,8 --algo astar --heuristic manhattan
python main.py --shuffle 40 --algo bfs
python main.py --start 2,8,3,1,6,4,7,0,5 --algo ida --fix
```
输出样式：
```
DFS解法步骤（共2步）：

1 2 3
4 5 6
  7 8

1 2 3
4 5 6
7   8

1 2 3
4 5 6
7 8  
```
