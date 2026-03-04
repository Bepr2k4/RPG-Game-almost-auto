import pygame
import sys
from ui.button import Button

class GamePygameUI:
    def __init__(self, game):
        self.game = game
        pygame.init()

        # Cài đặt cửa sổ
        self.width, self.height = 1280, 720
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Dark Horror - Đấu Trường Quái Dị")

        # Cài đặt font chữ
        # Sử dụng font có sẵn hỗ trợ tiếng Việt tốt hơn
        try:
            self.font_large = pygame.font.SysFont('segoeui', 50, bold=True)
            self.font_medium = pygame.font.SysFont('segoeui', 30)
            self.font_small = pygame.font.SysFont('segoeui', 20)
        except:
            self.font_large = pygame.font.SysFont('Arial', 50)
            self.font_medium = pygame.font.SysFont('Arial', 30)
            self.font_small = pygame.font.SysFont('Arial', 20)

        # Cài đặt màu sắc
        self.colors = {
            'bg': (10, 10, 25),
            'text': (230, 230, 230),
            'title': (200, 50, 50),
            'button': (50, 50, 90),
            'button_hover': (80, 80, 130),
        }

        # Trạng thái của giao diện (đang ở menu nào)
        self.state = "MAIN_MENU"

        # Tạo các nút cho menu chính
        self.btn_new_game = Button(self.width/2 - 150, 300, 300, 50, "Game Mới", self.colors['button'], self.colors['button_hover'], font=self.font_medium)
        self.btn_load_game = Button(self.width/2 - 150, 370, 300, 50, "Tải Game", self.colors['button'], self.colors['button_hover'], font=self.font_medium)
        self.btn_quit = Button(self.width/2 - 150, 440, 300, 50, "Thoát", self.colors['button'], self.colors['button_hover'], font=self.font_medium)

    def draw_text(self, text, font, color, x, y, center=False):
        """Hàm tiện ích để vẽ chữ."""
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        self.screen.blit(text_surface, text_rect)

    def draw_main_menu(self):
        """Vẽ màn hình menu chính."""
        self.draw_text("DARK HORROR", self.font_large, self.colors['title'], self.width/2, 150, center=True)
        self.draw_text("Đấu Trường Quái Dị AI", self.font_medium, self.colors['text'], self.width/2, 210, center=True)
        
        self.btn_new_game.draw(self.screen)
        self.btn_load_game.draw(self.screen)
        self.btn_quit.draw(self.screen)

    def run(self):
        """Vòng lặp chính của Pygame."""
        running = True
        clock = pygame.time.Clock()

        while running:
            # Xử lý sự kiện
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                # Xử lý sự kiện cho các nút ở menu chính
                if self.state == "MAIN_MENU":
                    if self.btn_new_game.handle_event(event):
                        print("Bắt đầu game mới!") # Tạm thời
                        # self.state = "CHOOSE_CLASS" 
                    if self.btn_load_game.handle_event(event):
                        print("Tải game!") # Tạm thời
                        # self.state = "LOAD_GAME"
                    if self.btn_quit.handle_event(event):
                        running = False

            # Vẽ màn hình
            self.screen.fill(self.colors['bg'])

            if self.state == "MAIN_MENU":
                self.draw_main_menu()

            # Cập nhật màn hình
            pygame.display.flip()
            clock.tick(60) # Giới hạn 60 FPS

        pygame.quit()
        sys.exit()