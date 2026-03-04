import pygame

class Button:
    # note: Helper class to create and manage clickable buttons in Pygame.
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=(255, 255, 255), font=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        self.font = font if font else pygame.font.SysFont('Arial', 30)

    def draw(self, screen):
        # note: Draws the button on the screen.
        current_color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, current_color, self.rect, border_radius=10)
        
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def handle_event(self, event):
        # note: Handles events for the button (mouse hover, click).
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered and event.button == 1:
                return True
        return False