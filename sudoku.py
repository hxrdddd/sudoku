import pygame
import sys
import random
import copy

# Инициализация PyGame
pygame.init()

# Константы
SCREEN_WIDTH = 540
SCREEN_HEIGHT = 600
GRID_SIZE = 540
CELL_SIZE = GRID_SIZE // 9
FONT_SIZE = 40
SMALL_FONT_SIZE = 30

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
LIGHT_BLUE = (173, 216, 230)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 150, 0)
DARK_GRAY = (100, 100, 100)
HIGHLIGHT = (255, 255, 150)


class Sudoku:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Судоку")
        self.clock = pygame.time.Clock()

        # Шрифты
        self.font = pygame.font.SysFont('arial', FONT_SIZE)
        self.small_font = pygame.font.SysFont('arial', SMALL_FONT_SIZE)

        # Игровое поле
        self.board = [[0 for _ in range(9)] for _ in range(9)]
        self.solution = [[0 for _ in range(9)] for _ in range(9)]
        self.original = [[0 for _ in range(9)] for _ in range(9)]
        self.selected = None
        self.errors = 0
        self.generate_puzzle()

    def generate_puzzle(self):
        """Генерация новой головоломки Судоку"""
        # Создаем полностью заполненное правильное поле
        self.solution = self.generate_full_board()
        # Копируем решение в игровое поле
        self.board = copy.deepcopy(self.solution)
        # Удаляем некоторые числа для создания головоломки
        self.remove_numbers(40)  # Уровень сложности - количество удаленных чисел
        # Сохраняем оригинальную головоломку
        self.original = copy.deepcopy(self.board)
        self.selected = None
        self.errors = 0

    def generate_full_board(self):
        """Генерация полностью заполненного правильного поля Судоку"""
        board = [[0 for _ in range(9)] for _ in range(9)]

        # Заполняем диагональные блоки 3x3 (они независимы)
        for i in range(0, 9, 3):
            numbers = list(range(1, 10))
            random.shuffle(numbers)
            for j in range(3):
                for k in range(3):
                    board[i + j][i + k] = numbers[j * 3 + k]

        # Заполняем остальные клетки с помощью backtracking
        self.solve_sudoku(board)
        return board

    def solve_sudoku(self, board):
        """Решение Судоку с помощью алгоритма backtracking"""
        empty = self.find_empty(board)
        if not empty:
            return True

        row, col = empty

        for num in range(1, 10):
            if self.is_valid(board, num, (row, col)):
                board[row][col] = num

                if self.solve_sudoku(board):
                    return True

                board[row][col] = 0

        return False

    def find_empty(self, board):
        """Поиск пустой клетки"""
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    return (i, j)
        return None

    def is_valid(self, board, num, pos):
        """Проверка, можно ли поставить число num в позицию pos"""
        # Проверка строки
        for j in range(9):
            if board[pos[0]][j] == num and j != pos[1]:
                return False

        # Проверка столбца
        for i in range(9):
            if board[i][pos[1]] == num and i != pos[0]:
                return False

        # Проверка блока 3x3
        box_x = pos[1] // 3
        box_y = pos[0] // 3

        for i in range(box_y * 3, box_y * 3 + 3):
            for j in range(box_x * 3, box_x * 3 + 3):
                if board[i][j] == num and (i, j) != pos:
                    return False

        return True

    def remove_numbers(self, count):
        """Удаление чисел из полностью заполненного поля"""
        cells = [(i, j) for i in range(9) for j in range(9)]
        random.shuffle(cells)

        removed = 0
        for cell in cells:
            if removed >= count:
                break

            row, col = cell
            temp = self.board[row][col]
            self.board[row][col] = 0

            # Проверяем, остается ли головоломка решаемой
            board_copy = copy.deepcopy(self.board)

            # Подсчитываем количество решений
            solutions = []
            self.count_solutions(board_copy, solutions)

            # Если решение не единственное, возвращаем число
            if len(solutions) != 1:
                self.board[row][col] = temp
            else:
                removed += 1

    def count_solutions(self, board, solutions, limit=2):
        """Подсчет количества решений (ограниченный backtracking)"""
        if len(solutions) >= limit:
            return

        empty = self.find_empty(board)
        if not empty:
            solutions.append(copy.deepcopy(board))
            return

        row, col = empty

        for num in range(1, 10):
            if self.is_valid(board, num, (row, col)):
                board[row][col] = num
                self.count_solutions(board, solutions, limit)
                board[row][col] = 0

    def draw_grid(self):
        """Отрисовка игровой сетки"""
        # Фон
        self.screen.fill(WHITE)

        # Рисуем тонкие линии для клеток
        for i in range(10):
            # Толщина линии
            thickness = 1 if i % 3 != 0 else 3

            # Горизонтальные линии
            pygame.draw.line(self.screen, BLACK,
                             (0, i * CELL_SIZE),
                             (GRID_SIZE, i * CELL_SIZE),
                             thickness)

            # Вертикальные линии
            pygame.draw.line(self.screen, BLACK,
                             (i * CELL_SIZE, 0),
                             (i * CELL_SIZE, GRID_SIZE),
                             thickness)

        # Подсветка выбранной клетки
        if self.selected:
            row, col = self.selected
            pygame.draw.rect(self.screen, HIGHLIGHT,
                             (col * CELL_SIZE, row * CELL_SIZE,
                              CELL_SIZE, CELL_SIZE))

            # Подсветка строки и столбца
            pygame.draw.rect(self.screen, LIGHT_BLUE,
                             (0, row * CELL_SIZE, GRID_SIZE, CELL_SIZE), 1)
            pygame.draw.rect(self.screen, LIGHT_BLUE,
                             (col * CELL_SIZE, 0, CELL_SIZE, GRID_SIZE), 1)

            # Подсветка блока 3x3
            box_x = col // 3
            box_y = row // 3
            pygame.draw.rect(self.screen, LIGHT_BLUE,
                             (box_x * 3 * CELL_SIZE, box_y * 3 * CELL_SIZE,
                              3 * CELL_SIZE, 3 * CELL_SIZE), 3)

    def draw_numbers(self):
        """Отрисовка чисел на поле"""
        for i in range(9):
            for j in range(9):
                if self.board[i][j] != 0:
                    # Определяем цвет числа
                    if self.original[i][j] != 0:
                        color = BLACK  # Исходные числа
                    else:
                        # Проверяем, правильное ли число введено пользователем
                        if self.board[i][j] == self.solution[i][j]:
                            color = BLUE  # Правильно введенные числа
                        else:
                            color = RED  # Неправильно введенные числа

                    # Рисуем число
                    num_text = self.font.render(str(self.board[i][j]), True, color)
                    text_rect = num_text.get_rect(center=(j * CELL_SIZE + CELL_SIZE // 2,
                                                          i * CELL_SIZE + CELL_SIZE // 2))
                    self.screen.blit(num_text, text_rect)

    def draw_ui(self):
        """Отрисовка пользовательского интерфейса"""
        # Область под игровым полем
        pygame.draw.rect(self.screen, GRAY, (0, GRID_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT - GRID_SIZE))

        # Кнопка "Новая игра"
        new_game_rect = pygame.Rect(20, GRID_SIZE + 20, 150, 40)
        pygame.draw.rect(self.screen, GREEN, new_game_rect, border_radius=5)
        new_game_text = self.small_font.render("Новая игра", True, WHITE)
        text_rect = new_game_text.get_rect(center=new_game_rect.center)
        self.screen.blit(new_game_text, text_rect)

        # Кнопка "Решить"
        solve_rect = pygame.Rect(190, GRID_SIZE + 20, 150, 40)
        pygame.draw.rect(self.screen, BLUE, solve_rect, border_radius=5)
        solve_text = self.small_font.render("Решить", True, WHITE)
        text_rect = solve_text.get_rect(center=solve_rect.center)
        self.screen.blit(solve_text, text_rect)

        # Кнопка "Проверить"
        check_rect = pygame.Rect(360, GRID_SIZE + 20, 150, 40)
        pygame.draw.rect(self.screen, DARK_GRAY, check_rect, border_radius=5)
        check_text = self.small_font.render("Проверить", True, WHITE)
        text_rect = check_text.get_rect(center=check_rect.center)
        self.screen.blit(check_text, text_rect)

        # Счетчик ошибок
        errors_text = self.small_font.render(f"Ошибки: {self.errors}", True, BLACK)
        self.screen.blit(errors_text, (20, GRID_SIZE + 80))

        # Инструкция
        instr_text = self.small_font.render("Кликните по клетке, затем введите цифру (1-9)", True, BLACK)
        self.screen.blit(instr_text, (20, GRID_SIZE + 120))
        instr_text2 = self.small_font.render("Del/Backspace - удалить, Space - подсказка", True, BLACK)
        self.screen.blit(instr_text2, (20, GRID_SIZE + 150))

    def check_solution(self):
        """Проверка решения"""
        for i in range(9):
            for j in range(9):
                if self.board[i][j] != self.solution[i][j]:
                    return False
        return True

    def get_hint(self):
        """Получить подсказку (открыть одну случайную клетку)"""
        empty_cells = [(i, j) for i in range(9) for j in range(9)
                       if self.board[i][j] == 0]

        if empty_cells:
            row, col = random.choice(empty_cells)
            self.board[row][col] = self.solution[row][col]
            return True
        return False

    def handle_click(self, pos):
        """Обработка клика мыши"""
        x, y = pos

        # Проверка клика по игровому полю
        if y < GRID_SIZE:
            col = x // CELL_SIZE
            row = y // CELL_SIZE
            self.selected = (row, col)
            return

        # Проверка клика по кнопкам
        if y >= GRID_SIZE + 20 and y <= GRID_SIZE + 60:
            # Кнопка "Новая игра"
            if 20 <= x <= 170:
                self.generate_puzzle()

            # Кнопка "Решить"
            elif 190 <= x <= 340:
                self.board = copy.deepcopy(self.solution)

            # Кнопка "Проверить"
            elif 360 <= x <= 510:
                if self.check_solution():
                    print("Поздравляем! Решение правильное!")
                else:
                    print("Решение содержит ошибки.")

    def handle_key(self, key):
        """Обработка нажатия клавиши"""
        if not self.selected:
            return

        row, col = self.selected

        # Не позволяем изменять исходные числа
        if self.original[row][col] != 0:
            return

        # Цифры 1-9
        if pygame.K_1 <= key <= pygame.K_9:
            num = key - pygame.K_0
            if self.is_valid(self.board, num, (row, col)):
                self.board[row][col] = num
                # Проверяем, правильное ли число
                if self.board[row][col] != self.solution[row][col]:
                    self.errors += 1
            else:
                self.board[row][col] = num
                self.errors += 1

        # Удаление числа
        elif key == pygame.K_DELETE or key == pygame.K_BACKSPACE:
            self.board[row][col] = 0

        # Пробел - подсказка
        elif key == pygame.K_SPACE:
            if self.board[row][col] == 0:
                self.board[row][col] = self.solution[row][col]

    def run(self):
        """Главный игровой цикл"""
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Левая кнопка мыши
                        self.handle_click(event.pos)

                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)

            # Отрисовка
            self.draw_grid()
            self.draw_numbers()
            self.draw_ui()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Sudoku()
    game.run()