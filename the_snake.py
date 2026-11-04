from random import randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTRE = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
TEXT_COLOR = (255, 255, 255)

# Скорость движения змейки:
SPEED = 20

# Инициализация Pygame ДО создания объектов экрана и шрифтов!
pygame.init()

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()

# Шрифт для отображения счёта:
font = pygame.font.Font(None, 36)


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self, position=CENTRE, body_color=SNAKE_COLOR):
        """
        Инициализирует базовые атрибуты объекта.

        :param position: Кортеж с координатами (x, y) позиции объекта.
        :param body_color: Кортеж RGB цвета объекта.
        """
        self.position = position
        self.body_color = body_color

    def draw(self, surface):
        """
        Абстрактный метод для отрисовки объекта.
        Должен быть переопределен в дочерних классах.

        :param surface: Поверхность Pygame для отрисовки.
        """
        pass


class Apple(GameObject):
    """Класс, описывающий яблоко и его поведение."""

    def __init__(self):
        """Инициализирует яблоко, задает цвет и случайную позицию."""
        super().__init__((0, 0), APPLE_COLOR)
        self.randomize_position()

    def randomize_position(self):
        """Устанавливает случайное положение яблока в пределах поля."""
        x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
        y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        self.position = (x, y)

    def draw(self, surface):
        """
        Отрисовывает яблоко на игровой поверхности.

        :param surface: Поверхность Pygame для отрисовки.
        """
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.body_color, rect)
        pygame.draw.rect(surface, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс, описывающий змейку и её поведение."""

    def __init__(self):
        """Инициализирует начальное состояние змейки."""
        super().__init__(CENTRE, SNAKE_COLOR)
        self.length = 1
        self.positions = [CENTRE]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Обновляет направление движения змейки, если оно задано."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self):
        """
        Возвращает позицию головы змейки.

        :return: Кортеж с координатами головы.
        """
        return self.positions[0]

    def move(self):
        """
        Обновляет позицию змейки.
        Добавляет новую голову и удаляет хвост, если длина не увеличилась.
        """
        head = self.get_head_position()
        x, y = self.direction

        # Вычисляем координаты новой головы
        new_head = (head[0] + GRID_SIZE * x, head[1] + GRID_SIZE * y)

        # Логика прохода сквозь стены (зацикливание поля)
        new_head = (new_head[0] % SCREEN_WIDTH, new_head[1] % SCREEN_HEIGHT)

        # Проверка на столкновение с самой собой
        if new_head in self.positions:
            self.reset()
        else:
            self.positions.insert(0, new_head)
            # Если длина списка превышает заданную длину, удаляем хвост
            if len(self.positions) > self.length:
                self.last = self.positions.pop()

    def draw(self, surface):
        """
        Отрисовывает змейку и затирает след от предыдущего хвоста.

        :param surface: Поверхность Pygame для отрисовки.
        """
        # Отрисовка всех текущих сегментов змейки
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, self.body_color, rect)
            pygame.draw.rect(surface, BORDER_COLOR, rect, 1)

        # Затирание следа (отрисовка чёрного квадрата на месте хвоста)
        if self.last is not None:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, BOARD_BACKGROUND_COLOR, last_rect)
            self.last = None  # Сбрасываем, чтобы не затирать каждый кадр

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [CENTRE]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


def handle_keys(snake):
    """
    Обрабатывает нажатия клавиш для изменения направления.

    :param snake: Экземпляр класса Snake.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and snake.direction != DOWN:
                snake.next_direction = UP
            elif event.key == pygame.K_DOWN and snake.direction != UP:
                snake.next_direction = DOWN
            elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                snake.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                snake.next_direction = RIGHT
            elif event.key == pygame.K_r:
                snake.reset()  # Перезапуск игры по клавише R


def draw_score(surface, score):
    """
    Отрисовывает счёт (длину змейки) в левом верхнем углу.

    :param surface: Поверхность Pygame для отрисовки.
    :param score: Текущий счёт (длина змейки).
    """
    score_text = font.render(f'Счёт: {score}', True, TEXT_COLOR)
    surface.blit(score_text, (10, 10))


def main():
    """Основная функция, содержащая игровой цикл."""
    # Создание экземпляров классов
    snake = Snake()
    apple = Apple()

    # Основной игровой цикл
    while True:
        # Ограничение частоты кадров (скорости игры)
        clock.tick(SPEED)

        # Обработка событий (нажатия клавиш)
        handle_keys(snake)

        # Обновление направления и перемещение змейки
        snake.update_direction()
        snake.move()

        # Проверка: съела ли змейка яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

        # Отрисовка фона
        screen.fill(BOARD_BACKGROUND_COLOR)

        # Отрисовка объектов
        snake.draw(screen)
        apple.draw(screen)

        # Отрисовка счёта
        draw_score(screen, snake.length)

        # Обновление экрана
        pygame.display.update()


if __name__ == '__main__':
    main()

