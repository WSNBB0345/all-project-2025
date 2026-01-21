# desktop_explosion.py
# 纯视觉“爆炸”桌面动画（演示用，无害）
# 运行：python desktop_explosion.py
# 说明：按 Esc 可以立即退出动画/窗口

import tkinter as tk
import random
import math
import time

# 配置
DURATION = 2.0        # 动画总时长（秒）
PARTICLES = 120       # 粒子数量
MAX_SPEED = 800       # 粒子最大速度（像素/秒）
RADIUS = 6            # 粒子初始半径
FPS = 60              # 帧率

class Particle:
    def __init__(self, x, y):
        angle = random.random() * 2 * math.pi
        speed = random.random() ** 0.6 * MAX_SPEED  # 分布偏向低速
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.x = x
        self.y = y
        self.life = random.uniform(0.9, 1.0) * DURATION
        self.age = 0.0
        self.radius = random.uniform(RADIUS*0.6, RADIUS*1.4)
        # 颜色从黄色/橙色过渡到灰/黑（爆炸火焰 -> 烟）
        self.color1 = (255, random.randint(160,220), 0)  # 起始火焰色
        self.color2 = (80, 80, 80)                      # 结束烟雾色

    def update(self, dt):
        # 速度降低（空气阻力），并结合重力效果
        drag = 1.0 - min(1.0, dt * 1.2)
        self.vx *= drag
        self.vy *= drag
        # 轻微向下的“重力”模拟
        self.vy += 300 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt

    def alive(self):
        return self.age < self.life

    def current_color(self):
        t = min(1.0, self.age / self.life)
        r = int(self.color1[0] * (1-t) + self.color2[0] * t)
        g = int(self.color1[1] * (1-t) + self.color2[1] * t)
        b = int(self.color1[2] * (1-t) + self.color2[2] * t)
        a = int(255 * (1 - t))  # 透明度随时间减小
        # Tkinter 不直接支持 RGBA；我们 will ignore alpha or approximate with color changes.
        return f"#{r:02x}{g:02x}{b:02x}"

    def current_size(self):
        # 粒子随时间缩小
        t = min(1.0, self.age / self.life)
        return max(1.0, self.radius * (1.0 - 0.9 * t))

class ExplosionApp:
    def __init__(self, duration=DURATION, particles=PARTICLES):
        self.root = tk.Tk()
        self.duration = duration
        self.particles_count = particles
        self.running = True

        # 全屏无边框窗口，置顶
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)    # 无窗口装饰（标题栏等）
        # 设置窗口大小为屏幕大小
        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.root.geometry(f"{self.screen_w}x{self.screen_h}+0+0")

        # 黑色半透明背景模拟惊艳效果（透明度支持受平台限制）
        self.canvas = tk.Canvas(self.root, width=self.screen_w, height=self.screen_h,
                                highlightthickness=0, bg="black")
        self.canvas.pack()

        # 允许按 Esc 退出
        self.root.bind("<Escape>", lambda e: self.close())
        self.root.bind("<Button-1>", lambda e: self.close())  # 点击也可关闭

        # 爆炸中心（屏幕中央）
        self.cx = self.screen_w // 2
        self.cy = self.screen_h // 2 - int(self.screen_h * 0.06)  # 稍微偏上看起来更好

        self.particles = []
        self.shapes = []
        self.start_time = None

        # 背景闪光：画一个白色圆环并快速消退
        self.flash = None

        # 启动动画循环
        self.init_explosion()
        self.last_time = time.time()
        self.root.after(int(1000 / FPS), self.loop)

    def init_explosion(self):
        self.start_time = time.time()
        self.particles = [Particle(self.cx, self.cy) for _ in range(self.particles_count)]
        # 背景闪 (白色覆盖，然后淡出)
        self.flash = self.canvas.create_oval(self.cx-10, self.cy-10, self.cx+10, self.cy+10,
                                             fill="white", outline="")
        # 初始火球（大）
        self.fireball = self.canvas.create_oval(self.cx-30, self.cy-30, self.cx+30, self.cy+30,
                                                fill="#ffcc33", outline="")

    def loop(self):
        now = time.time()
        dt = now - self.last_time
        self.last_time = now
        elapsed = now - self.start_time

        # 更新 particles
        alive_particles = []
        # 删除旧的画布元素
        for s in self.shapes:
            try:
                self.canvas.delete(s)
            except:
                pass
        self.shapes = []

        for p in self.particles:
            p.update(dt)
            if p.alive():
                alive_particles.append(p)
                size = p.current_size()
                color = p.current_color()
                # 画成椭圆（粒子）
                x0 = p.x - size
                y0 = p.y - size
                x1 = p.x + size
                y1 = p.y + size
                # 使用 outline 模糊感：不设置 outline
                oid = self.canvas.create_oval(x0, y0, x1, y1, fill=color, outline="")
                self.shapes.append(oid)
        self.particles = alive_particles

        # 控制火球和闪光随时间消失
        t = min(1.0, elapsed / (self.duration * 0.25))
        # 火球放大并变暗
        try:
            fb_size = 30 + 220 * t
            self.canvas.coords(self.fireball, self.cx - fb_size, self.cy - fb_size,
                               self.cx + fb_size, self.cy + fb_size)
            # 让颜色从亮黄到暗灰过渡
            r = int(255 * (1 - t) + 80 * t)
            g = int(204 * (1 - t) + 80 * t)
            b = int(51 * (1 - t) + 80 * t)
            self.canvas.itemconfig(self.fireball, fill=f"#{r:02x}{g:02x}{b:02x}")
        except Exception:
            pass

        # 背景闪光淡出
        if self.flash:
            flash_scale = 1 + elapsed * 6.0
            s = int(80 * (1 - min(1.0, elapsed / 0.25)))  # 大小随时间增加但快速消失
            self.canvas.coords(self.flash, self.cx - s, self.cy - s, self.cx + s, self.cy + s)
            if elapsed > 0.25:
                try:
                    self.canvas.delete(self.flash)
                except:
                    pass
                self.flash = None

        # 在爆炸后期加一点烟雾效果（以大半透明灰色圆圈）
        if elapsed > self.duration * 0.25:
            smoke_t = (elapsed - self.duration * 0.25) / (self.duration * 0.75)
            smoke_size = 60 + 700 * smoke_t
            smoke_alpha = int(180 * (1 - smoke_t))
            # Tkinter 不支持 alpha in color; approximate with gray levels
            gray = int(30 + 150 * (1 - smoke_t))
            smoke_color = f"#{gray:02x}{gray:02x}{gray:02x}"
            try:
                smoke = self.canvas.create_oval(self.cx - smoke_size, self.cy - smoke_size/2,
                                                self.cx + smoke_size, self.cy + smoke_size/2,
                                                fill=smoke_color, outline="")
                self.shapes.append(smoke)
            except Exception:
                pass

        # 结束条件：所有粒子都死了或者到达总时长
        if (len(self.particles) == 0 and elapsed > 0.15) or elapsed > self.duration + 0.7:
            self.close()
            return

        # 继续下一帧
        if self.running:
            self.root.after(int(1000 / FPS), self.loop)

    def close(self):
        self.running = False
        try:
            self.root.destroy()
        except:
            pass

def main():
    app = ExplosionApp()
    app.root.mainloop()

if __name__ == "__main__":
    main()
