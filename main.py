import pygame
import sys
import os
import math
import random


                                            
           
                                            
NATIVE_WIDTH = 640
NATIVE_HEIGHT = 360
SCALE_FACTOR = 2

SCREEN_WIDTH = NATIVE_WIDTH * SCALE_FACTOR
SCREEN_HEIGHT = NATIVE_HEIGHT * SCALE_FACTOR
FPS = 60

COLOR_BG = (180, 180, 180)
COLOR_PANEL = (212, 208, 200)
COLOR_TEXT = (0, 0, 0)
COLOR_TOOLTIP_BG = (255, 255, 225)
COLOR_BORDER = (128, 128, 128)

pygame.init()

def wrap_text(font, text, max_width):
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if font.size(candidate)[0] <= max_width:
            current = candidate
            continue
        if current:
            lines.append(current)
            current = word
        else:
            chunk = ""
            for ch in word:
                candidate = chunk + ch
                if font.size(candidate)[0] <= max_width:
                    chunk = candidate
                else:
                    if chunk:
                        lines.append(chunk)
                    chunk = ch
            current = chunk
    if current:
        lines.append(current)
    return lines or [text]


                                            
                       
                                            
class Card:
    def __init__(self, name, cost, effect_type, value, desc, image_file, display_name=None, display_desc=None):
        self.name = name
        self.cost = cost
        self.type = effect_type
        self.value = value
        self.desc = desc
        self.display_name = display_name or name
        self.display_desc = display_desc or desc
        self.image_file = image_file

        self.width = 80
        self.height = 112
        self.base_x = 0
        self.base_y = 250
        self.rect = pygame.Rect(0, 0, self.width, self.height)

        self.is_hovered = False
        self.is_dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0

        self.is_discarding = False
        self.target_x = 0
        self.target_y = 0

        base_path = os.path.dirname(__file__)
        assets_path = os.path.join(base_path, "assets")
        try:
            self.img_orig = pygame.image.load(os.path.join(assets_path, image_file)).convert_alpha()
            self.img_orig = pygame.transform.scale(self.img_orig, (self.width, self.height))
        except:
            self.img_orig = None

    def update(self, mouse_pos, mouse_pressed, is_active_hover):
        if self.is_discarding: return "DISCARDING"

        mx = mouse_pos[0] // SCALE_FACTOR
        my = mouse_pos[1] // SCALE_FACTOR

        if self.is_dragging:
            if not mouse_pressed[0]:
                self.is_dragging = False
                return "RELEASE"
            self.rect.x = mx - self.drag_offset_x
            self.rect.y = my - self.drag_offset_y
            return "DRAGGING"

                        
        target_x = self.base_x
        target_y = self.base_y - 20 if is_active_hover else self.base_y

        if is_active_hover:
            self.is_hovered = True
            if mouse_pressed[0]:
                self.is_dragging = True
                self.drag_offset_x = mx - self.rect.x
                self.drag_offset_y = my - self.rect.y
                return "START_DRAG"
        else:
            self.is_hovered = False

                                             
        dx = target_x - self.rect.x
        dy = target_y - self.rect.y
        if abs(dx) > 0: self.rect.x += int(dx * 0.2) or (1 if dx > 0 else -1)
        if abs(dy) > 0: self.rect.y += int(dy * 0.2) or (1 if dy > 0 else -1)

        return "IDLE"

    def start_discard_animation(self, target_pos):
        self.is_discarding = True
        self.target_x, self.target_y = target_pos

    def update_animation(self):
        if not self.is_discarding: return "DONE"
        self.rect.x += (self.target_x - self.rect.x) * 0.15
        self.rect.y += (self.target_y - self.rect.y) * 0.15
        self.width = max(10, int(self.width * 0.85))
        self.height = max(14, int(self.height * 0.85))
        self.rect.width = self.width
        self.rect.height = self.height
        if abs(self.rect.x - self.target_x) < 5 and self.width <= 15:
            return "DONE"
        return "ANIMATING"

    def draw(self, screen, font):
        if not hasattr(self, 'cost_font'):
            self.cost_font = pygame.font.Font(None, 22)
            self.cost_font.set_bold(True)

        hx = int(self.rect.x * SCALE_FACTOR)
        hy = int(self.rect.y * SCALE_FACTOR)
        hw = int(self.rect.width * SCALE_FACTOR)
        hh = int(self.rect.height * SCALE_FACTOR)

        if self.img_orig:
            scaled_img = pygame.transform.scale(self.img_orig, (hw, hh))
            screen.blit(scaled_img, (hx, hy))
            pygame.draw.rect(screen, (50, 50, 50), (hx, hy, hw, hh), 2, border_radius=8)
            if self.is_hovered and not self.is_discarding:
                pygame.draw.rect(screen, (255, 235, 50), (hx, hy, hw, hh), 4, border_radius=8)
        else:
            pygame.draw.rect(screen, (200, 200, 200), (hx, hy, hw, hh))

        if not self.is_discarding:
            COLOR_BLACK = (0, 0, 0)
            COLOR_WHITE = (255, 255, 255)

            name_bg = font.render(self.display_name, True, COLOR_WHITE)
            name_txt = font.render(self.display_name, True, COLOR_BLACK)
            screen.blit(name_bg, (hx + 9, hy + 9))
            screen.blit(name_txt, (hx + 8, hy + 8))

            cost_bg = self.cost_font.render(str(self.cost), True, COLOR_BLACK)
            cost_txt = self.cost_font.render(str(self.cost), True, COLOR_WHITE)
            cost_width = cost_txt.get_width()
            cost_x = hx + hw - cost_width - 14

            screen.blit(cost_bg, (cost_x + 1, hy + 6))
            screen.blit(cost_txt, (cost_x, hy + 5))

    def draw_tooltip_high_res(self, screen, font, mouse_pos):
        if self.is_discarding: return
        mx, my = mouse_pos[0], mouse_pos[1]
        lines = wrap_text(font, f"{self.display_name}: {self.display_desc}", 360)
        line_surfs = [font.render(line, True, (0, 0, 0)) for line in lines]
        tw = max(s.get_width() for s in line_surfs) + 20
        th = len(line_surfs) * (font.get_height() + 2) + 16
        tx, ty = mx + 16, my - 30
        if tx + tw > SCREEN_WIDTH: tx = mx - tw - 16
        if ty + th > SCREEN_HEIGHT: ty = SCREEN_HEIGHT - th - 8
        if ty < 8: ty = 8
        pygame.draw.rect(screen, (255, 255, 225), (tx, ty, tw, th))
        pygame.draw.rect(screen, (0, 0, 0), (tx, ty, tw, th), 1)
        for i, surf in enumerate(line_surfs):
            screen.blit(surf, (tx + 10, ty + 8 + i * (font.get_height() + 2)))


                                            
         
                                            
                                  
MONSTER_DB = {
    "mob_bug": {
        "name": "Syntax Error", "hp": 45, "image": "mob_slacker.png",
        "intents": ["Attack", "Defend"], "trait": "No special trait. A basic bug that attacks or defends."
    },
    "boss_final": {
        "name": "COMP9001_Final_Boss.exe", "hp": 150, "image": "boss_final.png",
        "intents": ["Heavy_Attack", "Buff", "Attack"], "trait": "Final boss. Uses heavier attacks and occasional buffs."
    },

                                            
    "mob_mosquito": {
        "name": "Anopheles_Bug.exe",
        "hp": 50,
        "image": "mob_mosquito.png",
        "intents": ["Attack"],          
        "trait": "Blood Drain: heals for HP damage dealt. If its attack is fully blocked by Shield, it takes 10 backlash damage."
    },

                                      
    "mob_slacker": {
        "name": "Loafing_Process.pid",
        "hp": 200,
        "image": "mob_moyu.png",
        "intents": ["Attack", "Buff", "Idle_Immune"],
        "trait": "Cycles through two normal turns, one setup buff turn, then one immune attack turn for 17-23 damage."
    },

                                   
    "mob_internet": {
        "name": "Ethernet_Overload",
        "hp": 240,
        "image": "mob_internet.png",
        "intents": ["Attack", "Defend"],
        "trait": "Network Retry: the first card played against it each turn is cast twice."
    }
}

MONSTER_DB.pop("mob_leak", None)
MONSTER_DB["mob_bug"]["trait"] = "No special trait. A basic bug that attacks or defends."
MONSTER_DB["boss_final"]["trait"] = "Final boss. Uses heavier attacks and occasional buffs."
MONSTER_DB["mob_mosquito"]["trait"] = (
    "Blood Drain: heals for HP damage dealt. If its attack is fully blocked by Shield, "
    "it takes 10 backlash damage."
)
MONSTER_DB["mob_slacker"]["trait"] = (
    "Cycles through two normal turns, one setup buff turn, "
    "then one immune attack turn for 17-23 damage."
)
MONSTER_DB["mob_internet"]["trait"] = "Network Retry: the first card played against it each turn is cast twice."
MONSTER_DB["mob_unlucky"] = {
    "name": "Unlucky",
    "hp": 70,
    "image": "mob_unlucky.png",
    "intents": ["Attack"],
    "trait": "Attacks for 6-8 damage and adds a Garbage Draft to your hand when it attacks."
}
MONSTER_DB["mob_play"] = {
    "name": "Play.exe",
    "hp": 200,
    "image": "mob_play.png",
    "intents": ["Attack", "Buff"],
    "trait": "Can buff itself so your next successfully played card has no effect."
}
MONSTER_DB["mob_homelander"] = {
    "name": "Homelander",
    "hp": 300,
    "image": "mob_homelander.png",
    "intents": ["Heavy_Attack", "Defend"],
    "trait": "Cycles between high attacks and high shields, but flees when below half HP."
}


class Monster:
    def __init__(self, monster_id, box_x, box_y, box_w, box_h):
        self.hitbox_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        self.id = monster_id
        data = MONSTER_DB.get(monster_id, MONSTER_DB["boss_final"])
        self.name = data["name"]
        self.hp = data["hp"]
        self.max_hp = data["hp"]
        self.intent_pool = data["intents"]
        self.current_intent = ""
        self.intent_value = 0
        self.display_hp = float(self.hp)
        self.shield = 0                 
        self.display_hp = float(self.hp)
        self.slacker_immune_turn = True
        self.slacker_phase = 0
        self.homelander_phase = 0

        try:
            base_path = os.path.dirname(__file__)
            self.image = pygame.image.load(os.path.join(base_path, "assets", data["image"])).convert_alpha()
        except:
            self.image = pygame.Surface((80, 80))
            self.image.fill((150, 50, 50))

        self.rect = self.image.get_rect(center=self.hitbox_rect.center)
        self.float_timer = 0.0
        self.plan_next_turn()

    def plan_next_turn(self):
        if self.id == "mob_slacker":
            phase = self.slacker_phase % 4
            if phase in [0, 1]:
                self.current_intent = "Attack"
                self.intent_value = random.randint(5, 10)
                self.slacker_immune_turn = False
            elif phase == 2:
                self.current_intent = "Buff"
                self.intent_value = 0
                self.slacker_immune_turn = False
            else:
                self.current_intent = "Idle_Immune"
                self.intent_value = random.randint(17, 23)
                self.slacker_immune_turn = True
            self.slacker_phase += 1
            return

        if self.id == "mob_homelander":
            self.current_intent = "Heavy_Attack" if self.homelander_phase % 2 == 0 else "Defend"
            self.intent_value = random.randint(20, 25)
            self.homelander_phase += 1
            return

        self.current_intent = random.choice(self.intent_pool)
        if self.current_intent == "Attack":
            if self.id == "mob_unlucky":
                self.intent_value = random.randint(6, 8)
            elif self.id == "mob_mosquito":
                self.intent_value = random.randint(4, 8)
            else:
                self.intent_value = random.randint(5, 10)
        elif self.current_intent == "Heavy_Attack":
            self.intent_value = random.randint(15, 25)
        elif self.current_intent == "Defend":
            self.intent_value = random.randint(8, 15)
        else:
            self.intent_value = 0

    def update(self):
        self.float_timer += 0.05
        self.rect.centery = self.hitbox_rect.centery + math.sin(self.float_timer) * 6

                                          
    def draw_status_ui(self, screen, font_high_res, engine, mouse_pos):
        """🔥 高清静态版：追加意图图标与悬停显示"""
        multi_monster = len(getattr(engine, "monsters", [])) > 1
        bar_w = 128 if multi_monster else 220
        bar_x = int(self.hitbox_rect.centerx * SCALE_FACTOR - bar_w // 2)
        bar_y = 175
        bar_h = 12

        if not hasattr(self, 'display_hp'):
            self.display_hp = float(self.hp)
        self.display_hp += (self.hp - self.display_hp) * 0.1

        hp_ratio = max(0.0, min(1.0, self.hp / self.max_hp))
        lerp_ratio = max(0.0, min(1.0, self.display_hp / self.max_hp))

        pygame.draw.rect(screen, (30, 30, 30), (bar_x, bar_y, bar_w, bar_h))
        pygame.draw.rect(screen, (0, 0, 0), (bar_x, bar_y, bar_w, bar_h), 2)
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, int(bar_w * lerp_ratio), bar_h))
        color_hp = (230, 50, 50) if hp_ratio > 0.3 else (230, 50, 50)
        pygame.draw.rect(screen, color_hp, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))

        font_name = engine.get_font(12 if multi_monster else 15, bold=True) if hasattr(engine, "get_font") else pygame.font.Font(None, 12 if multi_monster else 15)
        name_text = self.name
        if multi_monster and len(name_text) > 18:
            name_text = name_text[:17] + "."

        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            name_outline = font_name.render(name_text, True, (0, 0, 0))
            screen.blit(name_outline, (bar_x + dx, bar_y - 22 + dy))
        name_surf = font_name.render(name_text, True, (255, 255, 255))
        screen.blit(name_surf, (bar_x, bar_y - 22))

        font_stats = engine.get_font(13, bold=True) if hasattr(engine, "get_font") else pygame.font.Font(None, 13)
        m_shield = getattr(self, 'shield', 0)
        shield_label = engine.t("Shield") if hasattr(engine, "t") else "Shield"
        stats_text = f"HP: {self.hp}/{self.max_hp}   [{shield_label}: {m_shield}]"
        if multi_monster:
            stats_text = f"HP: {self.hp}/{self.max_hp}  S:{m_shield}"

        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            stats_outline = font_stats.render(stats_text, True, (0, 0, 0))
            screen.blit(stats_outline, (bar_x + dx, bar_y + bar_h + 4 + dy))
        stats_surf = font_stats.render(stats_text, True, (200, 225, 255))
        screen.blit(stats_surf, (bar_x, bar_y + bar_h + 4))

                                                          
        icon_x = bar_x + bar_w + 10
        icon_y = bar_y - 5

        current_icon = None
        intent_text = ""
        show_value = False

        if "Attack" in self.current_intent:
            current_icon = getattr(engine, 'icon_atk', None)
            intent_text = engine.t("Attacking for {value} DMG.", value=self.intent_value) if hasattr(engine, "t") else f"Attacking for {self.intent_value} DMG."
            show_value = True
        elif "Defend" in self.current_intent:
            current_icon = getattr(engine, 'icon_def', None)
            intent_text = engine.t("Defending for {value} Shield.", value=self.intent_value) if hasattr(engine, "t") else f"Defending for {self.intent_value} Shield."
            show_value = True
        elif self.current_intent == "Buff" or self.current_intent == "Idle_Immune":
            current_icon = getattr(engine, 'icon_buff', None)
            intent_text = engine.t("Buff: Immune to damage this turn!") if self.current_intent == "Idle_Immune" else engine.t("Buff: Gaining strength.")
        elif self.current_intent == "Debuff":
            current_icon = getattr(engine, 'icon_debuff', None)
            intent_text = engine.t("Debuff: Applying a negative effect to you.")

        if current_icon:
            icon_rect = current_icon.get_rect(topleft=(icon_x, icon_y))
            screen.blit(current_icon, icon_rect)

            if show_value:
                val_surf = font_high_res.render(str(self.intent_value), True,
                                                (255, 100, 100) if "Attack" in self.current_intent else (100, 200,
                                                                                                         255))
                screen.blit(val_surf, (icon_rect.right + 8, icon_rect.centery - val_surf.get_height() // 2))

            if icon_rect.collidepoint(mouse_pos):
                font_tooltip = engine.get_font(14, bold=True) if hasattr(engine, "get_font") else pygame.font.Font(None, 14)
                engine.draw_9_slice_bubble(screen, intent_text, font_tooltip, mouse_pos[0] + 15, mouse_pos[1] - 10,
                                           alpha=230)

    def draw_art(self, surface):
        offset_x = 0
        offset_y = 0

                      
        if hasattr(self, 'hit_shake') and self.hit_shake > 1:
            import random
            offset_x = random.randint(-int(self.hit_shake), int(self.hit_shake))
            offset_y = random.randint(-int(self.hit_shake), int(self.hit_shake))
            if not hasattr(self, 'death_timer') or self.death_timer <= 0:
                self.hit_shake *= 0.8

                  
        draw_rect = self.rect.move(offset_x, offset_y)

        if hasattr(self, 'death_timer') and self.death_timer > 0:
                                   
            alpha = max(0, min(255, int((self.death_timer / 60.0) * 255)))
            self.image.set_alpha(alpha)
        else:
            self.image.set_alpha(255)                

                     
        surface.blit(self.image, draw_rect)

                                
        if hasattr(self, 'hit_flash') and self.hit_flash > 0:
            flash_surf = self.image.copy()
                                                  
            flash_surf.fill((180, 180, 180), special_flags=pygame.BLEND_RGB_ADD)
            surface.blit(flash_surf, draw_rect)
            self.hit_flash -= 1

    def draw_text_high_res(self, screen, font):
        hx = self.hitbox_rect.x * SCALE_FACTOR
        hy = self.hitbox_rect.y * SCALE_FACTOR
        name_txt = font.render(f" {self.name}", True, COLOR_TEXT)
        screen.blit(name_txt, (hx + 8, hy - 28))
        hp_txt = font.render(f"HP: {self.hp}/{self.max_hp}", True, (200, 0, 0))
        screen.blit(hp_txt, (hx + 20, hy + 20))

        intent_color = (200, 50, 50) if "Attack" in self.current_intent else (50, 50, 200)
        intent_text = f"Intent: {self.current_intent}"
        if self.intent_value > 0:
            intent_text += f" ({self.intent_value})"
        intent_surf = font.render(intent_text, True, intent_color)
        screen.blit(intent_surf, (hx + 20, hy - 50))


                                            
           
                                            
                                            
                           
                                            
                                            
                              
                                            
class GameEngine:
    def __init__(self):
        self.native_surf = pygame.Surface((NATIVE_WIDTH, NATIVE_HEIGHT))
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Project: DDL (COMP9001)")
        self.clock = pygame.time.Clock()

        self.language = "EN"
        self.font_name = "Arial"
        self.zh_font_path = self.find_zh_font()
        self.font_high_res = self.get_font(13, bold=True)
        self.init_localization()

                 
        pygame.mixer.init()
        self.current_bgm = ""
        self.load_assets()

                     
        self.game_state = "TITLE_SCREEN"                
        self.previous_state = "TITLE_SCREEN"

                
        self.current_stage = 1
        self.max_stages = 15
        self.map_choices = []                 

              
        self.hp = 100
        self.display_hp = 100.0
        self.shield = 0
        self.energy = 3
        self.max_energy = 3
        self.next_turn_energy_buff = 0

        self.hand_cards = []
        self.discard_pile = []
        self.animating_cards = []
        self.reward_cards = []
        self.reward_context = "COMBAT"
        self.monsters = []
        self.monster = None
        self.discard_view_open = False
        self.draw_pile_view_open = False
        self.active_bubbles = []
        self.mis_anim = "idle"
        self.mis_anim_until = 0
        self.last_mis_anim = None
        self.blackout_alpha = 0
        self.blackout_reason = None
        self.blackout_timer = 0
        self.current_node_type = None
        self.victory_sequence_started = False

        self.enemy_fsm_stage = "IDLE"
        self.enemy_action_timer = 0
        self.enemy_action_queue = []
        self.enemy_action_index = 0
        self.player_next_card_invalid = False
        self.shake_amount = 0
        self.shake_decay = 0.8
        self.flash_timer = 0

                           
                                    
        self.card_db = {
                                  
            "card1.png": ("Rough Draft", 1, "Attack", 10, "Deal 10 DMG."),
            "card2.png": ("Basic Layout", 1, "Defense", 8, "Gain 8 Shield."),
            "card3.png": ("Quick Skim", 1, "Utility", 0, "Draw 2 cards."),
            "card4.png": ("Advance Outline", 1, "Utility", 0, "Gain 2 Energy next turn."),
            "card5.png": ("Espresso Shot", 0, "Utility", 0, "Lose 10 HP. Gain 2 Energy."),

                                             
            "card6.png": ("Logical Loop", 2, "Attack", 0, "Deal DMG equal to your Shield."),
            "card7.png": ("Plagiarism Check", 1, "Defense", 0, "Gain 5 Thorns (Reflect DMG)."),
            "card8.png": ("Full Citations", 2, "Defense", 0, "Gain Shield equal to 30% of your HP."),

                                                 
            "card9.png": ("Midnight Deletion", 2, "Attack", 40, "Lose half your HP! Deal 40 DMG."),
            "card10.png": ("DDL Countdown", 1, "Attack", 0, "Deal 10 + missing HP / 10 DMG."),
            "card11.png": ("Final Push", 2, "Utility", 0, "Panic shield! Gain 999 Shield this turn. Set HP to 1."),

                                            
            "card12.png": ("Garbage Draft", 99, "Status", 0, "Unplayable. Absolute garbage."),
            "card13.png": ("Word Count Padding", 1, "Attack", 17, "Deal 17 DMG. Add 2 Garbage Drafts to hand."),
            "card14.png": ("Logic Refactoring", 1, "Utility", 0,
                           "Exhaust all Garbage Drafts. Gain 7 Shield & draw 1 per card."),
            "card15.png": ("Final Thesis", 3, "Attack", 0, "Deal 25 DMG per Garbage Draft in hand. Exhaust them.")
        }

                       
        self.master_deck = []
        self.reset_master_deck()

                              
        self.first_card_played_this_turn = False                     
        self.slacker_immune_turn = True                    

    def find_zh_font(self):
        candidates = [
            r"C:\Windows\Fonts\msyh.ttc",
            r"C:\Windows\Fonts\msyhbd.ttc",
            r"C:\Windows\Fonts\simhei.ttf",
            r"C:\Windows\Fonts\simsun.ttc",
            r"C:\Windows\Fonts\Deng.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                return path
        return None

    def get_font(self, size, bold=False):
        size = int(size)
        if self.language == "ZH" and self.zh_font_path and os.path.exists(self.zh_font_path):
            font = pygame.font.Font(self.zh_font_path, size)
            font.set_bold(bool(bold))
            return font
        for font_name in ("Arial", "Microsoft YaHei", "SimHei"):
            try:
                return pygame.font.SysFont(font_name, size, bold=bool(bold))
            except (TypeError, OSError):
                continue
        font = pygame.font.Font(None, size)
        font.set_bold(bool(bold))
        return font

    def get_mono_font(self, size, bold=False):
        size = int(size)
        if self.language == "ZH" and self.zh_font_path and os.path.exists(self.zh_font_path):
            font = pygame.font.Font(self.zh_font_path, size)
            font.set_bold(bool(bold))
            return font
        for font_name in ("Courier New", "Consolas", "Arial"):
            try:
                return pygame.font.SysFont(font_name, size, bold=bool(bold))
            except (TypeError, OSError):
                continue
        font = pygame.font.Font(None, size)
        font.set_bold(bool(bold))
        return font

    def init_localization(self):
        self.ui_zh = {
            "START GAME": "开始游戏",
            "LANGUAGE: EN": "语言：英文",
            "LANGUAGE: ZH": "语言：中文",
            "EXIT": "退出",
            "INITIALIZING SYSTEM": "系统初始化中",
            "Regular Task": "普通任务",
            "Midterm Exam": "期中考试",
            "Final Project": "最终项目",
            "Coffee Break": "咖啡休息",
            "Hidden Resource": "隐藏资源",
            "Shield": "护盾",
            "Focus": "专注",
            "Trash Bin": "弃牌堆",
            "DISCARD PILE": "弃牌堆",
            "DRAW PILE": "抽牌堆",
            "Click anywhere outside the Trash Bin to close.": "点击弃牌堆外任意位置关闭。",
            "Click anywhere outside mis.glasses to close.": "点击眼镜娘外任意位置关闭。",
            "No discarded cards yet.": "还没有弃牌。",
            "No cards in draw pile.": "抽牌堆里没有牌。",
            "SKIP": "跳过",
            "CHOOSE A CARD TO ADD TO YOUR DECK": "选择一张牌加入牌组",
            "LEAVE (Proceed)": "离开（继续）",
            "FATAL ERROR: DDL FAILED": "严重错误：DDL 失败",
            "REBOOT SYSTEM": "重启系统",
            "SYSTEM PAUSED": "系统暂停",
            "RESUME": "继续",
            "RETURN TO TITLE": "返回标题",
            "MENU": "菜单",
            "EVENT ROOM": "事件房间",
            "CHEST ROOM": "资源房间",
            "Attacking for {value} DMG.": "即将造成 {value} 点伤害。",
            "Defending for {value} Shield.": "即将获得 {value} 点护盾。",
            "Buff: Immune to damage this turn!": "增益：本回合免疫伤害。",
            "Buff: Gaining strength.": "增益：正在强化。",
            "Debuff: Applying a negative effect to you.": "减益：即将施加负面效果。",
        }
        self.dialogue_zh = {
            "Oh! You're here. Your DDL is in {days} days. I'm your AI assistant, mis.glasses. Are you ready to start chasing this due?": "哦！你来啦，距离你的 DDL 还有 {days} 天。我是你的 AI 助手 mis.glasses，你准备好开始赶 due 了吗？",
            "Another task down. {days} days until the final.": "又完成一个任务。距离 final 还有 {days} 天。",
            "Unused Focus recovered 5 stress.": "剩余精力让压力恢复了 5 点。",
            "Hey, let's enjoy coffee together! Stress relieved by 20.": "hey，让我们一起享用咖啡！（压力缓解20点）",
            "I found some archived resources. Pick one card.": "我找到了一些存档资源。选一张牌吧。",
            "Your next card fizzled out!": "你的下一张牌失效了！",
            "Unlucky slipped a Garbage Draft into your hand.": "Unlucky 往你的手牌里塞了一张废稿。",
            "Play.exe is distracting you. Your next card will fail.": "Play.exe 正在干扰你。你的下一张牌会失效。",
            "Oh, that coward ran away.": "哦，那个胆小鬼逃跑了",
            "take me back back home~~": "take me back back home~~",
            "Congratulations, you finished your final exam. Have an elegant holiday~": "恭喜你，完成了你的期末考试，要度过一个优雅的假期哦~",
            "Let's tackle this task together. I've got your back!": "我们一起处理这个任务。我会帮你的！",
            "Wait, let me organize your notes! (Shuffling...)": "等一下，我整理一下你的笔记！（洗牌中）",
            "Shield Blocked! Mosquito suffers backlash!": "护盾挡住了！蚊子受到反噬！",
            "Glug... Mosquito drained our energy!": "咕噜……蚊子吸走了我们的精力！",
            "System failure... We'll do better next time.": "系统失败……下次我们会做得更好。",
            "No cards to play? Stay focused!": "没牌可出了？保持专注！",
            "Shields up! You can't break my focus!": "护盾启动！别想打断我的专注！",
            "Low stress! (+1 Energy)": "压力较低！（+1 精力）",
            "I'm gonna slack off now~": "我要开始摸鱼了～",
            "Time to push commits! Prepare yourself!": "该推提交了！准备好！",
            "I can't play this right now...": "现在不能打出这张牌……",
            "Network Retry! Double Cast!!": "网络重试！双重施放！！",
            "Deleted everything! Sacrificed HP!": "全部删除！牺牲生命值！",
            "Thesis detonated! Burned {count} drafts!": "论文引爆！烧掉 {count} 份草稿！",
            "He's slacking off... Damage Immune!": "它正在摸鱼……伤害免疫！",
            "Armor scratched! No real damage!": "只刮到了护甲！没有实际伤害！",
            "Armor broken!!": "护甲破裂！！",
            "Stress {stress}%: Adrenaline! (+{value} Shield)": "压力 {stress}%：肾上腺素！（+{value} 护盾）",
            "Stress {stress}%: Panic Focus! (Draw 1 card)": "压力 {stress}%：恐慌专注！（抽 1 张牌）",
            "Plagiarism check active! Thorns up!": "查重启动！荆棘提升！",
            "Plagiarism Check reflected {value} damage.": "查重检测反弹了 {value} 点伤害。",
            "FINAL PUSH!! 999 SHIELD!!": "最终冲刺！！999 护盾！！",
            "Let me review your project architecture...": "让我检查一下你的项目架构……",
            "This draft is completely off-topic! REDO IT BEFORE MIDNIGHT!!": "这份草稿完全跑题！午夜前重写！！",
            "Pay attention to your syntax errors here.": "注意这里的语法错误。",
            "According to Section 4.2 of the USYD Academic Handbook...": "根据 USYD 学术手册第 4.2 条……",
        }
        self.card_zh = {
            "Rough Draft": ("粗糙草稿", "造成 10 点伤害。"),
            "Basic Layout": ("基础布局", "获得 8 点护盾。"),
            "Quick Skim": ("快速略读", "抽 2 张牌。"),
            "Advance Outline": ("提前列纲", "下回合获得 2 点精力。"),
            "Espresso Shot": ("浓缩咖啡", "失去 10 点生命。获得 2 点精力。"),
            "Logical Loop": ("逻辑循环", "造成等同于你当前护盾的伤害。"),
            "Plagiarism Check": ("查重检测", "获得 5 点荆棘（反伤）。"),
            "Full Citations": ("完整引用", "获得等同于当前生命值 30% 的护盾。"),
            "Midnight Deletion": ("午夜删除", "失去一半生命！造成 40 点伤害。"),
            "DDL Countdown": ("DDL 倒计时", "造成 10 + 已损失生命值 / 10 的伤害。"),
            "Final Push": ("最终冲刺", "本回合获得 999 点护盾，并把 HP 变为 1。"),
            "Garbage Draft": ("废稿", "无法打出。彻底的废稿。"),
            "Word Count Padding": ("字数填充", "造成 17 点伤害。将 2 张废稿加入手牌。"),
            "Logic Refactoring": ("逻辑重构", "消耗所有废稿。每张获得 7 护盾并抽 1 张牌。"),
            "Final Thesis": ("最终论文", "手牌中每张废稿造成 25 点伤害，并消耗它们。"),
        }
        self.monster_trait_zh = {
            "mob_bug": "无特殊特性。基础怪物，会攻击或防御。",
            "boss_final": "最终 Boss。会使用更重的攻击，并偶尔强化。",
            "mob_mosquito": "吸血：根据造成的生命伤害回血。若攻击被护盾完全挡住，则受到 10 点反噬伤害。",
            "mob_slacker": "每过两个普通回合，会花一回合准备摸鱼，下一回合无敌并造成 17-23 点伤害。",
            "mob_internet": "网络重试：每回合第一张打向它的牌会施放两次。",
            "mob_unlucky": "攻击造成 6-8 点伤害，并往你的手牌里塞入一张废稿。",
            "mob_play": "会给自己上干扰 buff，让你下一张成功打出的牌失效。",
            "mob_homelander": "高攻高防循环，但低于半血会逃跑。",
        }

    def t(self, text, **kwargs):
        template = self.ui_zh.get(text, text) if self.language == "ZH" else text
        return template.format(**kwargs) if kwargs else template

    def td(self, text, **kwargs):
        template = self.dialogue_zh.get(text, text) if self.language == "ZH" else text
        return template.format(**kwargs) if kwargs else template

    def localize_card(self, name, desc):
        if self.language == "ZH" and name in self.card_zh:
            return self.card_zh[name]
        return name, desc

    def localize_monster_trait(self, monster_id):
        if self.language == "ZH":
            return self.monster_trait_zh.get(monster_id, "无特殊特性。")
        return MONSTER_DB.get(monster_id, {}).get("trait", "No special trait.")

    def create_card(self, name, cost, card_type, value, desc, image_file):
        display_name, display_desc = self.localize_card(name, desc)
        return Card(name, cost, card_type, value, desc, image_file, display_name, display_desc)

    def add_garbage_draft_to_hand(self):
        for img, data in self.card_db.items():
            if data[0] == "Garbage Draft":
                new_trash = self.create_card(data[0], data[1], data[2], data[3], data[4], img)
                new_trash.rect.x, new_trash.rect.y = -80, 250
                self.hand_cards.append(new_trash)
                self.realign_hand()
                return

    def recover_hp(self, amount, announce_sway=True):
        old_hp = self.hp
        self.hp = min(100, self.hp + amount)
        if announce_sway and self.hp > old_hp and self.hp >= 60:
            self.trigger_mis_anim("sway", duration=2200)
            self.push_new_dialogue("take me back back home~~")

    def get_stress_passive_text(self):
        stress = 100 - self.hp
        if self.language == "ZH":
            if 0 <= stress <= 30:
                active = "当前生效：低压力，下回合精力 +1。"
            elif 70 <= stress <= 89:
                active = "当前生效：肾上腺素，攻击牌会按伤害值获得护盾。"
            elif 90 <= stress <= 99:
                active = "当前生效：恐慌专注，攻击牌会抽 1 张牌。"
            else:
                active = "当前没有压力强化生效。"
            return f"压力强化：0-30 压力，下回合精力 +1；70-89 压力，攻击变护盾；90-99 压力，攻击抽牌。{active}"
        if 0 <= stress <= 30:
            active = "Active now: low stress, +1 Focus next turn."
        elif 70 <= stress <= 89:
            active = "Active now: Adrenaline, Attack cards gain Shield equal to their damage."
        elif 90 <= stress <= 99:
            active = "Active now: Panic Focus, Attack cards draw 1 card."
        else:
            active = "No stress passive is active right now."
        return ("Stress passives: 0-30 stress gives +1 Focus next turn; 70-89 stress makes Attacks gain "
                "Shield; 90-99 stress makes Attacks draw a card. " + active)

    def toggle_language(self):
        self.language = "ZH" if self.language == "EN" else "EN"
        self.font_name = "Microsoft YaHei" if self.language == "ZH" else "Arial"
        self.font_high_res = self.get_font(13, bold=True)
        for card in self.hand_cards + self.discard_pile + self.animating_cards + self.reward_cards:
            card.display_name, card.display_desc = self.localize_card(card.name, card.desc)

    def reset_master_deck(self):
        """Reset initial deck: Fully English version"""
        self.master_deck.clear()

        def add_initial_card(target_name):
            for img_file, data in self.card_db.items():
                if data[0] == target_name:
                    self.master_deck.append((data[0], data[1], data[2], data[3], data[4], img_file))
                    return

                      
        for _ in range(4): add_initial_card("Rough Draft")
        for _ in range(4): add_initial_card("Basic Layout")
        add_initial_card("Quick Skim")
        add_initial_card("Espresso Shot")

    def get_monster_centers(self, count):
        base_center = (211 + 384 // 2, 52 + 238 // 2)
        if count <= 1:
            return [base_center]
        if count == 2:
            return [(330, 176), (480, 176)]
        return [(410, 180), (310, 180), (510, 180)]

    def spawn_monsters(self, monster_ids):
        centers = self.get_monster_centers(len(monster_ids))
        self.monsters = []
        for monster_id, (center_x, center_y) in zip(monster_ids, centers):
            monster = Monster(monster_id, center_x - 384 // 2, center_y - 238 // 2, 384, 238)
            self.apply_monster_damage_scaling(monster)
            self.monsters.append(monster)
        self.monster = self.monsters[0] if self.monsters else None
        self.first_card_played_this_turn = False

    def apply_monster_damage_scaling(self, monster):
        if monster.intent_value <= 0:
            return
        if "Attack" not in monster.current_intent and monster.current_intent != "Idle_Immune":
            return
        stage = max(1, getattr(self, "current_stage", 1))
        multiplier = 1.15 + (stage - 1) * 0.04
        monster.intent_value = max(1, int(math.ceil(monster.intent_value * multiplier)))

    def get_active_monsters(self):
        return [m for m in self.monsters if m.hp > 0 and getattr(m, "death_timer", 0) <= 0]

    def get_active_monsters_left_to_right(self):
        return sorted(self.get_active_monsters(), key=lambda m: m.hitbox_rect.centerx)

    def refresh_primary_monster(self):
        active_monsters = self.get_active_monsters()
        self.monster = active_monsters[0] if active_monsters else (self.monsters[0] if self.monsters else None)

    def find_target_monster(self, rect):
        for monster in reversed(self.get_active_monsters()):
            if rect.colliderect(monster.rect):
                return monster
        return None

    def play_bgm(self, bgm_path):
        """音乐无缝切换引擎"""
        if not bgm_path or not os.path.exists(bgm_path): return
        if self.current_bgm == bgm_path: return
        self.current_bgm = bgm_path
        pygame.mixer.music.load(bgm_path)
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)

                                                 
    def generate_map_choices(self):
        """生成随机关卡，占位符设计"""
        self.map_choices.clear()

                                
        if self.current_stage == self.max_stages:
            self.map_choices = ["BOSS"]
            return

                                  
        if self.current_stage == 7:
            self.map_choices = ["CHEST"]
            return

        pool = ["COMBAT", "COMBAT", "COMBAT", "COMBAT", "EVENT", "EVENT", "ELITE"]
        self.map_choices.append(random.choice(pool))
        self.map_choices.append(random.choice(pool))

    def start_node(self, node_type):
        """进入选定的节点"""
        self.current_node_type = node_type
        if node_type == "COMBAT":
                                     
            regular_mobs = ["mob_bug", "mob_mosquito", "mob_slacker", "mob_internet"]
            chosen_mob = random.choice(regular_mobs)
            chosen_mobs = ["mob_mosquito", "mob_mosquito", "mob_mosquito"] if chosen_mob == "mob_mosquito" else [chosen_mob]

            self.spawn_monsters(chosen_mobs)
            self.start_combat_stage()
        elif node_type == "ELITE":
            elite_encounters = [
                ["mob_unlucky", "mob_unlucky"],
                ["mob_play"],
                ["mob_homelander"],
            ]
            self.spawn_monsters(random.choice(elite_encounters))
            self.start_combat_stage()
        elif node_type == "BOSS":
            self.spawn_monsters(["boss_final"])        
            self.start_combat_stage()
        elif node_type == "EVENT":
            self.recover_hp(20)
            self.push_new_dialogue("Hey, let's enjoy coffee together! Stress relieved by 20.")
            self.current_stage += 1
            self.generate_map_choices()
            self.game_state = "MAP_CHOICE"
        elif node_type == "CHEST":
            self.generate_card_rewards()
            self.reward_context = "CHEST"
            self.game_state = "REWARD"
            self.push_new_dialogue("I found some archived resources. Pick one card.")

                                                
    def start_combat_stage(self):
        self.game_state = "COMBAT"
        self.play_bgm(self.bgm_combat)

        self.victory_sequence_started = False
        self.blackout_alpha = 0
        self.blackout_reason = None
        self.enemy_fsm_stage = "IDLE"
        self.enemy_action_queue = []
        self.enemy_action_index = 0
        self.player_next_card_invalid = False
        self.discard_view_open = False
        self.draw_pile_view_open = False
        self.shield = 0
        self.thorns = 0
        self.next_turn_energy_buff = 0
        self.energy = self.max_energy

        self.hand_cards.clear()
        self.discard_pile.clear()
        self.animating_cards.clear()
        self.active_bubbles.clear()        

        self.draw_pile = []
        for (c_name, c_cost, c_type, c_val, c_desc, img_file) in self.master_deck:
            self.draw_pile.append(self.create_card(c_name, c_cost, c_type, c_val, c_desc, img_file))

        random.shuffle(self.draw_pile)
        self.draw_cards(5)

                     
        self.push_new_dialogue("Let's tackle this task together. I've got your back!")

    def generate_card_rewards(self):
        self.reward_cards.clear()
                                          
        valid_pool = [(img, data) for img, data in self.card_db.items() if data[2] != "Status"]

                                 
        blueprints = random.sample(valid_pool, min(3, len(valid_pool)))
        reward_centers = [(310, 180), (410, 180), (510, 180)]
        for i, (img_file, (c_name, c_cost, c_type, c_val, c_desc)) in enumerate(blueprints):
            card = self.create_card(c_name, c_cost, c_type, c_val, c_desc, img_file)
            center_x, center_y = reward_centers[i]
            card.base_x = center_x - card.width // 2
            card.base_y = center_y - card.height // 2
            card.rect.x = card.base_x
            card.rect.y = card.base_y
            self.reward_cards.append(card)

    def finish_reward_screen(self):
        if self.reward_context == "INTRO":
            self.reward_context = "COMBAT"
            self.start_node("COMBAT")
        else:
            self.current_stage += 1
            self.generate_map_choices()
            self.game_state = "MAP_CHOICE"
            self.play_bgm(self.bgm_menu)

    def draw_cards(self, num):
        import random
        if len(self.draw_pile) < num and self.discard_pile:
            self.push_new_dialogue("Wait, let me organize your notes! (Shuffling...)")
            self.draw_pile.extend(self.discard_pile)
            self.discard_pile.clear()
            random.shuffle(self.draw_pile)
        for _ in range(num):
            if not self.draw_pile:
                if self.discard_pile:
                    self.push_new_dialogue("Wait, let me organize your notes! (Shuffling...)")
                    self.draw_pile.extend(self.discard_pile)
                    self.discard_pile.clear()
                    random.shuffle(self.draw_pile)
                else:
                    break

            item = self.draw_pile.pop()
            if isinstance(item, Card):
                new_card = item
                new_card.is_discarding = False
                new_card.width, new_card.height = 80, 112
                new_card.rect.width, new_card.rect.height = 80, 112
            else:
                new_card = self.create_card(item[0], item[1], item[2], item[3], item[4], item[5])

            new_card.rect.x, new_card.rect.y = -80, 250
            self.hand_cards.append(new_card)
        self.realign_hand()

    def realign_hand(self):
        num_cards = len(self.hand_cards)
        if num_cards == 0: return
        center_x = 420
        max_hand_width = 400
        card_spacing = 0 if num_cards == 1 else min(52, (max_hand_width - 80) // (num_cards - 1))
        total_width = (num_cards - 1) * card_spacing + 80
        start_x = center_x - (total_width // 2)
        for i, card in enumerate(self.hand_cards):
            card.base_x = start_x + (i * card_spacing)

                                                     
    def load_assets(self):
        base_path = os.path.dirname(__file__)
        assets_path = os.path.join(base_path, "assets")

        self.bgm_combat = os.path.join(assets_path, "Battle5.ogg")
        self.bgm_menu = os.path.join(assets_path, "Town5.ogg")

        try:
            self.sfx_attack = pygame.mixer.Sound(os.path.join(assets_path, "Hammer.ogg"))
            self.sfx_shield = pygame.mixer.Sound(os.path.join(assets_path, "Sword5.ogg"))
            self.sfx_hurt = pygame.mixer.Sound(os.path.join(assets_path, "Sword7.ogg"))
            self.sfx_default = pygame.mixer.Sound(os.path.join(assets_path, "Slash9.ogg"))

                                            
            self.sfx_attack.set_volume(0.3)
            self.sfx_shield.set_volume(0.6)
            self.sfx_hurt.set_volume(0.15)
            self.sfx_default.set_volume(0.3)
        except:
            print("⚠️ 找不到音效文件，请检查 assets 文件夹！")
            self.sfx_attack, self.sfx_shield, self.sfx_hurt = None, None, None

        try:
            self.img_layout = pygame.image.load(os.path.join(assets_path, "UI_Layout.png")).convert_alpha()
            self.img_gauge_base = pygame.image.load(os.path.join(assets_path, "Gauge_Base.png")).convert_alpha()
            self.img_needle_orig = pygame.image.load(os.path.join(assets_path, "Gauge_Needle.png")).convert_alpha()
            self.img_energy = pygame.image.load(os.path.join(assets_path, "icon_energy.png")).convert_alpha()
            self.img_shield = pygame.image.load(os.path.join(assets_path, "icon_shield.png")).convert_alpha()
            self.img_discard_bin = pygame.image.load(os.path.join(assets_path, "ui_discard_bin.png")).convert_alpha()
            self.img_btn_end_turn = pygame.image.load(os.path.join(assets_path, "btn_end_turn.png")).convert_alpha()
            self.img_btn_generic = pygame.image.load(os.path.join(assets_path, "ui_btn_generic.png")).convert_alpha()
            self.img_main_menu = pygame.image.load(os.path.join(assets_path, "bg_main_menu.png")).convert()

                                                         
            self.icon_atk = pygame.image.load(os.path.join(assets_path, "icon_atk.png")).convert_alpha()
            self.icon_def = pygame.image.load(os.path.join(assets_path, "icon_def.png")).convert_alpha()
            self.icon_buff = pygame.image.load(os.path.join(assets_path, "icon_buff.png")).convert_alpha()
            self.icon_debuff = pygame.image.load(os.path.join(assets_path, "icon_debuff.png")).convert_alpha()

            self.node_icons = {}
            node_types = ["combat", "elite", "boss", "event", "chest"]

            try:
                for n_type in node_types:
                    img_path = os.path.join(assets_path, f"icon_node_{n_type}.png")
                                               
                    raw_img = pygame.image.load(img_path).convert_alpha()
                    self.node_icons[n_type.upper()] = pygame.transform.scale(raw_img, (80, 80))
            except:
                print("⚠️ 部分选关图标加载失败，请检查文件名！")


            img_bubble_raw = pygame.image.load(os.path.join(assets_path, "ui_bubble_base.png")).convert_alpha()
            img_tail_raw = pygame.image.load(os.path.join(assets_path, "ui_bubble_tail.png")).convert_alpha()
            self.img_bubble_base = pygame.transform.scale(img_bubble_raw, (img_bubble_raw.get_width() * SCALE_FACTOR,
                                                                           img_bubble_raw.get_height() * SCALE_FACTOR))
            self.img_bubble_tail = pygame.transform.scale(img_tail_raw, (img_tail_raw.get_width() * SCALE_FACTOR,
                                                                         img_tail_raw.get_height() * SCALE_FACTOR))
            self.load_mis_glasses_assets(assets_path)
        except:
            self.img_layout, self.img_gauge_base, self.img_needle_orig = None, None, None
            self.img_energy, self.img_shield, self.img_discard_bin, self.img_btn_end_turn = None, None, None, None
            self.img_btn_generic, self.img_bubble_base, self.img_bubble_tail = None, None, None
            self.img_main_menu = None
            self.icon_atk, self.icon_def, self.icon_buff, self.icon_debuff = None, None, None, None
            self.mis_frames = {}

    def load_mis_glasses_assets(self, assets_path):
        self.mis_frames = {}
        frame_width_hints = {
            "clean": 48,
            "shuffle": 48,
            "coffee": 48,
            "deadpan": 48,
            "sway": 48,
            "idle": 48,
        }
        files = {
            "clean": ["mis.glasses_clean.png", "mis_glasses_clean.png"],
            "shuffle": ["mis.glasses_shuffle.png", "mis_glasses_shuffle.png",
                        "mis.glasses_shuffling.png", "mis_glasses_shuffling.png"],
            "coffee": ["mis.glasses_coffee.png", "mis_glasses_coffee.png"],
            "deadpan": ["mis.glasses_deadpan.png", "mis_glasses_deadpan.png",
                        "mis.glasses_muyu.png", "mis_glasses_muyu.png",
                        "mis.glasses_doudou.png", "mis_glasses_doudou.png"],
            "sway": ["mis.glasses_sway.png", "mis_glasses_sway.png",
                     "mis.glasses_swing.png", "mis_glasses_swing.png",
                     "mis.glasses_happy.png", "mis_glasses_happy.png"],
            "idle": ["mis.glasses_idle.png", "mis_glasses_idle.png", "mis.glasses_clean.png", "mis_glasses_clean.png"],
        }
        for anim_name, names in files.items():
            for filename in names:
                path = os.path.join(assets_path, filename)
                if os.path.exists(path):
                    sheet = pygame.image.load(path).convert_alpha()
                    frame_h = sheet.get_height()
                    hinted_w = frame_width_hints.get(anim_name)
                    if hinted_w and sheet.get_width() % hinted_w == 0:
                        frame_w = hinted_w
                    elif frame_h and sheet.get_width() % frame_h == 0:
                        frame_w = frame_h
                    else:
                        frame_w = max(1, sheet.get_width())
                    frames = []
                    for x in range(0, sheet.get_width(), frame_w):
                        if x + frame_w <= sheet.get_width():
                            frames.append(sheet.subsurface((x, 0, frame_w, frame_h)).copy())
                    self.mis_frames[anim_name] = frames or [sheet]
                    break

    def trigger_mis_anim(self, anim_name, duration=1800, allow_repeat=False):
        now = pygame.time.get_ticks()
        if not allow_repeat and self.last_mis_anim == anim_name:
            return
        if now < getattr(self, "mis_anim_until", 0) and self.mis_anim != "idle":
            return
        self.mis_anim = anim_name
        self.last_mis_anim = anim_name
        self.mis_anim_until = now + duration

    def get_mis_frame(self, anim_name=None):
        frames_map = getattr(self, "mis_frames", {})
        if not frames_map:
            return None
        now = pygame.time.get_ticks()
        if anim_name is None:
            if now > getattr(self, "mis_anim_until", 0):
                self.mis_anim = "idle"
            if self.mis_anim in frames_map:
                anim_name = self.mis_anim
            elif "idle" in frames_map:
                anim_name = "idle"
            else:
                anim_name = next(iter(frames_map))
        frames = frames_map.get(anim_name)
        if not frames:
            return None
        index = (now // 140) % len(frames)
        return frames[index]

    def scale_pixel_art(self, frame, max_width, max_height):
        frame_w, frame_h = frame.get_size()
        scale = max(1, min(max_width // frame_w, max_height // frame_h))
        return pygame.transform.scale(frame, (frame_w * scale, frame_h * scale))

    def draw_mis_placeholder(self, surface, target, mood="idle"):
        temp = pygame.Surface((target.width, target.height), pygame.SRCALPHA)
        face = pygame.Rect(12, 10, target.width - 24, target.height - 18)
        pygame.draw.rect(temp, (236, 232, 220), face, border_radius=10)
        pygame.draw.rect(temp, (45, 45, 45), face, 3, border_radius=10)
        y = target.height // 2 - 10
        pygame.draw.circle(temp, (255, 255, 255), (target.width // 2 - 22, y), 13, 2)
        pygame.draw.circle(temp, (255, 255, 255), (target.width // 2 + 22, y), 13, 2)
        pygame.draw.line(temp, (255, 255, 255), (target.width // 2 - 9, y), (target.width // 2 + 9, y), 2)
        if mood == "deadpan":
            pygame.draw.circle(temp, (30, 30, 30), (target.width // 2 - 22, y), 2)
            pygame.draw.circle(temp, (30, 30, 30), (target.width // 2 + 22, y), 2)
            pygame.draw.line(temp, (30, 30, 30), (target.width // 2 - 18, y + 28), (target.width // 2 + 18, y + 28), 2)
        else:
            bob = int(math.sin(pygame.time.get_ticks() / 180.0) * 4)
            pygame.draw.circle(temp, (30, 30, 30), (target.width // 2 - 22, y + bob), 3)
            pygame.draw.circle(temp, (30, 30, 30), (target.width // 2 + 22, y + bob), 3)
            pygame.draw.arc(temp, (30, 30, 30), (target.width // 2 - 20, y + 12, 40, 28), 0.2, 2.9, 2)
        surface.blit(temp, target)

    def get_mis_native_rect(self):
        return pygame.Rect(53, 107, 125, 110)

    def draw_mis_glasses_native(self, surface, anim_name=None):
        desired_anim = anim_name or self.mis_anim
        frame = self.get_mis_frame(anim_name)
        frames_map = getattr(self, "mis_frames", {})
        if (anim_name is None and desired_anim != "idle" and desired_anim not in frames_map
                and pygame.time.get_ticks() <= getattr(self, "mis_anim_until", 0)):
            frame = None
        target = self.get_mis_native_rect()
        if not frame:
            self.draw_mis_placeholder(surface, target, desired_anim)
        else:
            scaled = self.scale_pixel_art(frame, target.width, target.height)
            surface.blit(scaled, scaled.get_rect(center=target.center))
        if hasattr(self, "draw_pile"):
            font_count = pygame.font.Font(None, 16)
            count_text = font_count.render(str(len(self.draw_pile)), True, (255, 255, 255))
            outline = font_count.render(str(len(self.draw_pile)), True, (0, 0, 0))
            pos = (target.right - count_text.get_width() - 8, target.bottom - count_text.get_height() - 5)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                surface.blit(outline, (pos[0] + dx, pos[1] + dy))
            surface.blit(count_text, pos)

    def draw_mis_glasses_screen_center(self, anim_name):
        frame = self.get_mis_frame(anim_name)
        size = 220
        target = pygame.Rect(0, 0, size, size)
        target.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        if not frame:
            self.draw_mis_placeholder(self.screen, target, anim_name)
            return
        scaled = self.scale_pixel_art(frame, size, size)
        self.screen.blit(scaled, scaled.get_rect(center=target.center))

    def draw_gauge_and_status(self):
                          
        if self.img_gauge_base:
            self.native_surf.blit(self.img_gauge_base, (0, NATIVE_HEIGHT - self.img_gauge_base.get_height()))

                                                                    
        digital_x = 96        
        digital_y = NATIVE_HEIGHT - 40        
        font_digital = self.get_mono_font(14, bold=True)
        hp_str = f"{100 - int(self.display_hp)}"
        txt_digital = font_digital.render(hp_str, True, (255, 255, 250))
        self.native_surf.blit(txt_digital, txt_digital.get_rect(center=(digital_x, digital_y)))
                                                                             

                                         
        if self.img_needle_orig:
            self.display_hp += (self.hp - self.display_hp) * 0.1
            clamped_hp = max(0, min(self.display_hp, 100))
            stress = 100 - clamped_hp
            angle = 90 - (180 * (stress / 100))
            rotated_needle = pygame.transform.rotate(self.img_needle_orig, angle)
            needle_rect = rotated_needle.get_rect(center=(self.img_gauge_base.get_width() // 2, NATIVE_HEIGHT - 2))
            self.native_surf.blit(rotated_needle, needle_rect)

                                 
        if self.img_energy:
            self.native_surf.blit(self.img_energy, self.img_energy.get_rect(center=(620, 260)))

        if self.img_shield:
            shield_rect = self.img_shield.get_rect(center=(620, 205))
            self.native_surf.blit(self.img_shield, shield_rect)

                                     
            if hasattr(self, 'shield_flash_timer') and self.shield_flash_timer > 0:
                flash_img = self.img_shield.copy()
                flash_img.fill((0, 255, 0), special_flags=pygame.BLEND_RGB_ADD)
                self.native_surf.blit(flash_img, shield_rect)
                self.shield_flash_timer -= 1

                    
        if self.img_discard_bin:
            self.native_surf.blit(self.img_discard_bin, self.img_discard_bin.get_rect(center=(620, 310)))

    def draw_high_res_status_text(self):
        font_label = self.get_font(11, bold=True)
        font_value = self.get_font(22, bold=True)
        COLOR_TEXT, COLOR_STROKE = (255, 255, 255), (0, 0, 0)

        def draw_desktop_item(name_text, value_text, center_x_native, center_y_native, custom_y_offset=0):
            hx = center_x_native * SCALE_FACTOR
            hy_center = center_y_native * SCALE_FACTOR
            hy_bottom = (center_y_native + 18) * SCALE_FACTOR

            lbl_bg = font_label.render(name_text, True, COLOR_STROKE)
            lbl_txt = font_label.render(name_text, True, COLOR_TEXT)
            lbl_w = lbl_txt.get_width() // 2
            for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1), (0, 1), (-1, 0), (1, 0)]:
                self.screen.blit(lbl_bg, (hx - lbl_w + dx, hy_bottom + dy))
            self.screen.blit(lbl_txt, (hx - lbl_w, hy_bottom))

            val_bg = font_value.render(value_text, True, COLOR_STROKE)
            val_txt = font_value.render(value_text, True, COLOR_TEXT)
            val_w = val_txt.get_width() // 2
            val_h = val_txt.get_height() // 2
            final_y = hy_center - val_h + custom_y_offset
            for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (1, -1), (-1, 1)]:
                self.screen.blit(val_bg, (hx - val_w + dx, final_y + dy))
            self.screen.blit(val_txt, (hx - val_w, final_y))

        draw_desktop_item(self.t("Shield"), str(self.shield), 620, 205, custom_y_offset=-10)
        draw_desktop_item(self.t("Focus"), f"{self.energy}/{self.max_energy}", 620, 260)
        draw_desktop_item(self.t("Trash Bin"), str(len(self.discard_pile)), 620, 310)

    def draw_discard_pile_view(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 155))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(120, 80, SCREEN_WIDTH - 240, SCREEN_HEIGHT - 160)
        pygame.draw.rect(self.screen, (235, 235, 225), panel, border_radius=8)
        pygame.draw.rect(self.screen, (20, 20, 20), panel, 3, border_radius=8)

        font_title = self.get_font(26, bold=True)
        font_small = self.get_font(13, bold=True)
        title = font_title.render(f"{self.t('DISCARD PILE')} ({len(self.discard_pile)})", True, (20, 20, 20))
        self.screen.blit(title, (panel.x + 24, panel.y + 18))

        hint = font_small.render(self.t("Click anywhere outside the Trash Bin to close."), True, (70, 70, 70))
        self.screen.blit(hint, (panel.right - hint.get_width() - 24, panel.y + 26))

        if not self.discard_pile:
            empty = font_title.render(self.t("No discarded cards yet."), True, (90, 90, 90))
            self.screen.blit(empty, empty.get_rect(center=panel.center))
            return

        card_w, card_h = 92, 128
        gap_x, gap_y = 22, 24
        cols = max(1, (panel.width - 48 + gap_x) // (card_w + gap_x))
        start_x = panel.x + 24
        start_y = panel.y + 72

        for i, card in enumerate(self.discard_pile):
            row, col = divmod(i, cols)
            x = start_x + col * (card_w + gap_x)
            y = start_y + row * (card_h + gap_y)
            if y + card_h > panel.bottom - 20:
                break

            if getattr(card, "img_orig", None):
                card_img = pygame.transform.scale(card.img_orig, (card_w, card_h))
                self.screen.blit(card_img, (x, y))
            else:
                pygame.draw.rect(self.screen, (205, 205, 205), (x, y, card_w, card_h), border_radius=6)

            pygame.draw.rect(self.screen, (35, 35, 35), (x, y, card_w, card_h), 2, border_radius=6)
            name = card.name if len(card.name) <= 14 else card.name[:13] + "."
            name_surf = font_small.render(name, True, (0, 0, 0))
            self.screen.blit(name_surf, (x + 6, y + 8))
            cost_surf = font_small.render(str(card.cost), True, (255, 255, 255))
            pygame.draw.circle(self.screen, (45, 80, 150), (x + card_w - 15, y + 16), 12)
            self.screen.blit(cost_surf, cost_surf.get_rect(center=(x + card_w - 15, y + 16)))

                                                
    def draw_draw_pile_view(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 155))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(120, 80, SCREEN_WIDTH - 240, SCREEN_HEIGHT - 160)
        pygame.draw.rect(self.screen, (235, 235, 225), panel, border_radius=8)
        pygame.draw.rect(self.screen, (20, 20, 20), panel, 3, border_radius=8)

        font_title = self.get_font(26, bold=True)
        font_small = self.get_font(13, bold=True)
        pile = list(reversed(getattr(self, "draw_pile", [])))
        title = font_title.render(f"{self.t('DRAW PILE')} ({len(pile)})", True, (20, 20, 20))
        self.screen.blit(title, (panel.x + 24, panel.y + 18))

        hint = font_small.render(self.t("Click anywhere outside mis.glasses to close."), True, (70, 70, 70))
        self.screen.blit(hint, (panel.right - hint.get_width() - 24, panel.y + 26))

        if not pile:
            empty = font_title.render(self.t("No cards in draw pile."), True, (90, 90, 90))
            self.screen.blit(empty, empty.get_rect(center=panel.center))
            return

        card_w, card_h = 92, 128
        gap_x, gap_y = 22, 24
        cols = max(1, (panel.width - 48 + gap_x) // (card_w + gap_x))
        start_x = panel.x + 24
        start_y = panel.y + 72

        for i, card in enumerate(pile):
            row, col = divmod(i, cols)
            x = start_x + col * (card_w + gap_x)
            y = start_y + row * (card_h + gap_y)
            if y + card_h > panel.bottom - 20:
                break

            if getattr(card, "img_orig", None):
                card_img = pygame.transform.scale(card.img_orig, (card_w, card_h))
                self.screen.blit(card_img, (x, y))
            else:
                pygame.draw.rect(self.screen, (205, 205, 205), (x, y, card_w, card_h), border_radius=6)

            pygame.draw.rect(self.screen, (35, 35, 35), (x, y, card_w, card_h), 2, border_radius=6)
            name = card.display_name if len(card.display_name) <= 14 else card.display_name[:13] + "."
            name_surf = font_small.render(name, True, (0, 0, 0))
            self.screen.blit(name_surf, (x + 6, y + 8))
            cost_surf = font_small.render(str(card.cost), True, (255, 255, 255))
            pygame.draw.circle(self.screen, (45, 80, 150), (x + card_w - 15, y + 16), 12)
            self.screen.blit(cost_surf, cost_surf.get_rect(center=(x + card_w - 15, y + 16)))

    def draw_9_slice_bubble(self, surface, text, font, bottom_left_x, bottom_left_y, alpha=255):
        if not hasattr(self, 'img_bubble_base') or not self.img_bubble_base or alpha <= 0: return

        max_text_width = min(420, SCREEN_WIDTH - 70)
        lines = wrap_text(font, text, max_text_width)
        line_surfs = [font.render(line, True, (0, 0, 0)) for line in lines]
        text_w = max(s.get_width() for s in line_surfs)
        line_gap = 3
        text_h = len(line_surfs) * font.get_height() + max(0, len(line_surfs) - 1) * line_gap
        padding_x, padding_y = 20 * SCALE_FACTOR, 14 * SCALE_FACTOR

        bw, bh = self.img_bubble_base.get_width(), self.img_bubble_base.get_height()
        cx, cy = bw // 3, bh // 3
        bubble_w = max(text_w + padding_x * 2, bw)
        bubble_h = max(text_h + padding_y * 2, bh)

        top_left = self.img_bubble_base.subsurface((0, 0, cx, cy))
        top_mid = self.img_bubble_base.subsurface((cx, 0, bw - 2 * cx, cy))
        top_right = self.img_bubble_base.subsurface((bw - cx, 0, cx, cy))
        mid_left = self.img_bubble_base.subsurface((0, cy, cx, bh - 2 * cy))
        mid_mid = self.img_bubble_base.subsurface((cx, cy, bw - 2 * cx, bh - 2 * cy))
        mid_right = self.img_bubble_base.subsurface((bw - cx, cy, cx, bh - 2 * cy))
        bot_left = self.img_bubble_base.subsurface((0, bh - cy, cx, cy))
        bot_mid = self.img_bubble_base.subsurface((cx, bh - cy, bw - 2 * cx, cy))
        bot_right = self.img_bubble_base.subsurface((bw - cx, bh - cy, cx, cy))

        assembled_bubble = pygame.Surface((bubble_w, bubble_h), pygame.SRCALPHA)
        assembled_bubble.blit(top_left, (0, 0))
        assembled_bubble.blit(top_right, (bubble_w - cx, 0))
        assembled_bubble.blit(bot_left, (0, bubble_h - cy))
        assembled_bubble.blit(bot_right, (bubble_w - cx, bubble_h - cy))

        mid_w, mid_h = int(bubble_w - 2 * cx), int(bubble_h - 2 * cy)
        if mid_w > 0:
            assembled_bubble.blit(pygame.transform.scale(top_mid, (mid_w, cy)), (cx, 0))
            assembled_bubble.blit(pygame.transform.scale(bot_mid, (mid_w, cy)), (cx, bubble_h - cy))
        if mid_h > 0:
            assembled_bubble.blit(pygame.transform.scale(mid_left, (cx, mid_h)), (0, cy))
            assembled_bubble.blit(pygame.transform.scale(mid_right, (cx, mid_h)), (bubble_w - cx, cy))
        if mid_w > 0 and mid_h > 0:
            assembled_bubble.blit(pygame.transform.scale(mid_mid, (mid_w, mid_h)), (cx, cy))

        tail_h = self.img_bubble_tail.get_height() if hasattr(self, 'img_bubble_tail') and self.img_bubble_tail else 0
        master_surf = pygame.Surface((bubble_w, bubble_h + tail_h), pygame.SRCALPHA)
        master_surf.blit(assembled_bubble, (0, 0))
        if hasattr(self, 'img_bubble_tail') and self.img_bubble_tail:
            master_surf.blit(self.img_bubble_tail, (cx, bubble_h - 2))

        text_y = (bubble_h - text_h) // 2
        for surf in line_surfs:
            master_surf.blit(surf, ((bubble_w - surf.get_width()) // 2, text_y))
            text_y += font.get_height() + line_gap
        master_surf.set_alpha(alpha)
        draw_x = max(8, min(bottom_left_x, SCREEN_WIDTH - bubble_w - 8))
        draw_y = max(8, min(bottom_left_y - bubble_h, SCREEN_HEIGHT - bubble_h - 8))
        surface.blit(master_surf, (draw_x, draw_y))

    def push_new_dialogue(self, text, **kwargs):
        if not hasattr(self, 'active_bubbles'): self.active_bubbles = []
        raw_text = text
        if "Network Retry! Double Cast!!" in text:
            text = "Network Retry! Double Cast!!"
        elif "He's slacking off... Damage Immune!" in text:
            text = "He's slacking off... Damage Immune!"
        text = self.td(text, **kwargs) if hasattr(self, "td") else text.format(**kwargs)
        self.trigger_mis_anim_for_dialogue(raw_text)
        for b in self.active_bubbles:
            b["target_y"] -= 60
            b["target_alpha"] = 0
        self.active_bubbles.append({"text": text, "y": 250, "target_y": 240, "alpha": 0, "target_alpha": 255})

    def trigger_mis_anim_for_dialogue(self, text):
        if "coffee" in text.lower() or "咖啡" in text:
            self.trigger_mis_anim("coffee", duration=2200)
        elif "Shuffling" in text or "organize your notes" in text:
            self.trigger_mis_anim("shuffle", duration=1800)
        elif "fizzled" in text or "coward" in text or "slacking off" in text:
            self.trigger_mis_anim("deadpan", duration=2000)
        elif "final exam" in text or "Another task down" in text or "take me back" in text:
            self.trigger_mis_anim("sway", duration=2200)
        elif "Let's tackle" in text or "Oh! You're here" in text:
            self.trigger_mis_anim("clean", duration=1800)

    def update_and_draw_bubbles(self):
        if not hasattr(self, 'active_bubbles'): self.active_bubbles = []
        font_bubble = self.get_font(16, bold=True)
        for b in self.active_bubbles[:]:
            b["y"] += (b["target_y"] - b["y"]) * 0.1
            b["alpha"] += (b["target_alpha"] - b["alpha"]) * 0.1
            if b["alpha"] < 5 and b["target_alpha"] == 0:
                self.active_bubbles.remove(b)
                continue
            self.draw_9_slice_bubble(self.screen, b["text"], font_bubble, 80, int(b["y"]) - 10, int(b["alpha"]))

    def trigger_shake(self, amount):
        self.shake_amount = amount

    def trigger_flash(self, frames):
        self.flash_timer = frames

    def resolve_monster_attack(self, monster):
        if self.sfx_hurt: self.sfx_hurt.play()
        damage = monster.intent_value

                              
        damage = monster.intent_value

        if damage > 0:
            if damage > 12:
                self.trigger_shake(15); self.trigger_flash(5)
            else:
                self.trigger_shake(8); self.trigger_flash(2)

            if self.shield >= damage:
                self.shield -= damage
                                                   
                if monster.id == "mob_mosquito":
                    monster.hp -= 10
                    monster.hit_shake = 8
                    self.push_new_dialogue("Shield Blocked! Mosquito suffers backlash!")
            else:
                actual_hp_damage = damage - self.shield
                self.shield = 0
                self.hp -= actual_hp_damage

                                               
                if monster.id == "mob_mosquito":
                    monster.hp = min(monster.max_hp, monster.hp + actual_hp_damage)
                    self.push_new_dialogue("Glug... Mosquito drained our energy!")

            thorns = getattr(self, "thorns", 0)
            if thorns > 0:
                monster.hp -= thorns
                monster.hit_shake = 10
                monster.hit_flash = 5
                self.push_new_dialogue("Plagiarism Check reflected {value} damage.", value=thorns)

        if self.hp <= 0:
            self.push_new_dialogue("System failure... We'll do better next time.")
            self.trigger_mis_anim("deadpan", duration=2500, allow_repeat=True)
            self.blackout_alpha = 255
            self.blackout_reason = "DEFEAT"
            self.game_state = "GAME_OVER"

                                               
    def resolve_monster_action(self, monster):
        if "Attack" in monster.current_intent or monster.current_intent == "Idle_Immune":
            self.resolve_monster_attack(monster)
            if monster.id == "mob_unlucky" and self.game_state != "GAME_OVER":
                self.add_garbage_draft_to_hand()
                self.push_new_dialogue("Unlucky slipped a Garbage Draft into your hand.")
        elif "Defend" in monster.current_intent:
            monster.shield += monster.intent_value
            if self.sfx_shield: self.sfx_shield.play()
            self.push_new_dialogue("Shields up! You can't break my focus!")
        elif monster.current_intent == "Buff":
            if monster.id == "mob_play":
                self.player_next_card_invalid = True
                self.push_new_dialogue("Play.exe is distracting you. Your next card will fail.")
            elif monster.id == "mob_slacker":
                self.push_new_dialogue("I'm gonna slack off now~")

    def start_victory_sequence(self):
        if self.victory_sequence_started:
            return
        self.victory_sequence_started = True
        self.blackout_alpha = 0
        self.blackout_reason = "VICTORY"
        self.blackout_timer = pygame.time.get_ticks() + 1600
        self.enemy_fsm_stage = "VICTORY"
        for monster in self.monsters:
            monster.hit_shake = 28
        self.push_new_dialogue("Congratulations, you finished your final exam. Have an elegant holiday~")
        self.game_state = "VICTORY_FADE"

    def run(self):
                      
        self.play_bgm(self.bgm_menu)

        while True:
            mouse_pos = pygame.mouse.get_pos()
            mouse_pressed = pygame.mouse.get_pressed()
            current_time = pygame.time.get_ticks()

                        
            btn_menu_rect = pygame.Rect(20, 20, 80, 30)
            btn_menu_hover = btn_menu_rect.collidepoint(mouse_pos)

            if self.img_btn_end_turn:
                btn_end_turn_rect = self.img_btn_end_turn.get_rect(center=(1240, 260))
            else:
                btn_end_turn_rect = pygame.Rect(1150, 230, 170, 50)
            btn_end_turn_hover = btn_end_turn_rect.collidepoint(mouse_pos)
            btn_discard_rect = pygame.Rect(1160, 540, 120, 170)

                   
            btn_start_game = pygame.Rect(SCREEN_WIDTH // 2 - 150, 300, 300, 70)
            btn_lang_toggle = pygame.Rect(SCREEN_WIDTH // 2 - 150, 400, 300, 70)
            btn_exit_game = pygame.Rect(SCREEN_WIDTH // 2 - 150, 500, 300, 70)
            btn_reward_skip = pygame.Rect(SCREEN_WIDTH - 170, SCREEN_HEIGHT - 80, 130, 46)

                    
            btn_resume_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 250, 300, 70)
            btn_exit_menu_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 360, 300, 70)

                                        
                                                                      
            monster_center_x = 806
            click_y_center = 370                   
            click_w, click_h = 140, 160                   

            btn_node_1 = pygame.Rect(0, 0, 0, 0)
            btn_node_2 = pygame.Rect(0, 0, 0, 0)

            if hasattr(self, 'map_choices'):
                if len(self.map_choices) == 1:
                    btn_node_1 = pygame.Rect(0, 0, click_w, click_h)
                    btn_node_1.center = (monster_center_x, click_y_center)
                elif len(self.map_choices) == 2:
                    btn_node_1 = pygame.Rect(0, 0, click_w, click_h)
                    btn_node_1.center = (monster_center_x - 140, click_y_center)
                    btn_node_2 = pygame.Rect(0, 0, click_w, click_h)
                    btn_node_2.center = (monster_center_x + 140, click_y_center)
                                                                                    

                    
            btn_restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 400, 300, 70)

                            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit();
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                                               
                    if self.game_state == "TITLE_SCREEN":
                        if btn_start_game.collidepoint(mouse_pos):
                            self.hp = 100
                            self.current_stage = 1
                            self.reset_master_deck()
                            self.reward_context = "INTRO"
                            self.active_bubbles.clear()
                            self.game_state = "LOADING_SCREEN"
                            self.loading_timer = current_time + 1200
                            pygame.time.delay(200)
                        elif btn_lang_toggle.collidepoint(mouse_pos):
                            self.toggle_language()
                            pygame.time.delay(150)
                        elif btn_exit_game.collidepoint(mouse_pos):
                            pygame.quit();
                            sys.exit()

                                   
                    elif btn_menu_rect.collidepoint(mouse_pos) and self.game_state not in ["MENU", "TITLE_SCREEN",
                                                                                           "GAME_OVER", "VICTORY_FADE"]:
                        self.previous_state = self.game_state
                        self.game_state = "MENU"

                        pygame.time.delay(150)
                        continue

                                   
                    elif self.game_state == "MENU":
                        if btn_resume_rect.collidepoint(mouse_pos):
                            self.game_state = self.previous_state

                            pygame.time.delay(150)
                        elif btn_exit_menu_rect.collidepoint(mouse_pos):
                                   
                            self.game_state = "TITLE_SCREEN"
                            self.play_bgm(self.bgm_menu)
                            pygame.time.delay(150)

                                            
                    elif self.game_state == "MAP_CHOICE":
                        if len(self.map_choices) == 1:                  
                            if btn_node_1.collidepoint(mouse_pos) or btn_node_2.collidepoint(mouse_pos):
                                self.start_node(self.map_choices[0])
                        elif len(self.map_choices) == 2:
                            if btn_node_1.collidepoint(mouse_pos):
                                self.start_node(self.map_choices[0])
                            elif btn_node_2.collidepoint(mouse_pos):
                                self.start_node(self.map_choices[1])

                                         
                    elif self.game_state == "COMBAT":
                        mis_rect_native = self.get_mis_native_rect()
                        mis_rect_screen = pygame.Rect(mis_rect_native.x * SCALE_FACTOR, mis_rect_native.y * SCALE_FACTOR,
                                                      mis_rect_native.w * SCALE_FACTOR, mis_rect_native.h * SCALE_FACTOR)
                        if mis_rect_screen.collidepoint(mouse_pos):
                            self.draw_pile_view_open = not self.draw_pile_view_open
                            self.discard_view_open = False
                            pygame.time.delay(100)
                        elif self.draw_pile_view_open:
                            self.draw_pile_view_open = False
                            pygame.time.delay(100)
                        elif btn_discard_rect.collidepoint(mouse_pos):
                            self.discard_view_open = not self.discard_view_open
                            self.draw_pile_view_open = False
                            pygame.time.delay(100)
                        elif self.discard_view_open:
                            self.discard_view_open = False
                            pygame.time.delay(100)
                        elif self.enemy_fsm_stage == "IDLE" and btn_end_turn_rect.collidepoint(mouse_pos):
                            if self.energy > 0 and self.hp < 100:
                                self.recover_hp(5)
                                self.push_new_dialogue("Unused Focus recovered 5 stress.")
                            if self.hand_cards:
                                self.enemy_fsm_stage = "DISCARDING"
                                for c in self.hand_cards:
                                    c.start_discard_animation((620, 310))
                                    self.animating_cards.append(c)
                                self.hand_cards.clear()
                            else:
                                self.enemy_fsm_stage = "DECLARE"
                                self.enemy_action_timer = current_time + 800
                                self.push_new_dialogue("No cards to play? Stay focused!")
                            pygame.time.delay(100)

                                           
                    elif self.game_state == "REWARD":
                        mx, my = mouse_pos[0] // SCALE_FACTOR, mouse_pos[1] // SCALE_FACTOR
                        if btn_reward_skip.collidepoint(mouse_pos):
                            self.finish_reward_screen()
                            pygame.time.delay(200)
                            continue
                        for card in self.reward_cards:
                            if card.rect.collidepoint(mx, my):
                                blueprint = (card.name, card.cost, card.type, card.value, card.desc, card.image_file)
                                self.master_deck.append(blueprint)
                                self.finish_reward_screen()
                                pygame.time.delay(200)

                                          
                    elif self.game_state in ["EVENT", "CHEST"]:
                        if btn_resume_rect.collidepoint(mouse_pos):
                            self.current_stage += 1
                            self.generate_map_choices()
                            self.game_state = "MAP_CHOICE"
                            pygame.time.delay(200)

                                 
                    elif self.game_state == "GAME_OVER":
                        self.game_state = "TITLE_SCREEN"
                        self.blackout_alpha = 0
                        self.blackout_reason = None
                        self.play_bgm(self.bgm_menu)
                        pygame.time.delay(200)

                                                                
            if self.game_state == "LOADING_SCREEN":
                if current_time > getattr(self, 'loading_timer', 0):
                    self.generate_card_rewards()
                    self.reward_context = "INTRO"
                    self.game_state = "REWARD"
                    self.push_new_dialogue("Oh! You're here. Your DDL is in {days} days. I'm your AI assistant, mis.glasses. Are you ready to start chasing this due?", days=self.max_stages)

            if self.game_state == "VICTORY_FADE":
                if current_time > self.blackout_timer:
                    self.blackout_alpha = min(255, self.blackout_alpha + 4)

            if self.game_state == "COMBAT":
                if self.enemy_fsm_stage == "DECLARE" and current_time > self.enemy_action_timer:
                    for monster in self.get_active_monsters():
                        monster.shield = 0

                    self.enemy_action_queue = self.get_active_monsters_left_to_right()
                    self.enemy_action_index = 0
                    self.enemy_fsm_stage = "ENEMY_ACTING"
                    self.enemy_action_timer = current_time + 250

                elif self.enemy_fsm_stage == "ENEMY_ACTING" and current_time > self.enemy_action_timer:
                    if self.enemy_action_index < len(self.enemy_action_queue):
                        monster = self.enemy_action_queue[self.enemy_action_index]
                        if monster in self.get_active_monsters():
                            self.resolve_monster_action(monster)
                        self.enemy_action_index += 1
                        self.enemy_action_timer = current_time + 650
                    else:
                        self.enemy_fsm_stage = "RESOLVE_WAIT"
                        self.enemy_action_timer = current_time + 600

                elif self.enemy_fsm_stage == "RESOLVE_WAIT" and current_time > self.enemy_action_timer:
                    self.enemy_fsm_stage = "END_RESET"
                    self.enemy_action_timer = current_time + 500


                elif self.enemy_fsm_stage == "END_RESET" and current_time > self.enemy_action_timer:

                    for monster in self.get_active_monsters():
                        monster.plan_next_turn()
                        self.apply_monster_damage_scaling(monster)

                    self.shield = 0

                    current_stress = 100 - self.hp
                    extra_energy = 1 if 0 <= current_stress <= 30 else 0

                    self.energy = self.max_energy + self.next_turn_energy_buff + extra_energy
                    if extra_energy > 0:
                        self.push_new_dialogue("Low stress! (+1 Energy)")

                    self.next_turn_energy_buff = 0

                    self.draw_cards(5)

                                              

                    self.first_card_played_this_turn = False

                                                  

                    for monster in self.get_active_monsters():
                        if True:
                            continue

                        monster.slacker_immune_turn = not getattr(monster, "slacker_immune_turn", True)
                        self.slacker_immune_turn = monster.slacker_immune_turn

                        if monster.slacker_immune_turn:

                            monster.current_intent = "Idle_Immune"           

                            self.push_new_dialogue("I'm gonna slack off now~")

                        else:

                            monster.current_intent = "Heavy_Attack"         

                            self.push_new_dialogue("Time to push commits! Prepare yourself!")

                    self.enemy_fsm_stage = "IDLE"

                                                        
                               
            font_btn = self.get_font(28, bold=True)

            def draw_btn(rect, text, is_hover):
                if self.img_btn_generic:
                    scaled_btn = pygame.transform.scale(self.img_btn_generic, (rect.width, rect.height))
                    if is_hover: scaled_btn.fill((50, 50, 50), special_flags=pygame.BLEND_RGB_ADD)
                    self.screen.blit(scaled_btn, rect)
                else:
                    pygame.draw.rect(self.screen, (200, 200, 200) if is_hover else (150, 150, 150), rect,
                                     border_radius=8)
                    pygame.draw.rect(self.screen, (0, 0, 0), rect, 2, border_radius=8)
                txt_surf = font_btn.render(text, True, (255, 255, 255) if self.img_btn_generic else (255, 255, 255))
                self.screen.blit(txt_surf,
                                 (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

                        
            render_state = self.previous_state if self.game_state == "MENU" else self.game_state
            if self.game_state == "VICTORY_FADE":
                render_state = "COMBAT"

            if render_state == "TITLE_SCREEN":
                if hasattr(self, 'img_main_menu') and self.img_main_menu:
                    scaled_bg = pygame.transform.scale(self.img_main_menu, (SCREEN_WIDTH, SCREEN_HEIGHT))
                    self.screen.blit(scaled_bg, (0, 0))
                else:
                    self.screen.fill((20, 30, 40))


                draw_btn(btn_start_game, self.t("START GAME"), btn_start_game.collidepoint(mouse_pos))
                lang_label = "LANGUAGE: EN" if self.language == "EN" else "LANGUAGE: ZH"
                draw_btn(btn_lang_toggle, self.t(lang_label), btn_lang_toggle.collidepoint(mouse_pos))
                draw_btn(btn_exit_game, self.t("EXIT"), btn_exit_game.collidepoint(mouse_pos))

            elif render_state == "LOADING_SCREEN":
                self.screen.fill((10, 10, 12))              

                                                     
                dot_count = (current_time // 300) % 4                      
                loading_text = self.t("INITIALIZING SYSTEM") + "." * dot_count

                font_load = self.get_mono_font(20, bold=True)           
                text_surf = font_load.render(loading_text, True, (150, 150, 150))

                                         
                lx = 40
                ly = SCREEN_HEIGHT - 40
                coffee_frame = self.get_mis_frame("coffee")
                if coffee_frame:
                    coffee_img = self.scale_pixel_art(coffee_frame, 150, 150)
                    coffee_rect = coffee_img.get_rect(midbottom=(lx + 75, ly - 20))
                    self.screen.blit(coffee_img, coffee_rect)
                else:
                    cup_rect = pygame.Rect(lx + 18, ly - 92, 90, 54)
                    pygame.draw.rect(self.screen, (180, 180, 170), cup_rect, border_radius=8)
                    pygame.draw.rect(self.screen, (80, 80, 75), cup_rect, 3, border_radius=8)
                    pygame.draw.arc(self.screen, (180, 180, 170), (lx + 93, ly - 82, 36, 34), -1.2, 1.2, 5)
                    for i in range(3):
                        sx = lx + 36 + i * 22
                        sy = ly - 122 + ((current_time // 120 + i * 6) % 18)
                        pygame.draw.line(self.screen, (120, 120, 115), (sx, sy), (sx + 8, sy - 28), 2)
                self.screen.blit(text_surf, (lx, ly))

            elif render_state == "MAP_CHOICE":
                self.native_surf.fill(COLOR_BG)
                if self.img_layout: self.native_surf.blit(self.img_layout, (0, 0))
                self.draw_gauge_and_status()
                self.draw_mis_glasses_native(self.native_surf)
                scaled_surf = pygame.transform.scale(self.native_surf, (SCREEN_WIDTH, SCREEN_HEIGHT))
                self.screen.blit(scaled_surf, (0, 0))



                                                                             
                def draw_node_option(x_center, y_top, node_type):
                            
                    original_icon = self.node_icons.get(node_type)
                    if not original_icon: return pygame.Rect(0, 0, 0, 0)

                          
                    display_names = {
                        "COMBAT": "Regular Task",
                        "ELITE": "Midterm Exam",
                        "BOSS": "Final Project",
                        "EVENT": "Coffee Break",
                        "CHEST": "Hidden Resource"
                    }
                    text_str = self.t(display_names.get(node_type, node_type))
                    font_node = self.get_font(22, bold=True)
                    txt_surf = font_node.render(text_str, True, (0, 0, 0))

                          
                    icon_rect = original_icon.get_rect(center=(x_center, y_top + 40))
                    txt_rect = txt_surf.get_rect(center=(x_center, y_top + 100))

                            
                    click_rect = icon_rect.union(txt_rect).inflate(20, 20)
                    is_hover = click_rect.collidepoint(mouse_pos)

                                   
                    if is_hover:
                                                   
                                        
                        overlay = pygame.Surface((140, 140), pygame.SRCALPHA)
                        pygame.draw.circle(overlay, (255, 255, 255, 60), (70, 70), 60)
                        self.screen.blit(overlay, overlay.get_rect(center=icon_rect.center))

                                                            
                        temp_icon = original_icon.copy()
                        temp_icon.fill((50, 50, 50), special_flags=pygame.BLEND_RGB_ADD)

                                       
                        self.screen.blit(temp_icon, icon_rect)
                    else:
                                               
                        self.screen.blit(original_icon, icon_rect)

                                    
                    self.screen.blit(txt_surf, txt_rect)

                    return click_rect

                                                                                             

                                       

                                                        
                monster_center_x = 806

                                           
                                                                      
                node_y = 302

                if len(self.map_choices) == 1:
                                           
                    btn_node_1 = draw_node_option(monster_center_x, node_y, self.map_choices[0])
                    btn_node_2 = pygame.Rect(0, 0, 0, 0)

                elif len(self.map_choices) == 2:
                                                
                                                    
                    left_x = monster_center_x - 140
                    right_x = monster_center_x + 140

                    btn_node_1 = draw_node_option(left_x, node_y, self.map_choices[0])
                    btn_node_2 = draw_node_option(right_x, node_y, self.map_choices[1])



            elif render_state == "COMBAT":
                for monster in self.monsters:
                    monster.update()
                self.refresh_primary_monster()
                mx, my = mouse_pos[0] // SCALE_FACTOR, mouse_pos[1] // SCALE_FACTOR
                self.is_any_card_dragging = any(c.is_dragging for c in self.hand_cards)

                top_hovered_card = None
                if (not self.discard_view_open and not self.draw_pile_view_open
                        and not self.is_any_card_dragging and self.enemy_fsm_stage == "IDLE"):
                    for card in reversed(self.hand_cards):
                        if card.rect.collidepoint(mx, my):
                            top_hovered_card = card
                            break

                active_tooltip_card = None
                cards_to_discard = []
                cards_to_exhaust = []

                for card in self.hand_cards:
                    is_active = (card == top_hovered_card)
                    card_mouse_pressed = (False, False, False) if self.discard_view_open or self.draw_pile_view_open else mouse_pressed
                    status = card.update(mouse_pos, card_mouse_pressed, is_active)

                    if status == "RELEASE" and self.enemy_fsm_stage == "IDLE":

                        if card.type == "Status":
                            self.push_new_dialogue("I can't play this right now...")
                            if self.sfx_default: self.sfx_default.play()          
                                                                  
                            pass

                        elif self.energy < card.cost:
                            pass
                        else:
                            target_monster = self.find_target_monster(card.rect)
                            if not target_monster:
                                continue
                            self.energy -= card.cost
                            if self.player_next_card_invalid:
                                self.player_next_card_invalid = False
                                self.push_new_dialogue("Your next card fizzled out!")
                                cards_to_discard.append(card)
                                continue

                            loop_count = 1
                            if hasattr(target_monster,
                                       'id') and target_monster.id == "mob_internet" and not self.first_card_played_this_turn:
                                loop_count = 2
                                self.first_card_played_this_turn = True
                                self.push_new_dialogue("💥 Network Retry! Double Cast!!")
                            else:
                                self.first_card_played_this_turn = True

                            for _ in range(loop_count):
                                is_immune = (hasattr(target_monster,
                                                     'id') and target_monster.id == "mob_slacker" and target_monster.current_intent == "Idle_Immune")

                                                                                              
                                dmg_to_deal = card.value
                                shield_to_gain = 0

                                                
                                if card.name == "Logical Loop":
                                    dmg_to_deal = self.shield
                                elif card.name == "Full Citations":
                                    shield_to_gain = int(self.hp * 0.3)
                                                    
                                elif card.name == "Midnight Deletion":
                                    self.hp = max(1, self.hp // 2)
                                    self.trigger_shake(8)
                                    self.push_new_dialogue("Deleted everything! Sacrificed HP!")
                                elif card.name == "DDL Countdown":
                                    dmg_to_deal = int((100 - self.hp) / 10) + 10
                                                   
                                elif card.name == "Final Thesis" or card.name == "Logic Refactoring":
                                    trash_to_burn = [c for c in self.hand_cards if
                                                     c.name == "Garbage Draft" and c != card and c not in cards_to_exhaust]
                                    trash_count = len(trash_to_burn)
                                    if card.name == "Final Thesis":
                                        dmg_to_deal = trash_count * 25
                                        self.push_new_dialogue(self.td("Thesis detonated! Burned {count} drafts!", count=trash_count))
                                    elif card.name == "Logic Refactoring":
                                        shield_to_gain = trash_count * 7
                                        self.draw_cards(trash_count)
                                    cards_to_exhaust.extend(trash_to_burn)

                                                         
                                if card.type == "Attack":
                                    if is_immune:
                                        self.push_new_dialogue("🐟 He's slacking off... Damage Immune!")
                                    else:
                                        if hasattr(target_monster, 'shield') and target_monster.shield > 0:
                                            if target_monster.shield >= dmg_to_deal:
                                                target_monster.shield -= dmg_to_deal
                                                self.push_new_dialogue("Armor scratched! No real damage!")
                                            else:
                                                residual = dmg_to_deal - target_monster.shield
                                                target_monster.shield = 0
                                                target_monster.hp -= residual
                                                self.push_new_dialogue("Armor broken!!")
                                        else:
                                            target_monster.hp -= dmg_to_deal

                                        target_monster.hit_shake = 15
                                        target_monster.hit_flash = 6
                                    if self.sfx_attack: self.sfx_attack.play()

                                                                           
                                    if card.name == "Word Count Padding":
                                        for _ in range(2):
                                            self.add_garbage_draft_to_hand()

                                                      
                                    current_stress = 100 - self.hp
                                    if 70 <= current_stress <= 89:
                                        stress_shield = max(0, dmg_to_deal)
                                        self.shield += stress_shield
                                        self.shield_flash_timer = 15
                                        if self.sfx_shield: self.sfx_shield.play()
                                        self.push_new_dialogue(self.td("Stress {stress}%: Adrenaline! (+{value} Shield)", stress=current_stress, value=stress_shield))
                                    elif 90 <= current_stress <= 99:
                                        self.draw_cards(1)
                                        self.push_new_dialogue(self.td("Stress {stress}%: Panic Focus! (Draw 1 card)", stress=current_stress))

                                                          
                                elif card.type == "Defense":
                                    if card.name == "Basic Layout":
                                        self.shield += card.value
                                    elif card.name == "Full Citations":
                                        self.shield += shield_to_gain
                                    elif card.name == "Plagiarism Check":
                                        self.thorns = getattr(self, 'thorns', 0) + 5
                                        self.push_new_dialogue("Plagiarism check active! Thorns up!")

                                    self.shield_flash_timer = 15
                                    if self.sfx_shield: self.sfx_shield.play()

                                                         
                                else:
                                    if card.type == "Utility":
                                        if card.name == "Quick Skim":
                                            self.draw_cards(2)
                                        elif card.name == "Advance Outline":
                                            self.next_turn_energy_buff += 2
                                        elif card.name == "Espresso Shot":
                                            self.hp -= 10
                                            self.energy += 2
                                            self.trigger_shake(5)
                                        elif card.name == "Final Push":
                                            self.hp = 1
                                            self.shield += 999
                                            self.trigger_shake(8)
                                            self.push_new_dialogue("FINAL PUSH!! 999 SHIELD!!")
                                        elif card.name == "Logic Refactoring":
                                            self.shield += shield_to_gain

                                    if self.sfx_default: self.sfx_default.play()



                            cards_to_discard.append(card)
                    if card.is_hovered and not card.is_dragging: active_tooltip_card = card

                if cards_to_exhaust:
                    for c in cards_to_exhaust:
                        if c in self.hand_cards:
                            self.hand_cards.remove(c)

                if cards_to_discard:
                    for c in cards_to_discard:
                        if c in self.hand_cards: self.hand_cards.remove(c)
                        c.start_discard_animation((620, 310))
                        self.animating_cards.append(c)
                    self.realign_hand()

                finished_anim_cards = []
                for c in self.animating_cards:
                    if c.update_animation() == "DONE": finished_anim_cards.append(c)
                for c in finished_anim_cards:
                    self.animating_cards.remove(c)
                    self.discard_pile.append(c)

                if self.enemy_fsm_stage == "DISCARDING" and not self.animating_cards:
                    self.realign_hand()
                    self.enemy_fsm_stage = "DECLARE"
                    self.enemy_action_timer = current_time + 800

                    dialogue = "Let me review your project architecture..."
                    lead_monster = self.get_active_monsters()[0] if self.get_active_monsters() else None
                    if lead_monster and lead_monster.current_intent == "Heavy_Attack":
                        dialogue = "This draft is completely off-topic! REDO IT BEFORE MIDNIGHT!!"
                    elif lead_monster and lead_monster.current_intent == "Attack":
                        dialogue = "Pay attention to your syntax errors here."
                    elif lead_monster and lead_monster.current_intent == "Defend":
                        dialogue = "According to Section 4.2 of the USYD Academic Handbook..."
                    self.push_new_dialogue(dialogue)

                                                                  
                for monster in self.monsters:
                    if (monster.id == "mob_homelander" and monster.hp <= monster.max_hp // 2
                            and getattr(monster, "death_timer", 0) <= 0):
                        monster.hp = 0
                        monster.death_timer = 90
                        monster.hit_shake = 15
                        self.push_new_dialogue("Oh, that coward ran away.")
                    if monster.hp <= 0 and getattr(monster, "death_timer", 0) <= 0:
                        monster.death_timer = 120 if monster.id == "boss_final" else 60
                        monster.hit_shake = 28 if monster.id == "boss_final" else 15
                        if monster.id == "boss_final":
                            self.start_victory_sequence()

                for monster in list(self.monsters):
                    if getattr(monster, "death_timer", 0) > 0:
                        monster.death_timer -= 1
                        monster.hit_shake = 28 if monster.id == "boss_final" else 10
                        if monster.death_timer <= 0:
                            self.monsters.remove(monster)

                if not self.get_active_monsters():
                    if self.monsters:
                        self.enemy_fsm_stage = "DYING"
                    else:
                        if self.current_node_type == "BOSS":
                            self.start_victory_sequence()
                        else:
                            self.generate_card_rewards()
                            self.reward_context = "COMBAT"
                            self.game_state = "REWARD"
                            days_left = max(0, self.max_stages - self.current_stage)
                            self.push_new_dialogue("Another task down. {days} days until the final.", days=days_left)
                elif self.enemy_fsm_stage == "DYING":
                    self.enemy_fsm_stage = "IDLE"

                self.refresh_primary_monster()
                                                                               

                self.native_surf.fill(COLOR_BG)
                if self.img_layout: self.native_surf.blit(self.img_layout, (0, 0))
                self.draw_gauge_and_status()
                self.draw_mis_glasses_native(self.native_surf)
                for monster in self.monsters:
                    monster.draw_art(self.native_surf)


                scaled_surf = pygame.transform.scale(self.native_surf, (SCREEN_WIDTH, SCREEN_HEIGHT))

                screen_draw_pos = (0, 0)
                if self.shake_amount > 1:
                    offset_x = random.randint(-int(self.shake_amount), int(self.shake_amount))
                    offset_y = random.randint(-int(self.shake_amount), int(self.shake_amount))
                    screen_draw_pos = (offset_x, offset_y)
                    self.shake_amount *= self.shake_decay
                self.screen.blit(scaled_surf, screen_draw_pos)

                if self.flash_timer > 0:
                    flash_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                    flash_surf.fill((0, 0, 0))
                    flash_surf.set_alpha(150)
                    self.screen.blit(flash_surf, (0, 0))
                    self.flash_timer -= 1

                if self.img_btn_end_turn: self.screen.blit(self.img_btn_end_turn, btn_end_turn_rect)

                                     
                for monster in self.monsters:
                    monster.draw_status_ui(self.screen, self.font_high_res, self, mouse_pos)
                self.draw_high_res_status_text()


                for card in self.hand_cards:
                    if card != top_hovered_card and not card.is_dragging: card.draw(self.screen, self.font_high_res)
                if top_hovered_card: top_hovered_card.draw(self.screen, self.font_high_res)
                for card in self.hand_cards:
                    if card.is_dragging: card.draw(self.screen, self.font_high_res)
                for card in self.animating_cards: card.draw(self.screen, self.font_high_res)
                if active_tooltip_card: active_tooltip_card.draw_tooltip_high_res(self.screen, self.font_high_res,
                                                                                  mouse_pos)

            elif render_state == "REWARD":
                mx, my = mouse_pos[0] // SCALE_FACTOR, mouse_pos[1] // SCALE_FACTOR
                hovered_reward_card = None
                for card in self.reward_cards:
                    card.is_hovered = card.rect.collidepoint(mx, my)
                    if card.is_hovered: hovered_reward_card = card

                self.native_surf.fill(COLOR_BG)
                if self.img_layout: self.native_surf.blit(self.img_layout, (0, 0))
                self.draw_gauge_and_status()
                self.draw_mis_glasses_native(self.native_surf)
                scaled_surf = pygame.transform.scale(self.native_surf, (SCREEN_WIDTH, SCREEN_HEIGHT))
                self.screen.blit(scaled_surf, (0, 0))

                font_title = self.get_font(24, bold=True)
                title_surf = font_title.render(self.t("CHOOSE A CARD TO ADD TO YOUR DECK"), True, (255, 215, 0))
                self.screen.blit(title_surf, title_surf.get_rect(center=(410 * SCALE_FACTOR, 92 * SCALE_FACTOR)))
                self.draw_high_res_status_text()

                for card in self.reward_cards: card.draw(self.screen, self.font_high_res)
                draw_btn(btn_reward_skip, self.t("SKIP"), btn_reward_skip.collidepoint(mouse_pos))
                if hovered_reward_card: hovered_reward_card.draw_tooltip_high_res(self.screen, self.font_high_res,
                                                                                  mouse_pos)

            elif render_state in ["EVENT", "CHEST"]:
                                        
                self.screen.fill((50, 70, 60))
                font_title = self.get_font(50, bold=True)
                room_title = self.t("EVENT ROOM") if render_state == "EVENT" else self.t("CHEST ROOM")
                title_surf = font_title.render(f"--- {room_title} ---", True, (255, 255, 255))
                self.screen.blit(title_surf, (SCREEN_WIDTH // 2 - title_surf.get_width() // 2, 150))
                draw_btn(btn_resume_rect, self.t("LEAVE (Proceed)"), btn_resume_rect.collidepoint(mouse_pos))

            elif render_state == "GAME_OVER":
                self.screen.fill((0, 0, 0))
                self.draw_mis_glasses_screen_center("deadpan")

                                       
            if render_state in ["COMBAT", "REWARD", "MAP_CHOICE"]:
                self.is_any_card_dragging = any(c.is_dragging for c in self.hand_cards)
                self.update_and_draw_bubbles()

            if (render_state == "COMBAT" and not getattr(self, "is_any_card_dragging", False)
                    and not self.discard_view_open and not self.draw_pile_view_open):

                                                                       
                                         
                                                    
                mx_native = mouse_pos[0] // SCALE_FACTOR
                my_native = mouse_pos[1] // SCALE_FACTOR

                hovered_monster = None
                for monster in self.monsters:
                    if monster.rect.collidepoint(mx_native, my_native):
                        hovered_monster = monster
                        break

                if hovered_monster:
                                
                    m_id = getattr(hovered_monster, 'id', 'mob_bug')
                    m_id = getattr(hovered_monster, 'id', 'mob_bug')
                    trait_text = self.localize_monster_trait(m_id)

                                                            
                    font_trait = self.get_font(14, bold=True)
                                                                          
                    self.draw_9_slice_bubble(self.screen, trait_text, font_trait, mouse_pos[0] + 20, mouse_pos[1],
                                             alpha=230)
                elif abs(mx_native - 95) <= 20 and abs(my_native - 320) <= 20:
                    font_trait = self.get_font(14, bold=True)
                    self.draw_9_slice_bubble(self.screen, self.get_stress_passive_text(), font_trait,
                                             mouse_pos[0] + 20, mouse_pos[1], alpha=230)
                                                                                   

            if render_state == "COMBAT" and self.discard_view_open:
                self.draw_discard_pile_view()

            if render_state == "COMBAT" and self.draw_pile_view_open:
                self.draw_draw_pile_view()

            if self.game_state == "MENU":
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                self.screen.blit(overlay, (0, 0))

                font_title = self.get_font(60, bold=True)
                title_surf = font_title.render(self.t("SYSTEM PAUSED"), True, (255, 255, 255))
                self.screen.blit(title_surf, (SCREEN_WIDTH // 2 - title_surf.get_width() // 2, 120))

                draw_btn(btn_resume_rect, self.t("RESUME"), btn_resume_rect.collidepoint(mouse_pos))
                draw_btn(btn_exit_menu_rect, self.t("RETURN TO TITLE"), btn_exit_menu_rect.collidepoint(mouse_pos))

                                      
            if self.game_state not in ["MENU", "TITLE_SCREEN", "GAME_OVER", "LOADING_SCREEN", "VICTORY_FADE"]:
                pygame.draw.rect(self.screen, (200, 200, 200) if btn_menu_hover else (150, 150, 150), btn_menu_rect,
                                 border_radius=4)
                pygame.draw.rect(self.screen, (0, 0, 0), btn_menu_rect, 2, border_radius=4)
                font_menu_btn = self.get_font(16, bold=True)
                txt_menu = font_menu_btn.render(self.t("MENU"), True, (0, 0, 0))
                self.screen.blit(txt_menu, (btn_menu_rect.centerx - txt_menu.get_width() // 2,
                                            btn_menu_rect.centery - txt_menu.get_height() // 2))

            if self.game_state == "VICTORY_FADE" and self.blackout_alpha > 0:
                fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                fade.fill((0, 0, 0))
                fade.set_alpha(self.blackout_alpha)
                self.screen.blit(fade, (0, 0))
                if self.blackout_alpha >= 255:
                    self.game_state = "TITLE_SCREEN"
                    self.blackout_alpha = 0
                    self.blackout_reason = None
                    self.victory_sequence_started = False
                    self.monsters.clear()
                    self.active_bubbles.clear()
                    self.play_bgm(self.bgm_menu)

            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = GameEngine()
    game.run()
