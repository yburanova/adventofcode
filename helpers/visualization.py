import pygame

def visualize(positions, cell_size=3):
    pygame.init()

    colors = {
        "#": (0, 0, 0),
        ".": (255, 181, 221),
        "!": (148, 0, 138),
        "9": (1,2,3),
        "2": (100, 34, 24),
        "T": (90, 150, 1),
        "t": (15, 16, 255)
    }

    all_points = [
        point
        for points in positions.values()
        for point in points
    ]

    max_y, max_x = map(max, zip(*all_points))

    width = (max_x + 1) * cell_size
    height = (max_y + 1) * cell_size

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Grid Visualization")

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((0, 0, 0))

        # Draw positions
        for symbol, points in positions.items():
            color = colors.get(symbol, (255, 0, 0))

            for y,x in points:
                pygame.draw.rect(
                    screen,
                    color,
                    (x * cell_size, y * cell_size, cell_size, cell_size)
                )

        # Draw grid lines
        for x in range(0, width, cell_size):
            pygame.draw.line(screen, (180, 180, 180), (x, 0), (x, height))

        for y in range(0, height, cell_size):
            pygame.draw.line(screen, (180, 180, 180), (0, y), (width, y))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()