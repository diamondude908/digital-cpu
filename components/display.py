import pygame
import components.memory as memory
import programs.font as font_file
import programs.isa as isa
import time
import global_defs as utils

class Display():

    def __init__(self, char_scale):
        self.scale = 5
        self.x_spacing = 1
        self.y_spacing = 2
        self.char_scale = char_scale

        self.on_color = (230, 230, 230)
        self.off_color = (20, 20, 20)

        self.width = memory.display_width
        self.height = memory.display_height
        self.running = True

        self.cursor_x = 2
        self.cursor_y = 5
        self.line_ends = []

        self.last_key = 0
        self.char_codes = isa.char_codes
        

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
                    self.resolve_keys(event.key)
                    self.print_char()

            for y in range(self.height):
                for x in range(self.width):
                    if self.pixels[y][x]:
                        color = self.on_color
                    else:
                        color = self.off_color
                    rect = pygame.Rect(x * self.scale, y * self.scale, self.scale, self.scale)
                    pygame.draw.rect(self.window, color, rect)

            # Code for the cursor's flash

            if int(time.time() * 2) % 2 == 0:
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

    def clear(self):
        for y in range(self.height):
            for x in range(self.width):
                self.pixels[y][x] = 0

    def change_color(self, color, on):
        if on:
            self.on_color = color
        else:
            self.off_color = color

    def draw_char(self, char, x, y):
        if char not in self.font:
            print(char + " is not a valid character code.")
            return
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

    def resolve_keys(self, key):
        
        if key < 128:
            if key in self.special_keys:
                self.last_key = self.special_keys[key]
                return

            if key >= 97 and key <= 122:    # a to z
                key -= 32
            self.last_key = self.char_codes[key]

    def print_char(self):

        x_spacing = 3 + self.x_spacing
        y_spacing = self.y_spacing * self.scale
        char = self.last_key

        if char == "ENTER":
            self.cursor_x = 2
            self.cursor_y += y_spacing
            return
        elif char == "BACKSPACE":
            if self.cursor_x >= x_spacing:
                self.cursor_x -= x_spacing
                self.draw_char(" ", self.cursor_x, self.cursor_y)
            return
        else:
            self.draw_char(self.last_key, self.cursor_x, self.cursor_y)
            self.cursor_x += x_spacing

            if self.cursor_x > self.cursor_x + 3:
                self.cursor_x = 2
                self.cursor_y += y_spacing