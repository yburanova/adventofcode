from collections import namedtuple
from collections import deque
from time import perf_counter
from heapq import heappop, heappush
import pygame

filepath = "day12_test.txt"

Room = namedtuple('Room', 'recursive mundane')

colors = {
    "#": (40, 40, 40),
    ".": (255, 255, 255),
    "S": (0, 255, 0),    # Start
    "E": (255, 0, 0),    # End
    "O": (0, 100, 255),  # Path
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

def visualize(path, field, ignored_keys, ignored_positions, cell_size=3):
    positions = {'.': field, '!': path}
    pygame.init()
    colors = {"#": (0, 0, 0), ".": (255, 181, 221), "!": (148, 0, 138)}

    # Window dimensions are independent of the maze dimensions.
    display = pygame.display.Info()
    width = min(1200, max(1, display.current_w - 80))
    height = min(800, max(1, display.current_h - 120))
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption(
        "Maze | drag or arrows: pan | wheel: zoom | Home: reset | Esc: close"
    )

    initial_size = cell_size = max(2, cell_size)
    path = positions.get('!', [])
    walkable = positions.get('.', [])
    if path:
        focus_y, focus_x = path[0]
    else:
        start = next(iter_start_states(field, ignored_keys, ignored_positions), None)
        if start is None:
            focus_y = focus_x = 0
        else:
            room_y, room_x, y, x = start
            focus_y = room_y * field.cell_size + y
            focus_x = room_x * field.cell_size + x

    home_x = max(0, focus_x - width / (2 * cell_size))
    home_y = max(0, focus_y - height / (2 * cell_size))
    camera_x, camera_y = home_x, home_y
    font = pygame.font.Font(None, 22)
    clock = pygame.time.Clock()
    running = True
    redraw = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_HOME:
                    camera_x, camera_y = home_x, home_y
                    cell_size = initial_size
                    redraw = True
            elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
                camera_x = max(0, camera_x - event.rel[0] / cell_size)
                camera_y = max(0, camera_y - event.rel[1] / cell_size)
                redraw = True
            elif event.type == pygame.MOUSEWHEEL:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                new_size = max(2, min(64, cell_size + event.y))
                # Keep the cell beneath the pointer in the same place.
                camera_x = max(0, camera_x + mouse_x / cell_size - mouse_x / new_size)
                camera_y = max(0, camera_y + mouse_y / cell_size - mouse_y / new_size)
                cell_size = new_size
                redraw = True

        keys = pygame.key.get_pressed()
        move_x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        move_y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
        if move_x or move_y:
            camera_x = max(0, camera_x + move_x * 15 / cell_size)
            camera_y = max(0, camera_y + move_y * 15 / cell_size)
            redraw = True

        if redraw:
            screen.fill((0, 0, 0))
            visible_count = 0
            top, left = int(camera_y), int(camera_x)
            bottom = int(camera_y + height / cell_size) + 1
            right = int(camera_x + width / cell_size) + 1

            for symbol, points in positions.items():
                color = colors.get(symbol, (255, 0, 0))
                if isinstance(points, ImplicitField):
                    visible = iter_visible_cells(
                        field, ignored_keys, ignored_positions, top, left, bottom, right
                    )
                else:
                    visible = points

                for y, x in visible:
                    if top <= y < bottom and left <= x < right:
                        visible_count += 1
                        pygame.draw.rect(screen, color, (
                            round((x - camera_x) * cell_size),
                            round((y - camera_y) * cell_size),
                            cell_size, cell_size
                        ))

            if cell_size >= 8:
                for x in range(left, right + 1):
                    pixel_x = round((x - camera_x) * cell_size)
                    pygame.draw.line(screen, (180, 180, 180), (pixel_x, 0), (pixel_x, height))
                for y in range(top, bottom + 1):
                    pixel_y = round((y - camera_y) * cell_size)
                    pygame.draw.line(screen, (180, 180, 180), (0, pixel_y), (width, pixel_y))

            status = f"Row {top}, column {left} | {cell_size}px/cell"
            if visible_count == 0:
                status += " | No cells here. Press Home to return to the entrance."
            label = font.render(status, True, (255, 255, 255))
            pygame.draw.rect(screen, (35, 35, 35), (0, height - 28, width, 28))
            screen.blit(label, (8, height - 24))
            pygame.display.flip()
            redraw = False
        clock.tick(60)

    pygame.quit()

class ImplicitField:
    def __init__(self, rooms, cell_size, expansion_num):
        self.cell_size = cell_size
        self.depth = expansion_num + 1
        self.size = cell_size ** self.depth
        self.rooms = rooms
        self.templates = {
            key: {
                position: symbol
                for symbol, positions in room.recursive.items()
                for position in positions
            }
            for key, room in rooms.items()
        }

    def get_symbol_at(self, y, x):
        if not (0 <= y < self.size and 0 <= x < self.size):
            return None

        symbol = 'T'
        stride = self.size // self.cell_size

        for _ in range(self.depth):
            local_y, y = divmod(y, stride)
            local_x, x = divmod(x, stride)
            symbol = self.templates[symbol].get((local_y, local_x))
            if symbol is None:
                return None
            stride //= self.cell_size

        return symbol

    def iter_rooms(self, ignored_keys=()):
        pending = [('T', 0, 0, self.depth)]

        while pending:
            symbol, y, x, remaining = pending.pop()
            if remaining == 0:
                if symbol not in ignored_keys:
                    yield symbol, y, x
                continue

            # Compose the coordinate equations one level at a time.
            for key, positions in self.rooms[symbol].recursive.items():
                for dy, dx in positions:
                    pending.append((
                        key,
                        y * self.cell_size + dy,
                        x * self.cell_size + dx,
                        remaining - 1
                    ))

def iter_visible_cells(field, ignored_keys, ignored_positions, top, left, bottom, right):
    size = field.cell_size
    top, left = max(0, top), max(0, left)
    bottom = min(field.size * size, bottom)
    right = min(field.size * size, right)
    if top >= bottom or left >= right:
        return

    for room_y in range(top // size, (bottom - 1) // size + 1):
        for room_x in range(left // size, (right - 1) // size + 1):
            if (room_y, room_x) in ignored_positions:
                continue
            symbol = field.get_symbol_at(room_y, room_x)
            if symbol is None or symbol in ignored_keys:
                continue
            for dy, dx in field.rooms[symbol].mundane.get('.', []):
                y, x = room_y * size + dy, room_x * size + dx
                if top <= y < bottom and left <= x < right:
                    yield y, x


def build_room_graphs(rooms, cell_size, keep_paths=False):
    graphs = {}
    paths = {}
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    for symbol, room in rooms.items():
        walkable = set(room.mundane.get('.', []))
        boundary = {
            (y, x) for y, x in walkable
            if y in (0, cell_size - 1) or x in (0, cell_size - 1)
        }
        graph = {}
        for start in boundary:
            queue = deque([start])
            distances = {start: 0}
            parent = {start: None} if keep_paths else None
            while queue:
                y, x = queue.popleft()
                for dy, dx in directions:
                    neighbor = (y + dy, x + dx)
                    if neighbor in walkable and neighbor not in distances:
                        distances[neighbor] = distances[(y, x)] + 1
                        if keep_paths:
                            parent[neighbor] = (y, x)
                        queue.append(neighbor)

            graph[start] = {
                end: distances[end]
                for end in boundary if end != start and end in distances
            }
            if keep_paths:
                for end in graph[start]:
                    local_path = []
                    current = end
                    while current is not None:
                        local_path.append(current)
                        current = parent[current]
                    paths[(symbol, start, end)] = local_path[::-1]
        graphs[symbol] = graph

    return graphs, paths


def iter_start_states(field, ignored_keys, ignored_positions):
    for room_y in range(field.size):
        if (room_y, 0) in ignored_positions:
            continue
        symbol = field.get_symbol_at(room_y, 0)
        if symbol is None or symbol in ignored_keys:
            continue
        for y, x in field.rooms[symbol].mundane.get('.', []):
            if x == 0:
                yield room_y, 0, y, x


def iter_room_moves(field, graphs, ignored_keys, ignored_positions, state):
    room_y, room_x, y, x = state
    symbol = field.get_symbol_at(room_y, room_x)
    for (end_y, end_x), distance in graphs[symbol][(y, x)].items():
        yield (room_y, room_x, end_y, end_x), distance

    size = field.cell_size
    for dy, dx in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        ny, nx = y + dy, x + dx
        if 0 <= ny < size and 0 <= nx < size:
            continue
        neighbor = (room_y + dy, room_x + dx)
        if neighbor in ignored_positions:
            continue
        neighbor_symbol = field.get_symbol_at(*neighbor)
        if neighbor_symbol is None or neighbor_symbol in ignored_keys:
            continue
        entrance = (ny % size, nx % size)
        if entrance in graphs[neighbor_symbol]:
            yield (*neighbor, *entrance), 1


def reconstruct_path(field, parent, state, local_paths):
    route = []
    while state is not None:
        route.append(state)
        state = parent[state]
    route.reverse()
    size = field.cell_size
    room_y, room_x, y, x = route[0]
    path = [(room_y * size + y, room_x * size + x)]

    for start, end in zip(route, route[1:]):
        room_y, room_x, y, x = end
        if start[:2] == end[:2]:
            symbol = field.get_symbol_at(room_y, room_x)
            local_path = local_paths[(symbol, start[2:], end[2:])]
            path.extend((room_y * size + dy, room_x * size + dx)
                        for dy, dx in local_path[1:])
        else:
            path.append((room_y * size + y, room_x * size + x))
    return path


def walk_maze(field, graphs, ignored_keys, ignored_positions, local_paths=None):
    distances = {}
    queue = []
    parent = {} if local_paths is not None else None
    for state in iter_start_states(field, ignored_keys, ignored_positions):
        distances[state] = 0
        heappush(queue, (0, state))
        if parent is not None:
            parent[state] = None

    while queue:
        distance, state = heappop(queue)
        if distance != distances[state]:
            continue
        room_y, room_x, y, x = state
        if room_x == field.size - 1 and x == field.cell_size - 1:
            path = reconstruct_path(field, parent, state, local_paths) if parent is not None else []
            # Keep the original result: number of cells, rather than edges.
            return distance + 1, path

        for neighbor, cost in iter_room_moves(
            field, graphs, ignored_keys, ignored_positions, state
        ):
            next_distance = distance + cost
            if next_distance < distances.get(neighbor, float('inf')):
                distances[neighbor] = next_distance
                if parent is not None:
                    parent[neighbor] = state
                heappush(queue, (next_distance, neighbor))

    return 0, []


def get_ignored_keys(components):
    return {
        key
        for key, groups in components.items()
        if not any(len(group) >= 2 for group in groups)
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

def is_open(field, ignored_keys, ignored_positions, ports, room_y, room_x, port):
    y, x, dy, dx = port

    # Preserve global starting and ending entrances.
    if room_x == 0 and dx == -1:
        return True
    if room_x == field.size - 1 and dx == 1:
        return True

    neighbor = (room_y + dy, room_x + dx)
    if neighbor in ignored_positions:
        return False

    neighbor_key = field.get_symbol_at(*neighbor)
    if neighbor_key is None or neighbor_key in ignored_keys:
        return False

    opposite = (
        (y + dy) % field.cell_size,
        (x + dx) % field.cell_size,
        -dy,
        -dx
    )
    return opposite in ports[neighbor_key]


def can_pass(field, components, ignored_keys, ignored_positions, ports, symbol, y, x):
    return any(
        sum(
            is_open(field, ignored_keys, ignored_positions, ports, y, x, port)
            for port in group
        ) >= 2
        for group in components[symbol]
    )


def get_ignored_positions(field, components, ignored_keys):
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    ignored_positions = set()

    # All available ports for each room type.
    ports = {
        key: set().union(*groups)
        for key, groups in components.items()
    }

    # Evaluate rooms one at a time without storing the field.
    for symbol, y, x in field.iter_rooms(ignored_keys):
        if (y, x) in ignored_positions:
            continue

        pending = [(y, x)]

        # Propagate exclusions to neighboring rooms.
        while pending:
            room_y, room_x = pending.pop()
            position = (room_y, room_x)

            if position in ignored_positions:
                continue

            key = field.get_symbol_at(room_y, room_x)
            if key is None or key in ignored_keys:
                continue

            if can_pass(field, components, ignored_keys, ignored_positions,
                        ports, key, room_y, room_x):
                continue

            ignored_positions.add(position)

            # Removing a room may block its neighbors.
            for dy, dx in directions:
                pending.append((room_y + dy, room_x + dx))

    return ignored_positions

def solve_part_I(expansion_num=2, show=False):
    started = perf_counter()
    step_started = perf_counter()
    rooms = load_data()
    print(f"Loaded data in {perf_counter() - step_started:.3f}s", flush=True)

    step_started = perf_counter()
    cell_size = max(
        x
        for positions in rooms['T'].mundane.values()
        for y, x in positions
    ) + 1

    recursed = ImplicitField(rooms, cell_size, expansion_num)
    print(f"Created implicit field in {perf_counter() - step_started:.3f}s", flush=True)

    step_started = perf_counter()
    components = {
        key: get_port_components(
            room.mundane.get('.', []),
            cell_size
        )
        for key, room in rooms.items()
    }

    ignored_keys = get_ignored_keys(components)
    print(f"Analyzed room connections in {perf_counter() - step_started:.3f}s", flush=True)
    print(f"Ignored keys: {ignored_keys}")

    step_started = perf_counter()
    ignored_positions = get_ignored_positions(
        recursed, components, ignored_keys
    )
    print(f"Found {len(ignored_positions)} ignored positions in {perf_counter() - step_started:.3f}s", flush=True)

    step_started = perf_counter()
    graphs, local_paths = build_room_graphs(rooms, cell_size, keep_paths=show)
    print(f"Precomputed room distances in {perf_counter() - step_started:.3f}s", flush=True)

    step_started = perf_counter()
    length, path = walk_maze(
        recursed, graphs, ignored_keys, ignored_positions,
        local_paths if show else None
    )
    print(f"Found path in {perf_counter() - step_started:.3f}s", flush=True)
    print(f"Total solve time: {perf_counter() - started:.3f}s", flush=True)

    if show:
        step_started = perf_counter()
        visualize(path, recursed, ignored_keys, ignored_positions)
        print(f"Visualization open for {perf_counter() - step_started:.3f}s", flush=True)

    print(f"Path length: {length}")
    return length

result_1 = solve_part_I(expansion_num=2, show=True)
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
