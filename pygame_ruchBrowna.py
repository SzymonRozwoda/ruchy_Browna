import pygame
import pygame_widgets
from pygame_widgets.slider import Slider
import random
import math

# Konfiguracja ekranu i stałe fizyczne
WIDTH, HEIGHT = 1000, 750
SIM_WIDTH = 1000  # Szerokość obszaru symulacji (zostawia miejsce na suwaki)
SIM_HEIGHT = 500
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BIG_RADIUS = 20
GAS_RADIUS = 5

# Ustawienie stałej pozycji panelu
PANEL_Y = 550
SLIDER_X = 400
STATS_X = 750

# Konfiguracja histogramu
HIST_X = 50
HIST_Y = 720
HIST_WIDTH = 300
HIST_HEIGHT = 120
HIST_BINS = 100
BIN_WIDTH = HIST_WIDTH // HIST_BINS


class Particle:
    def calculate_physics(gas, SIM_WIDTH, SIM_HEIGHT):
        N = len(gas)
        V = SIM_WIDTH * SIM_HEIGHT / 1000  # Skalowanie objętości

        # Średnia energia kinetyczna (kT)
        total_speed_sq = sum(p.vx ** 2 + p.vy ** 2 for p in gas)
        kT = (total_speed_sq / N) * 10  # Uproszczone kT

        # Ciśnienie (P) - uproszczone: proporcjonalne do średniej prędkości i gęstości
        P = (N * kT) / V

        # Nb (Objętość własna cząstek)
        b = 0.5  # Stała wielkości cząstki
        Nb = N * b

        return V, N, P, kT, Nb
    def __init__(self, r, speed, is_big=False):
        self.r = r
        self.is_big = is_big
        # Cząstki gas spawnują się w obszarze symulacji
        self.x = random.uniform(r + 10, SIM_WIDTH - r - 10)
        self.y = random.uniform(r + 10, SIM_HEIGHT - r - 10)
        angle = random.uniform(0, 2 * math.pi)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def move(self):
        # Aktualizacja pozycji
        self.x += self.vx
        self.y += self.vy

        # Odbicia od ścian obszaru symulacji
        if self.x - self.r < 0 or self.x + self.r > SIM_WIDTH: self.vx *= -1
        if self.y - self.r < 0 or self.y + self.r > SIM_HEIGHT: self.vy *= -1

    def get_color(self, max_speed):
        # Funkcja obliczająca kolor cząstki na podstawie jej prędkości
        # max_speed określa punkt, w którym kolor jest w pełni czerwony
        speed = math.hypot(self.vx, self.vy)
        ratio = min(speed / max_speed, 1.0)

        # Interpolacja od niebieskiego (wolna) do czerwonego (szybka)
        # RGB: (Red, Green, Blue)
        red_val = int(255 * ratio)
        blue_val = int(255 * (1 - ratio))
        return (red_val, 50, blue_val)


def draw_colored_histogram(screen, gas, count, max_speed):
    # Funkcja rysująca histogram, w którym każdy słupek ma kolor
    # odpowiadający średniej prędkości w danym przedziale

    bins = [0] * HIST_BINS
    speed_ranges = [0.0] * HIST_BINS

    # 1. Zbieranie danych o prędkościach i przypisywanie do przedziałów
    for i in range(count):
        speed = math.hypot(gas[i].vx, gas[i].vy)
        # Przypisanie prędkości do przedziału (bin)
        idx = min(int(speed / (max_speed / HIST_BINS)), HIST_BINS - 1)
        bins[idx] += 1

    # 2. Rysowanie słupków
    for i, val in enumerate(bins):
        # Wysokość słupka (proporcjonalna do liczby cząstek)
        # Skalujemy tak, aby słupek o wysokości 100 cząstek zmieścił się
        bar_height = val * 3

        # Pozycja i wymiary słupka
        x = HIST_X + i * BIN_WIDTH
        y = HIST_Y - bar_height

        # Obliczanie średniej prędkości w tym przedziale dla koloru
        # Możemy użyć prędkości środka przedziału
        center_speed = (i + 0.5) * (max_speed / HIST_BINS)

        # Używamy tej samej logiki kolorowania co dla cząstek
        ratio = min(center_speed / max_speed, 1.0)
        red_val = int(255 * ratio)
        blue_val = int(255 * (1 - ratio))
        bin_color = (red_val, 50, blue_val)

        # Rysowanie słupka
        pygame.draw.rect(screen, bin_color, (x, y, BIN_WIDTH - 2, bar_height))
        # Opcjonalnie: obramowanie słupka
        # pygame.draw.rect(screen, BLACK, (x, y, BIN_WIDTH - 2, bar_height), 1)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    # Mniejsza czcionka do etykiet histogramu
    font = pygame.font.SysFont('Arial', 16)
    label_font = pygame.font.SysFont('Arial', 12)

    # Suwaki
    slider_speed = Slider(screen, SLIDER_X, PANEL_Y+10, 200, 20, min=1, max=15, step=1, initial=5)
    slider_count = Slider(screen, SLIDER_X, PANEL_Y+70, 200, 20, min=10, max=500, step=10, initial=100)

    # Inicjalizacja cząstek
    # Ważne: r = GAS_RADIUS
    gas = [Particle(GAS_RADIUS, 5) for _ in range(100)]
    big = Particle(BIG_RADIUS, 0, is_big=True)

    # Przesunięcie dużej cząstki do obszaru symulacji
    big.x = SIM_WIDTH // 2
    big.y = HEIGHT // 2

    trail = []

    # Zmienne kontrolne
    prev_speed = 5
    # max_speed referencyjna dla skali kolorów (cząstek i histogramu)
    COLOR_SPEED_SCALE = 15
    running = True

    while running:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT: running = False

        screen.fill(WHITE)

        # Pobieranie wartości z suwaków
        speed_val = slider_speed.getValue()
        count = slider_count.getValue()

        if len(gas) < count:
            while len(gas) < count:
                gas.append(Particle(GAS_RADIUS, speed_val))
        elif len(gas) > count:
            gas = gas[:count]

        # Reset prędkości przy zmianie suwaka
        if speed_val != prev_speed:
            for p in gas:
                angle = random.uniform(0, 2 * math.pi)
                p.vx = math.cos(angle) * speed_val
                p.vy = math.sin(angle) * speed_val
            prev_speed = speed_val

        # Etykiety suwaków
        screen.blit(font.render("Prędkość (Temp):", True, BLACK), (SLIDER_X, PANEL_Y-20))
        screen.blit(font.render("Liczba cząstek:", True, BLACK), (SLIDER_X, PANEL_Y+40))

        N = count
        V_val = 600 * HEIGHT / 1000  # Skalowana objętość (powierzchnia)
        # Średnia energia kinetyczna (kT)
        total_speed_sq = sum(p.vx ** 2 + p.vy ** 2 for p in gas)
        kT = (total_speed_sq / N) if N > 0 else 0
        # Ciśnienie (uproszczone jako gęstość * temperatura)
        P = (N * kT) / V_val * 0.1
        b = 0.5
        Nb = N * b

        # Wyświetlanie danych na ekranie
        font_stats = pygame.font.SysFont('Arial', 14)
        stats = [
            f"V (Objętość): {V_val:.2f}",
            f"N (Liczba cząsteczek): {N}",
            f"P (Ciśnienie): {P:.2f}",
            f"kT (Energia term.): {kT:.2f}",
            f"PV/NkT (Gaz dosk.): {(P * V_val) / (N * kT) if (N * kT) > 0 else 0:.2f}",
            f"P(V-Nb)/NkT (Van der Waals): {(P * (V_val - Nb)) / (N * kT) if (N * kT) > 0 else 0:.2f}",
            f"Nb (Objętość cząstek): {Nb:.2f}"
        ]
        for i, line in enumerate(stats):
            screen.blit(font_stats.render(line, True, BLACK), (STATS_X, PANEL_Y + i * 20))
        # --- KONIEC OBLICZEŃ ---
        # Pętla fizyki
        for i in range(count):
            p1 = gas[i]
            p1.move()

            # Zderzenia cząstka-cząstka
            for j in range(i + 1, count):
                p2 = gas[j]
                dx, dy = p2.x - p1.x, p2.y - p1.y
                dist = math.hypot(dx, dy)
                if dist < (p1.r + p2.r):
                    # Wejście w kontakt
                    nx, ny = dx / dist, dy / dist
                    rel_vx, rel_vy = p1.vx - p2.vx, p1.vy - p2.vy
                    vel_along_normal = rel_vx * nx + rel_vy * ny

                    if vel_along_normal > 0:
                        # Wymiana pędu
                        impulse = 2 * vel_along_normal / 2
                        p1.vx -= impulse * nx
                        p1.vy -= impulse * ny
                        p2.vx += impulse * nx
                        p2.vy += impulse * ny
                        # Odsunięcie cząstek, aby uniknąć sklejenia
                        overlap = (p1.r + p2.r) - dist
                        p1.x -= nx * (overlap / 2)
                        p1.y -= ny * (overlap / 2)
                        p2.x += nx * (overlap / 2)
                        p2.y += ny * (overlap / 2)

            # Zderzenie z dużą cząstką
            dx, dy = p1.x - big.x, p1.y - big.y
            if math.hypot(dx, dy) < (p1.r + big.r):
                # Duża cząstka odbija się proporcjonalnie do masy małej
                big.vx += p1.vx * 0.05
                big.vy += p1.vy * 0.05
                # Mała cząstka odbija się sprężyście
                p1.vx, p1.vy = -p1.vx, -p1.vy

        # Ruch i tłumienie dużej cząstki
        big.move()
        big.vx *= 0.98
        big.vy *= 0.98

        # Rysowanie śladu
        trail.append((int(big.x), int(big.y)))
        if len(trail) > 200: trail.pop(0)
        if len(trail) > 1: pygame.draw.lines(screen, GRAY, False, trail, 2)

        # Rysowanie cząstek gazu
        for i in range(count):
            pygame.draw.circle(screen, gas[i].get_color(COLOR_SPEED_SCALE), (int(gas[i].x), int(gas[i].y)), GAS_RADIUS)

        # Rysowanie dużej cząstki
        pygame.draw.circle(screen, BLACK, (int(big.x), int(big.y)), BIG_RADIUS)

        # --- RYSOWANIE HISTOGRAMU Z KOLORAMI ---
        screen.blit(font.render("Histogram energii:", True, BLACK), (HIST_X, HIST_Y - HIST_HEIGHT - 20))
        draw_colored_histogram(screen, gas, count, COLOR_SPEED_SCALE)

        # Etykiety osi
        screen.blit(label_font.render("V [j.]", True, BLACK), (HIST_X + HIST_WIDTH + 10, HIST_Y - 10))
        screen.blit(label_font.render("Ilość", True, BLACK), (HIST_X, HIST_Y - HIST_HEIGHT - 10))
        # Oznaczenia skali
        screen.blit(label_font.render("0", True, BLACK), (HIST_X - 10, HIST_Y))
        screen.blit(label_font.render(str(COLOR_SPEED_SCALE), True, BLACK), (HIST_X + HIST_WIDTH - 20, HIST_Y + 5))

        pygame_widgets.update(events)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()