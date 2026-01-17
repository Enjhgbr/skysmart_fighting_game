import random

import pygame_menu
import pygame as pg

pg.init()

class Menu:
    def __init__(self):
        font = pygame_menu.font.FONT_8BIT
        pygame_menu.themes.THEME_SOLARIZED.widget_font = font
        self.surface = pg.display.set_mode((900, 550))
        self.menu = pygame_menu.Menu(
            height = 550,
            width = 900,
            theme = pygame_menu.themes.THEME_SOLARIZED,
            title = "Menu"
        )

        self.menu.add.selector("Mode: ", [('1 Player', 1), ('2 Players', 2)], onchange=self.set_mode)
        self.menu.add.text_input("Name: ", default = "", onchange = self.set_name)
        self.menu.add.selector("Difficulty: ", [('Easy', 1), ('Hard', 2)], onchange = self.set_difficulty)
        self.menu.add.selector("Enemy: ", [('Electro-wizard', 1), ('Earth monk', 2)], onchange=self.set_enemy)
        self.menu.add.button("Play", self.start_game)
        self.menu.add.button("Exit", self.exit_game)

        self.enemies = ["Lighting wizard", "earth monk"]
        self.enemy = None

        self.run()

    def set_name(self, value):
        print("Ваше имя", value)

    def set_difficulty(self, value, selected):
        print(selected)
        print(value)

    def set_mode(self, value, selected):
        print(selected)
        print(value)

    def set_enemy(self, value, selected):
        if value in (1, 2):
            self.enemy = self.enemies[value - 1]
        else:
            self.enemy = random.choice(self.enemies)

    def start_game(self):
        ...
    def exit_game(self):
        ...

    def run(self):
        self.menu.mainloop(self.surface)

if __name__ == '__main__':
    menu_app = Menu()