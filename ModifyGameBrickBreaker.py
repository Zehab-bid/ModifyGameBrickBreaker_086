import tkinter as tk
import random


class GameObject(object):
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item

    def get_position(self):
        return self.canvas.coords(self.item)

    def move(self, x, y):
        self.canvas.move(self.item, x, y)

    def delete(self):
        self.canvas.delete(self.item)


class Ball(GameObject):
    def __init__(self, canvas, x, y):
        self.radius = 10
        self.direction = [1, -1]
        self.speed = 6  # Increased speed for faster gameplay
        self.speed_multiplier = 1.0
        item = canvas.create_oval(x-self.radius, y-self.radius,
                                  x+self.radius, y+self.radius,
                                  fill='#FFD700', outline='#FFA500', width=2)
        super(Ball, self).__init__(canvas, item)

    def update(self):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if coords[0] <= 0 or coords[2] >= width:
            self.direction[0] *= -1
        if coords[1] <= 0:
            self.direction[1] *= -1
        x = self.direction[0] * self.speed * self.speed_multiplier
        y = self.direction[1] * self.speed * self.speed_multiplier
        self.move(x, y)

    def collide(self, game_objects):
        coords = self.get_position()
        x = (coords[0] + coords[2]) * 0.5
        
        # Separate paddle and brick collisions
        paddle_collision = False
        brick_collision = False
        
        for game_object in game_objects:
            if isinstance(game_object, Paddle):
                paddle_collision = True
                # Calculate hit position on paddle for angle variation
                paddle_coords = game_object.get_position()
                paddle_center = (paddle_coords[0] + paddle_coords[2]) / 2
                hit_pos = (x - paddle_center) / (game_object.width / 2)
                
                # Always bounce up from paddle
                self.direction[1] = -1
                # Adjust horizontal direction based on where ball hits paddle
                self.direction[0] = hit_pos * 1.5
                # Normalize to prevent ball from moving too fast
                if abs(self.direction[0]) > 1:
                    self.direction[0] = 1 if self.direction[0] > 0 else -1
                    
            elif isinstance(game_object, Brick):
                brick_collision = True
                game_object.hit()
        
        # Only reverse direction for bricks if no paddle collision
        if brick_collision and not paddle_collision:
            self.direction[1] *= -1


class Paddle(GameObject):
    def __init__(self, canvas, x, y):
        self.width = 100  # Increased from 80 to 100
        self.height = 10
        self.ball = None
        item = canvas.create_rectangle(x - self.width / 2,
                                       y - self.height / 2,
                                       x + self.width / 2,
                                       y + self.height / 2,
                                       fill='#FF6B6B', outline='#C92A2A', width=2)
        super(Paddle, self).__init__(canvas, item)

    def set_ball(self, ball):
        self.ball = ball

    def move(self, offset):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if coords[0] + offset >= 0 and coords[2] + offset <= width:
            super(Paddle, self).move(offset, 0)
            if self.ball is not None:
                self.ball.move(offset, 0)

    def resize(self, new_width):
        coords = self.get_position()
        center_x = (coords[0] + coords[2]) / 2
        center_y = (coords[1] + coords[3]) / 2
        self.canvas.coords(self.item,
                          center_x - new_width / 2,
                          center_y - self.height / 2,
                          center_x + new_width / 2,
                          center_y + self.height / 2)
        self.width = new_width


class Brick(GameObject):
    COLORS = {1: '#51CF66', 2: '#4DABF7', 3: '#FF6B6B', 4: '#FCC419', 5: '#AE3EC9'}

    def __init__(self, canvas, x, y, hits):
        self.width = 75
        self.height = 20
        self.hits = hits
        color = Brick.COLORS.get(hits, '#AE3EC9')
        item = canvas.create_rectangle(x - self.width / 2,
                                       y - self.height / 2,
                                       x + self.width / 2,
                                       y + self.height / 2,
                                       fill=color, outline='white', width=1, tags='brick')
        super(Brick, self).__init__(canvas, item)

    def hit(self):
        self.hits -= 1
        if self.hits == 0:
            self.delete()
        else:
            self.canvas.itemconfig(self.item,
                                   fill=Brick.COLORS.get(self.hits, '#AE3EC9'))


class PowerUp(GameObject):
    def __init__(self, canvas, x, y, power_type):
        self.power_type = power_type
        self.speed = 3  # Increased from 2 to 3
        colors = {
            'expand': '#51CF66',
            'shrink': '#FF6B6B',
            'speed_up': '#4DABF7',
            'slow_down': '#FCC419',
            'extra_life': '#FF69B4'
        }
        item = canvas.create_oval(x-10, y-10, x+10, y+10,
                                 fill=colors.get(power_type, '#AE3EC9'),
                                 outline='white', width=2, tags='powerup')
        super(PowerUp, self).__init__(canvas, item)
        
        # Add text label
        self.text = canvas.create_text(x, y, text=power_type[0].upper(),
                                      fill='white', font=('Arial', 10, 'bold'))

    def update(self):
        self.move(0, self.speed)
        coords = self.get_position()
        return coords[3] < self.canvas.winfo_height()

    def delete(self):
        super(PowerUp, self).delete()
        self.canvas.delete(self.text)


class Particle(GameObject):
    def __init__(self, canvas, x, y, color):
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-5, -2)
        self.lifetime = 20
        size = random.randint(3, 6)
        item = canvas.create_oval(x-size, y-size, x+size, y+size,
                                 fill=color, outline='')
        super(Particle, self).__init__(canvas, item)

    def update(self):
        self.move(self.vx, self.vy)
        self.vy += 0.3  # gravity
        self.lifetime -= 1
        return self.lifetime > 0


class Game(tk.Frame):
    def __init__(self, master):
        super(Game, self).__init__(master)
        self.lives = 5  # Increased from 3 to 5
        self.score = 0
        self.level = 1
        self.width = 610
        self.height = 400
        self.canvas = tk.Canvas(self, bg='#1A1A2E',
                                width=self.width,
                                height=self.height,)
        self.canvas.pack()
        self.pack()

        self.items = {}
        self.ball = None
        self.powerups = []
        self.particles = []
        self.paddle = Paddle(self.canvas, self.width/2, 326)
        self.items[self.paddle.item] = self.paddle
        
        self.setup_level()
        self.hud = None
        self.score_hud = None
        self.level_hud = None
        self.setup_game()
        self.canvas.focus_set()
        self.canvas.bind('<Left>', lambda _: self.paddle.move(-20))
        self.canvas.bind('<Right>', lambda _: self.paddle.move(20))
        self.canvas.bind('<Motion>', self.move_paddle_mouse)

    def setup_level(self):
        # Clear existing bricks
        for item in list(self.items.keys()):
            if isinstance(self.items[item], Brick):
                self.items[item].delete()
                del self.items[item]
        
        # Create brick pattern based on level - easier progression
        rows = min(3 + (self.level - 1) // 2, 6)  # Max 6 rows, slower increase
        for row in range(rows):
            hits = min(max(1, (rows - row) - 1), 3)  # Max 3 hits per brick
            y_pos = 50 + row * 25
            for x in range(5, self.width - 5, 75):
                self.add_brick(x + 37.5, y_pos, hits)

    def setup_game(self):
        self.add_ball()
        self.update_hud()
        self.text = self.draw_text(300, 200, 'Press Space to start', '40')
        self.canvas.bind('<space>', lambda _: self.start_game())

    def add_ball(self):
        if self.ball is not None:
            self.ball.delete()
        paddle_coords = self.paddle.get_position()
        x = (paddle_coords[0] + paddle_coords[2]) * 0.5
        self.ball = Ball(self.canvas, x, 310)
        self.paddle.set_ball(self.ball)

    def add_brick(self, x, y, hits):
        brick = Brick(self.canvas, x, y, hits)
        self.items[brick.item] = brick

    def draw_text(self, x, y, text, size='40'):
        font = ('Arial', size, 'bold')
        return self.canvas.create_text(x, y, text=text,
                                       font=font, fill='white')

    def update_hud(self):
        lives_text = '❤ Lives: %s' % self.lives
        score_text = '★ Score: %s' % self.score
        level_text = '⚡ Level: %s' % self.level
        
        if self.hud is None:
            self.hud = self.draw_text(60, 20, lives_text, '15')
            self.score_hud = self.draw_text(300, 20, score_text, '15')
            self.level_hud = self.draw_text(540, 20, level_text, '15')
        else:
            self.canvas.itemconfig(self.hud, text=lives_text)
            self.canvas.itemconfig(self.score_hud, text=score_text)
            self.canvas.itemconfig(self.level_hud, text=level_text)

    def move_paddle_mouse(self, event):
        # Get mouse x position
        mouse_x = event.x
        # Get current paddle position
        coords = self.paddle.get_position()
        current_center = (coords[0] + coords[2]) / 2
        # Calculate offset needed
        offset = mouse_x - current_center
        # Move paddle to follow mouse
        self.paddle.move(offset)

    def create_powerup(self, x, y):
        if random.random() < 0.4:  # Increased from 30% to 40%
            power_types = ['expand', 'shrink', 'speed_up', 'slow_down', 'extra_life']
            weights = [30, 10, 15, 20, 25]  # More chance for good powerups
            power_type = random.choices(power_types, weights=weights)[0]
            powerup = PowerUp(self.canvas, x, y, power_type)
            self.powerups.append(powerup)

    def apply_powerup(self, power_type):
        if power_type == 'expand':
            self.paddle.resize(min(self.paddle.width + 20, 150))
        elif power_type == 'shrink':
            self.paddle.resize(max(self.paddle.width - 20, 40))
        elif power_type == 'speed_up':
            self.ball.speed_multiplier = min(self.ball.speed_multiplier + 0.3, 2.0)
        elif power_type == 'slow_down':
            self.ball.speed_multiplier = max(self.ball.speed_multiplier - 0.3, 0.5)
        elif power_type == 'extra_life':
            self.lives += 1
            self.update_hud()

    def create_particles(self, x, y, color):
        for _ in range(8):
            particle = Particle(self.canvas, x, y, color)
            self.particles.append(particle)

    def start_game(self):
        self.canvas.unbind('<space>')
        self.canvas.delete(self.text)
        self.paddle.ball = None
        self.game_loop()

    def game_loop(self):
        self.check_collisions()
        
        # Update powerups
        for powerup in self.powerups[:]:
            if not powerup.update():
                powerup.delete()
                self.powerups.remove(powerup)
            else:
                # Check collision with paddle
                p_coords = powerup.get_position()
                paddle_coords = self.paddle.get_position()
                if (p_coords[2] > paddle_coords[0] and p_coords[0] < paddle_coords[2] and
                    p_coords[3] > paddle_coords[1] and p_coords[1] < paddle_coords[3]):
                    self.apply_powerup(powerup.power_type)
                    powerup.delete()
                    self.powerups.remove(powerup)
        
        # Update particles
        for particle in self.particles[:]:
            if not particle.update():
                particle.delete()
                self.particles.remove(particle)
        
        num_bricks = len(self.canvas.find_withtag('brick'))
        if num_bricks == 0: 
            self.ball.speed = None
            self.level += 1
            self.score += 100 * self.level
            self.update_hud()
            self.draw_text(300, 200, f'Level {self.level-1} Complete!', '35')
            self.after(2000, self.next_level)
        elif self.ball.get_position()[3] >= self.height: 
            self.ball.speed = None
            self.lives -= 1
            if self.lives < 0:
                self.draw_text(300, 200, f'Game Over!\nFinal Score: {self.score}', '35')
            else:
                self.after(1000, self.setup_game)
        else:
            self.ball.update()
            self.after(30, self.game_loop)  # Reduced from 50ms to 30ms for faster frame rate

    def next_level(self):
        self.setup_level()
        self.setup_game()

    def check_collisions(self):
        ball_coords = self.ball.get_position()
        items = self.canvas.find_overlapping(*ball_coords)
        objects = [self.items[x] for x in items if x in self.items]
        
        # Check which bricks were hit
        hit_bricks = [obj for obj in objects if isinstance(obj, Brick)]
        for brick in hit_bricks:
            coords = brick.get_position()
            x = (coords[0] + coords[2]) / 2
            y = (coords[1] + coords[3]) / 2
            color = self.canvas.itemcget(brick.item, 'fill')
            
            if brick.hits == 1:  # Brick will be destroyed
                self.create_particles(x, y, color)
                self.create_powerup(x, y)
                self.score += 10 * brick.hits
                self.update_hud()
        
        self.ball.collide(objects)


if __name__ == '__main__':
    root = tk.Tk()
    root.title('🧱 Enhanced Brick Breaker 🧱')
    root.resizable(False, False)
    game = Game(root)
    game.mainloop()