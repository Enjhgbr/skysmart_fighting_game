import random

import pygame as pg
import pygame_menu

GESTURE_MODE = False
if GESTURE_MODE:
    from gesture import Gesture

pg.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 550
CHARACTER_WIDTH = 300
CHARACTER_HEIGHT = 375

FPS = 60

font = pg.font.Font(None, 40)


def load_image(file, width, height):
    image = pg.image.load(file).convert_alpha()
    image = pg.transform.scale(image, (width, height))
    return image


def text_render(text):
    return font.render(str(text), True, "black")


class Player(pg.sprite.Sprite):
    def __init__(self, folder = "fire wizard", first_player = True, second_player = False):
        super().__init__()

        self.folder = folder
        self.load_animations()

        if first_player:
            self.coord = (100, SCREEN_HEIGHT // 2)
            self.current_animation = self.idle_animation_right
            self.side = "right"
            self.key_right = pg.K_a
            self.key_left = pg.K_d
            self.key_down = pg.K_s
            self.key_charge = pg.K_SPACE
        else:
            self.coord = (SCREEN_WIDTH - 100, SCREEN_HEIGHT // 2)
            self.current_animation = self.idle_animation_left
            self.side = "left"
            self.key_right = pg.K_RIGHT
            self.key_left = pg.K_LEFT
            self.key_down = pg.K_DOWN
            self.key_charge = pg.K_RCTRL

        self.hp = 200

        self.image = self.current_animation[0]
        self.current_image = 0


        self.rect = self.image.get_rect()
        self.rect.center = self.coord

        self.timer = pg.time.get_ticks()
        self.interval = 300
        self.animation_mode = True

        self.charge_power = 0
        self.charge_indicator = pg.Surface((self.charge_power, 10))
        self.charge_indicator.fill("red")

        self.charge_mode = False

        self.attack_mode = False
        self.attack_interval = 500
        self.magic_balls = pg.sprite.Group()

    def load_animations(self):
        self.idle_animation_right = [load_image(f"skysmart_fighting_game/images/{self.folder}/idle{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 4)]

        self.move_animation_right = [load_image(f"skysmart_fighting_game/images/{self.folder}/move{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 5)]

        self.idle_animation_left = [pg.transform.flip(image, True, False) for image in self.idle_animation_right]

        self.move_animation_left = [pg.transform.flip(image, True, False) for image in self.move_animation_right]

        self.charge = [load_image(f"skysmart_fighting_game/images/{self.folder}/charge.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.charge.append(pg.transform.flip(self.charge[0], True, False))
        self.attack = [load_image(f"skysmart_fighting_game/images/{self.folder}/attack.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.attack.append(pg.transform.flip(self.attack[0], True, False))
        self.down = [load_image(f"skysmart_fighting_game/images/{self.folder}/down.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.down.append(pg.transform.flip(self.down[0], True, False))

    def update(self, gesture):
        keys = pg.key.get_pressed()
        direction = 0

        if keys[self.key_left]:
            direction = -1
            self.side = "left"
        elif keys[self.key_right]:
            direction = 1
            self.side = "right"

        self.handle_attack_mode()
        self.handle_movement(direction, keys, gesture)
        self.handle_animation()

    def handle_attack_mode(self):
        if self.animation_mode:
            if pg.time.get_ticks() - self.timer > self.attack_interval:
                self.attack_mode = False
                self.timer = pg.time.get_ticks()

    def handle_movement(self, direction, keys, gesture):
        if self.attack_mode:
            return

        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        elif self.rect.left <= 0:
            self.rect.left = 0

        if direction != 0:
            self.animation_mode = True
            self.charge_mode = False
            self.rect.x += direction
            self.current_animation = self.move_animation_left if direction == -1 else self.move_animation_right
        elif keys[self.key_down]:
            self.animation_mode = False
            self.image = self.down[self.side != "right"]
            self.charge_mode = False
        elif (GESTURE_MODE and gesture == "live long") or (not GESTURE_MODE and keys[self.key_charge]):
            self.animation_mode = False
            self.image = self.charge[self.side != "right"]
            self.charge_mode = True
        else:
            self.animation_mode = True
            self.charge_mode = False
            self.current_animation = self.idle_animation_left if self.side == "left" else self.idle_animation_right

    def handle_animation(self):
        if not self.charge_mode and self.charge_power > 0:
            self.attack_mode = True

        if self.animation_mode and not self.attack_mode:
            if pg.time.get_ticks() - self.timer > self.interval:
                self.current_image += 1
                if self.current_image >= len(self.current_animation):
                    self.current_image = 0
                self.image = self.current_animation[self.current_image]
                self.timer = pg.time.get_ticks()

        if self.charge_mode:
            self.charge_power += 1
            self.charge_indicator = pg.Surface((self.charge_power, 10))
            self.charge_indicator.fill("red")
            if self.charge_power == 100:
                self.attack_mode = True
                self.charge_mode = False

        if self.attack_mode and self.charge_power > 0:
            fireball_position = self.rect.topright if self.side == "right" else self.rect.topleft
            self.magic_balls.add(Magicball(fireball_position, self.side, self.charge_power, self.folder))
            self.charge_power = 0
            self.charge_mode = False
            self.image = self.attack[self.side != "right"]
            self.timer = pg.time.get_ticks()
            self.animation_mode = True


class Enemy(pg.sprite.Sprite):
    def __init__(self, folder):
        super().__init__()

        self.folder = folder
        self.load_animations()

        self.hp = 200

        self.image = self.idle_animation_right[0]
        self.current_image = 0
        self.current_animation = self.idle_animation_left

        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH - 100, SCREEN_HEIGHT // 2)

        self.timer = pg.time.get_ticks()
        self.interval = 300
        self.side = "left"
        self.animation_mode = True

        self.charge_power = 0
        self.charge_indicator = pg.Surface((self.charge_power, 10))
        self.charge_indicator.fill("red")

        self.charge_mode = False

        self.move_interval = 800
        self.move_duration = 0
        self.direction = 0
        self.move_timer = pg.time.get_ticks()
        self.attack_mode = False
        self.attack_interval = 500
        self.magic_balls = pg.sprite.Group()

    def load_animations(self):
        self.idle_animation_right = [load_image(f"skysmart_fighting_game/images/{self.folder}/idle{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 4)]

        self.move_animation_right = [load_image(f"skysmart_fighting_game/images/{self.folder}/move{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 5)]

        self.idle_animation_left = [pg.transform.flip(image, True, False) for image in self.idle_animation_right]

        self.move_animation_left = [pg.transform.flip(image, True, False) for image in self.move_animation_right]

        self.charge = [load_image(f"skysmart_fighting_game/images/{self.folder}/charge.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.charge.append(pg.transform.flip(self.charge[0], True, False))
        self.attack = [load_image(f"skysmart_fighting_game/images/{self.folder}/attack.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.attack.append(pg.transform.flip(self.attack[0], True, False))
        self.down = [load_image(f"skysmart_fighting_game/images/{self.folder}/down.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.down.append(pg.transform.flip(self.down[0], True, False))

    def update(self, player):
        self.handle_attack_mode(player)
        self.handle_movement()
        self.handle_animation()

    def handle_attack_mode(self, player):
        if not self.attack_mode:
            attack_probability = 1

            if player.charge_mode:
                attack_probability += 2

            if random.randint(1, 100) <= attack_probability:
                self.attack_mode = True
                self.charge_mode = random.randint(1, 100)

                if player.rect.centerx < self.rect.centerx:
                    self.side = "left"
                else:
                    self.side = "right"

                self.animation_mode = False
                self.image = self.attack[self.side != "right"]

        if self.animation_mode:
            if pg.time.get_ticks() - self.timer > self.attack_interval:
                self.attack_mode = False
                self.timer = pg.time.get_ticks()

    def handle_movement(self):
        if self.attack_mode:
            return

        now = pg.time.get_ticks()

        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        elif self.rect.left <= 0:
            self.rect.left = 0

        if now - self.move_timer < self.move_duration:
            self.animation_mode = True
            self.rect.x += self.direction
            self.current_animation = self.move_animation_left if self.direction == -1 else self.move_animation_right
        else:
            if random.randint(1, 100) == 1 and now - self.move_timer > self.move_interval:
                self.move_timer = pg.time.get_ticks()
                self.move_duration = random.randint(400, 1500)
                self.direction = random.choice([-1, 1])
            else:
                self.animation_mode = True
                self.current_animation = self.idle_animation_left if self.side == "left" else self.idle_animation_right

    def handle_animation(self):
        if not self.charge_mode and self.charge_power > 0:
            self.attack_mode = True

        if self.animation_mode and not self.attack_mode:
            if pg.time.get_ticks() - self.timer > self.interval:
                self.current_image += 1
                if self.current_image >= len(self.current_animation):
                    self.current_image = 0
                self.image = self.current_animation[self.current_image]
                self.timer = pg.time.get_ticks()

        if self.charge_mode:
            self.charge_power += 1
            self.charge_indicator = pg.Surface((self.charge_power, 10))
            self.charge_indicator.fill("red")
            if self.charge_power == 100:
                self.attack_mode = True
                self.charge_mode = False

        if self.attack_mode and self.charge_power > 0:
            fireball_position = self.rect.topright if self.side == "right" else self.rect.topleft
            self.magic_balls.add(Magicball(fireball_position, self.side, self.charge_power, self.folder))
            self.charge_power = 0
            self.charge_mode = False
            self.image = self.attack[self.side != "right"]
            self.timer = pg.time.get_ticks()
            self.animation_mode = True


class Magicball(pg.sprite.Sprite):
    def __init__(self, coord, side, power, folder):
        super().__init__()

        self.side = side
        self.power = power

        self.image = load_image(f"skysmart_fighting_game/images/{folder}/magicball.png", 200, 150)
        if self.side == "right":
            self.image = pg.transform.flip(self.image, True, False)

        self.rect = self.image.get_rect()

        self.rect.center = coord[0], coord[1] + 120

    def update(self):
        if self.side == "right":
            self.rect.x += 4

            if self.rect.left >= SCREEN_WIDTH:
                self.kill()
        else:
            self.rect.x -= 4
            if self.rect.right <= 0:
                self.kill()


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

        self.menu.add.label("1 player mode")
        #self.menu.add.selector("Enemy: ", [('Electro-wizard', 1), ('Earth monk', 2)], onchange = self.set_enemy)
        self.menu.add.button("Play", self.start_one_player_game)
        self.menu.add.label("2 players mode")
        self.menu.add.selector("1st player:", [('Electro-wizard', 1), ('Earth monk', 2), ("Fire wizard", 3)], onchange = self.set_left_player)
        self.menu.add.selector("2nd player:", [('Electro-wizard', 1), ('Earth monk', 2), ("Fire wizard", 3)], onchange = self.set_right_player)
        self.menu.add.button("Play", self.start_two_player_game)
        self.menu.add.button("Exit", self.exit_game)

        self.enemies = ["lightning wizard", "earth monk", "fire wizard"]
        self.left_player = random.choice(self.enemies)
        self.right_player = random.choice(self.enemies)
        self.enemy = random.choice(self.enemies)

        self.run()

    def exit_game(self):
        exit()

    # def set_enemy(self, value, selected):
    #     if value in (1, 2):
    #         self.enemy = self.enemies[value - 1]
    #     else:
    #         self.enemy = random.choice(self.enemies)

    def run(self):
        self.menu.mainloop(self.surface)

    def set_left_player(self, selected, value):
        self.left_player = self.enemies[value - 1]

    def set_right_player(self, selected, value):
        self.right_player = self.enemies[value - 1]

    def start_one_player_game(self):
        Game("one player", (self.enemy,))

    def start_two_player_game(self):
        Game("two players", (self.left_player, self.right_player))

    def run(self):
        self.menu.mainloop(self.surface)


class Game:
    def __init__(self, mode, wizards):
        self.win = None
        self.mode = mode
        # Создание окна
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption("Битва магов")

        self.background = load_image("images/background.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.foreground = load_image("images/foreground.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        if self.mode == "one player":
            self.player = Player()

            self.enemy = Enemy(wizards[0])
        elif self.mode == "two players":
            self.player = Player(wizards[0])
            self.enemy = Player(wizards[1], first_player = False)

        self.clock = pg.time.Clock()

        self.gesture = None

        global GESTURE_MODE
        if GESTURE_MODE:
            print("Load module")
            self.g = Gesture()
            print("Loading finished")

            self.GET_GESTURE = pg.USEREVENT + 1
            pg.time.set_timer(self.GET_GESTURE, 1000)

        else:
            GESTURE_MODE = False

        #self.players = ["lightning wizard", "earth monk", "fire wizard"]
        #self.left_player = self.players[wizards]
        #self.right_player = self.players[wizards]

        self.is_running = True
        self.run()


    def run(self):
        while self.is_running:
            self.event()
            self.update()
            self.draw()
            self.clock.tick(FPS)

    def event(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.is_running = False

            if GESTURE_MODE:
                if event.type == self.GET_GESTURE:
                    self.gesture = self.g.get_gesture()

            if event.type == pg.KEYDOWN and self.win is not None:
                self.is_running = False

    def update(self):
        if self.win is None:
            self.player.update(self.gesture)
            self.enemy.update(self.player)
            self.player.magic_balls.update()
            self.enemy.magic_balls.update()

        if self.mode == "one player" or self.enemy.image not in self.enemy.down:
            hits = pg.sprite.spritecollide(self.enemy, self.player.magic_balls, True, pg.sprite.collide_rect_ratio(0.3))
            for hit in hits:
                self.enemy.hp -= hit.power


        if self.player.image not in self.player.down:
            hits = pg.sprite.spritecollide(self.player, self.enemy.magic_balls, True, pg.sprite.collide_rect_ratio(0.3))
            for hit in hits:
                if self.mode == "one player":
                    self.player.hp -= hit.power * 25
                elif self.mode == "two players":
                    self.player.hp -= hit.power

        if self.player.hp <= 0:
            self.win = self.enemy
        if self.enemy.hp <= 0:
            self.win = self.player

    def draw(self):
        # Отрисовка интерфейса
        self.screen.blit(self.background, (0, 0))
        self.screen.blit(self.player.image, self.player.rect)
        self.screen.blit(self.enemy.image, self.enemy.rect)
        self.screen.blit(self.foreground, (0, 0))

        if self.player.charge_mode:
            self.screen.blit(self.player.charge_indicator, (self.player.rect.left + 120, self.player.rect.top))

        if self.mode == "two players":
            if self.enemy.charge_mode:
                self.screen.blit(self.enemy.charge_indicator, (self.enemy.rect.left + 120, self.enemy.rect.top))

        if self.enemy.charge_mode:
            self.screen.blit(self.enemy.charge_indicator, (self.enemy.rect.left + 120, self.enemy.rect.top))

        self.player.magic_balls.draw(self.screen)
        self.enemy.magic_balls.draw(self.screen)
        self.screen.blit(text_render(self.gesture), (0, 0))

        pg.draw.rect(self.screen, pg.Color("Black"), (10, 40, 210, 47))
        pg.draw.rect(self.screen, pg.Color("Red"), (15, 45, 200, 36))
        pg.draw.rect(self.screen, pg.Color("Green"), (15, 45, self.player.hp, 36))

        pg.draw.rect(self.screen, pg.Color("Black"), (675, 50, 210, 47))
        pg.draw.rect(self.screen, pg.Color("Red"), (680, 55, 200, 36))
        pg.draw.rect(self.screen, pg.Color("Green"), (680, 55, self.enemy.hp, 36))

        if self.win == self.player:
            text = text_render("ПОБЕДА")
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            text2 = text_render("1-ЫЙ ИГРОК ПОБЕДИЛ")
            text_rect2 = text2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
            self.screen.blit(text2, text_rect2)

        elif self.win == self.enemy:
            text = text_render("ПОБЕДА")
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            text2 = text_render("2-ОЙ ИГРОК ПОБЕДИЛ")
            text_rect2 = text2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
            self.screen.blit(text2, text_rect2)



        pg.display.flip()


if __name__ == "__main__":
    Menu()
