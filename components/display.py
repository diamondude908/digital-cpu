import pygame
import components.memory as memory
import programs.program_assets.font as font_file
import programs.program_assets.isa as isa
import time
import queue

class Display():

    def __init__(self, char_scale):
        self.scale = 5
        self.x_spacing = 1
        self.y_spacing = 6
        self.char_scale = char_scale

        self.on_color = (230, 230, 230)
        self.off_color = (20, 20, 20)

        self.width = memory.display_width
        self.height = memory.display_height
        self.running = True

        self.canvas = pygame.Surface((self.width, self.height))
        self.canvas.fill(self.off_color)

        self.cursor_x = 2
        self.cursor_y = 6
        self.cursor_on = True

        self.line_ends = []
        self.last_line = ""
        self.line_chars = []
        self.type_mode = "console"
        self.command_queue = queue.Queue()

        self.last_key = 0
        self.char_codes = isa.char_codes
        self.escape_pressed = False
        

        self.pixels = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                row.append(0)
            self.pixels.append(row)

        self.default_font = font_file.default_font
        self.font = self.default_font

        self.special_keys = {
            1: "UP", 2: "DOWN", 3: "LEFT", 4: "RIGHT",
            8: "BACKSPACE", 9: "TAB", 13: "ENTER",
            27: "ESCAPE", 127: "DELETE",
        }

    def run_window(self):
        pygame.init()
        self.window = pygame.display.set_mode((self.width * self.scale, self.height * self.scale))
        clock = pygame.time.Clock()

        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    self.resolve_keys(event.key, event.unicode)

                    if self.last_key == "ESCAPE":
                        self.reset_console()
                        self.escape_pressed = True
                    else:
                        self.print_char()


            big_size = (self.width * self.scale, self.height * self.scale)
            big_picture = pygame.transform.scale(self.canvas, big_size)
            self.window.blit(big_picture, (0, 0))      
            
            # Code for the cursor's flash

            if int(time.time() * 2) % 2 == 0 and self.cursor_on:
                rect = pygame.Rect(self.cursor_x * self.scale,
                (self.cursor_y + 4) * self.scale, 3 * self.scale,self.scale)
                pygame.draw.rect(self.window, self.on_color, rect)


            pygame.display.flip()
            clock.tick(60)

        pygame.quit()

    

    def draw_pixel(self, x, y, on):
        if x >= self.width or y >= self.height:
            return
        self.pixels[y][x] = on
        if on:
            self.canvas.set_at((x, y), self.on_color)
        else:
            self.canvas.set_at((x, y), self.off_color)

    def clear(self):
        for y in range(self.height):
            for x in range(self.width):
                self.pixels[y][x] = 0
        self.canvas.fill(self.off_color)

    def reset_console(self):
        self.clear()
        self.cursor_x = 2
        self.cursor_y = 6
        self.cursor_on = True
        self.line_ends = []
        self.last_line = ""
        self.line_chars = []

        while not self.command_queue.empty():
            self.command_queue.get()

    def fill_screen(self):
        for y in range(self.height):
            for x in range(self.width):
                self.pixels[y][x] = 1
        self.canvas.fill(self.on_color)

    def draw_char(self, char, x, y):
        if char not in self.font:
            print(str(char) + " is not a valid character code.")
            return

        self.line_chars.append(char)
        glyph = self.font[char]

        for row in range(5):
            for col in range(3):
                if glyph[row][col] == "1":
                    on = 1
                else:
                    on = 0

                for dy in range(self.char_scale):
                    for dx in range(self.char_scale):
                        px = x + col * self.char_scale + dx
                        py = y + row * self.char_scale + dy

                        self.draw_pixel(px, py, on)

    def draw_text(self, text, x, y):
        advance = (3 + self.x_spacing) * self.char_scale
        for i in range(len(text)):
            self.draw_char(text[i], x + i * advance, y)

    def resolve_keys(self, key, typed):
        self.last_key = ""

        if key < 128:
            if key in self.special_keys:
                self.last_key = self.special_keys[key]
                return

            if len(typed) == 1:
                code = ord(typed.upper())
                if code in self.char_codes:
                    self.last_key = self.char_codes[code]
                    return

            if key >= 97 and key <= 122:    # a to z
                key -= 32
            self.last_key = self.char_codes[key]

    def print_char(self):

        x_spacing = 3 + self.x_spacing
        char = self.last_key

        if self.last_key == "":
            return

        if char == "ENTER":
            self.line_ends.append(self.cursor_x)
            self.last_line = "".join(self.line_chars)
            self.line_chars = []

            self.new_line()

            self.command_queue.put(self.last_line)
            return
        elif char == "BACKSPACE":
            if self.cursor_x >= x_spacing:
                self.cursor_x -= x_spacing
                self.draw_char(" ", self.cursor_x, self.cursor_y)
                for i in range(2):
                    del self.line_chars[-1]

            elif len(self.line_ends) > 0 and self.type_mode == "editor":
                self.cursor_x = self.line_ends.pop()
                self.cursor_y -= self.y_spacing

            elif self.type_mode == "command":
                pass
            return            
                
        else:
            self.draw_char(self.last_key, self.cursor_x, self.cursor_y)
            self.cursor_x += x_spacing

            if self.cursor_x > self.cursor_x + 3:
                self.new_line()

    def new_line(self):
        y_spacing = self.y_spacing

        self.cursor_x = 2
        self.cursor_y += y_spacing

    def push_text(self, text):
        text = text.upper()
        self.draw_text(text, self.cursor_x, self.cursor_y)
        self.new_line()
        self.line_chars = []