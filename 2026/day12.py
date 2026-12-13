from collections import namedtuple, defaultdict
from collections import deque
import pygame

filepath = "day12.txt"

Room = namedtuple('Room', 'recursive mundane')

colors = {
    "#": (40, 40, 40),
    ".": (255, 255, 255),
    "S": (0, 255, 0),    # Start
    "E": (255, 0, 0),    # End
    "O": (0, 100, 255),  # Path
}

directions = ['up', 'right', 'down', 'left']
direction_map = {
    'up': (-1, 0, '^'),
    'right': (0, 1, '>'),
    'down': (1, 0, 'v'),
    'left': (0, -1, '<')
}

def load_data():
    all_lines = [line.strip() for line in open(filepath)]
    rooms = {}
    room = None
    recursive = {}
    mundane = {}
    coord_y=0

    for y, line in enumerate(all_lines):
        if len(line) == 0 and len(recursive) != 0 and len(mundane) != 0:
            rooms[room] = Room(recursive, mundane)
            recursive = {}
            mundane = {}
            continue

        if len(line) == 0:
            coord_y = 0
            continue


        if 'Room' in line:
            room = line[6]
            continue

        for x, sign in enumerate(line):

            if sign in ['#', '.']:
                mundane.setdefault(sign, []).append((coord_y,x))
            else:
                recursive.setdefault(sign, []).append((coord_y,x))

        coord_y += 1

    rooms[room] = Room(recursive, mundane)

    return rooms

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

def make_recursion(start_room, rooms, cell_size):
    new_field = defaultdict(list)
    for symbol, symbol_positions in start_room.items():
        template = rooms[symbol].recursive

        for init_key_position in symbol_positions:
            offset_y = cell_size * init_key_position[0]
            offset_x = cell_size * init_key_position[1]

            for key_to_set, key_to_set_positions in template.items():
                new_field[key_to_set].extend(
                    (y + offset_y, x + offset_x)
                    for y, x in key_to_set_positions
                )
    return new_field

def make_mundane(start_room, rooms, cell_size, ignored_keys, ignored_positions):
    walkable = []

    for symbol, symbol_positions in start_room.items():
        if symbol in ignored_keys:
            continue
        template = rooms[symbol].mundane['.']

        for init_key_position in symbol_positions:
            if init_key_position in ignored_positions:
                continue
            offset_y = cell_size * init_key_position[0]
            offset_x = cell_size * init_key_position[1]

            walkable.extend(
                (y + offset_y, x + offset_x)
                for y, x in template
            )

    return {'.': walkable}

def is_valid_move(maze, y, x, visited, size):
    rows, cols = size
    return (
            0 <= y < rows
            and 0 <= x < cols
            and (y, x) not in visited
            and (y, x) in maze
            )

def walk_maze(maze):
    max_y, max_x = map(max, zip(*maze))
    start_points = [(y,x) for y,x in maze if x == 0]
    end_points = [(y,x) for y,x in maze if x == max_x]

    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    queue = deque(start_points)
    parent = {start: None for start in start_points}

    while queue:
        current_position = queue.popleft()
        y, x = current_position

        if current_position in end_points: # If we've reached the end, save the path
            path = []
            while current_position is not None:
                path.append(current_position)
                current_position = parent[current_position]

            return path[::-1]


        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            next_position = (ny, nx)

            if next_position in maze and next_position not in parent:
                queue.append(next_position)
                parent[next_position] = current_position

    return []

def can_connect(positions, cell_size):
    walkable = set(positions)
    visited = set()

    entrances = {
        (y, x) for y, x in walkable
        if y in (0, cell_size - 1)
        or x in (0, cell_size - 1)
    }

    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]

    for start in entrances:
        if start in visited:
            continue

        queue = deque([start])
        visited.add(start)
        ports = 0

        while queue:
            y, x = queue.popleft()

            # Count connections to the outside of the room
            ports += sum((
                y == 0,
                y == cell_size - 1,
                x == 0,
                x == cell_size - 1
            ))

            if ports >= 2:
                return True

            for dy, dx in directions:
                neighbor = (y + dy, x + dx)

                if neighbor in walkable and neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

    return False


def get_ignored_keys(rooms, cell_size):
    return {
        key
        for key, room in rooms.items()
        if not can_connect(room.mundane.get('.', []), cell_size)
    }

def get_port_components(positions, cell_size):
    remaining = set(positions)
    components = []
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    while remaining:
        queue = deque([remaining.pop()])
        ports = set()

        while queue:
            y, x = queue.popleft()

            for dy, dx in directions:
                ny, nx = y + dy, x + dx

                if not (0 <= ny < cell_size and 0 <= nx < cell_size):
                    ports.add((y, x, dy, dx))

                elif (ny, nx) in remaining:
                    remaining.remove((ny, nx))
                    queue.append((ny, nx))

        if ports:
            components.append(ports)

    return components

def get_ignored_positions(start_room, rooms, cell_size, ignored_keys):
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    # Cache connected entrance groups for each room type
    components = {
        key: get_port_components(room.mundane.get('.', []), cell_size)
        for key, room in rooms.items()
        if key not in ignored_keys
    }

    # Cache all entrances for each room type
    ports = {
        key: set().union(*groups)
        for key, groups in components.items()
    }

    # Convert symbol -> positions into position -> symbol
    active = {
        pos: key
        for key, positions in start_room.items()
        for pos in positions
        if key not in ignored_keys
    }

    max_x = max(
        x for positions in start_room.values()
        for y, x in positions
    )

    ignored_positions = set()
    queue = deque(active)

    def is_open(room_y, room_x, port):
        y, x, dy, dx = port

        # Preserve global starting and ending entrances
        if room_x == 0 and dx == -1:
            return True

        if room_x == max_x and dx == 1:
            return True

        neighbor = (room_y + dy, room_x + dx)
        neighbor_key = active.get(neighbor)

        if neighbor_key is None:
            return False

        # Matching entrance on the opposite side
        opposite = (
            (y + dy) % cell_size,
            (x + dx) % cell_size,
            -dy,
            -dx
        )

        return opposite in ports[neighbor_key]

    while queue:
        position = queue.popleft()

        if position not in active:
            continue

        room_y, room_x = position
        key = active[position]

        can_pass = any(
            sum(
                is_open(room_y, room_x, port)
                for port in group
            ) >= 2
            for group in components[key]
        )

        if not can_pass:
            ignored_positions.add(position)
            del active[position]

            # Removing this room may block its neighbors
            for dy, dx in directions:
                neighbor = (room_y + dy, room_x + dx)

                if neighbor in active:
                    queue.append(neighbor)

    return ignored_positions

def solve_part_I(expansion_num=2, show=False):
    rooms = load_data()

    recursed = rooms['T'].recursive

    cell_size = max(
        x
        for positions in rooms['T'].mundane.values()
        for y, x in positions
    ) + 1

    for i in range(expansion_num):
        recursed = make_recursion(recursed, rooms, cell_size)
        print(f"Expansed {i}")

    ignored_keys = get_ignored_keys(rooms, cell_size)
    print(f"Ignored keys: {ignored_keys}")

    ignored_positions = get_ignored_positions(
        recursed, rooms, cell_size, ignored_keys
    )

    maze = make_mundane(recursed, rooms, cell_size, ignored_keys, ignored_positions)
    #print(maze)

    path = walk_maze(maze['.'])

    if show:
        maze['!'] = path
        visualize(maze)

    return len(path)

result_1 = solve_part_I(expansion_num=8, show=False)
print(result_1)


# def solve_part_II():
#     lines = load_data(filepath)[::-1]
#
#     ids = []
#     ids.append((2026, 2026))
#
#     for line in lines:
#         ids = reverse_process_line(ids, line)
#         print(f"for line {line}: found ids: {count_ids(ids)}")
#
#     return count_ids(ids)
#
#
# result_2 = solve_part_II()
# print(result_2)
