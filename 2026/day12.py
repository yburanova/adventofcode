from collections import namedtuple
from collections import deque
from time import perf_counter
from heapq import heappop, heappush
from itertools import islice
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

def load_data():
    with open(filepath) as source:
        all_lines = [line.strip() for line in source]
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

def visualize(path, field, cell_size=3):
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
    if path:
        focus_y, focus_x = path[0]
    else:
        start = next(iter_start_states(field), None)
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
                        field, top, left, bottom, right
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

def iter_visible_cells(field, top, left, bottom, right):
    size = field.cell_size
    top, left = max(0, top), max(0, left)
    bottom = min(field.size * size, bottom)
    right = min(field.size * size, right)
    if top >= bottom or left >= right:
        return

    for room_y in range(top // size, (bottom - 1) // size + 1):
        for room_x in range(left // size, (right - 1) // size + 1):
            symbol = field.get_symbol_at(room_y, room_x)
            if symbol is None:
                continue
            for dy, dx in field.rooms[symbol].mundane.get('.', []):
                y, x = room_y * size + dy, room_x * size + dx
                if top <= y < bottom and left <= x < right:
                    yield y, x


def prune_block(graph, boundary, size):
    """Keep routes between outside ports, including two ports at a corner."""
    boundary = set(boundary)
    original_nodes, original_entries = len(graph), len(boundary)
    pending = deque(node for node, edges in graph.items()
                    if node not in boundary and len(edges) <= 1)
    while pending:
        node = pending.popleft()
        if node not in graph or node in boundary or len(graph[node]) > 1:
            continue
        for neighbor in graph.pop(node):
            graph[neighbor].pop(node)
            if neighbor not in boundary and len(graph[neighbor]) <= 1:
                pending.append(neighbor)

    remaining = set(graph)
    while remaining:
        start = remaining.pop()
        component = {start}
        pending = [start]
        outside_ports = 0
        while pending:
            node = pending.pop()
            if node in boundary:
                y, x = node
                outside_ports += sum((y == 0, y == size - 1,
                                      x == 0, x == size - 1))
            for neighbor in graph[node]:
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    pending.append(neighbor)
        if outside_ports < 2:
            for node in component:
                del graph[node]
            boundary.difference_update(component)

    stats = (original_nodes - len(graph), original_entries - len(boundary))
    return graph, frozenset(boundary), stats


def build_room_graphs(rooms, cell_size, keep_paths=False):
    graphs = {}
    paths = {}
    pruning = {}
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    for symbol, room in rooms.items():
        walkable = set(room.mundane.get('.', []))
        boundary = {
            (y, x) for y, x in walkable
            if y in (0, cell_size - 1) or x in (0, cell_size - 1)
        }
        adjacency = {
            (y, x): {(y + dy, x + dx): 1 for dy, dx in directions
                     if (y + dy, x + dx) in walkable}
            for y, x in walkable
        }
        adjacency, boundary, pruning[symbol] = prune_block(adjacency, boundary, cell_size)
        graph = {}
        for start in boundary:
            queue = deque([start])
            distances = {start: 0}
            parent = {start: None} if keep_paths else None
            while queue:
                y, x = queue.popleft()
                for neighbor in adjacency[(y, x)]:
                    if neighbor not in distances:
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

    return graphs, paths, pruning


def iter_start_states(field):
    for room_y in range(field.size):
        symbol = field.get_symbol_at(room_y, 0)
        if symbol is None:
            continue
        for y, x in field.rooms[symbol].mundane.get('.', []):
            if x == 0:
                yield room_y, 0, y, x


class RecursiveBlocks:
    """Build weighted room summaries one recursion step at a time."""

    def __init__(self, rooms, cell_size, keep_paths=False):
        self.rooms = rooms
        self.cell_size = cell_size
        self.keep_paths = keep_paths
        graphs, self.local_paths, pruning = build_room_graphs(rooms, cell_size, keep_paths)
        self.pruning = {(symbol, 0): stats for symbol, stats in pruning.items()}
        self.graphs = {(symbol, 0): graph for symbol, graph in graphs.items()}
        self.level = 0
        self.templates = {
            key: {position: symbol
                  for symbol, positions in room.recursive.items()
                  for position in positions}
            for key, room in rooms.items()
        }
        self.parents = {}
        self.boundaries = {}

    def boundary(self, symbol, level):
        key = (symbol, level)
        if key in self.boundaries:
            return self.boundaries[key]
        if level == 0:
            self.boundaries[key] = frozenset(self.graphs[(symbol, 0)])
            return self.boundaries[key]

        child_size = self.cell_size ** level
        size = child_size * self.cell_size
        boundary = set()
        for (row, col), child in self.templates[symbol].items():
            if row not in (0, self.cell_size - 1) and col not in (0, self.cell_size - 1):
                continue
            for y, x in self.boundary(child, level - 1):
                y, x = row * child_size + y, col * child_size + x
                if y in (0, size - 1) or x in (0, size - 1):
                    boundary.add((y, x))
        self.boundaries[key] = frozenset(boundary)
        return self.boundaries[key]

    def moves(self, symbol, level, position):
        child_size = self.cell_size ** level
        y, x = position
        row, local_y = divmod(y, child_size)
        col, local_x = divmod(x, child_size)
        child = self.templates[symbol][(row, col)]
        routes = self.routes(child, level - 1, (local_y, local_x))
        for (end_y, end_x), cost in routes.items():
            yield (row * child_size + end_y, col * child_size + end_x), cost

        for dy, dx in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            ny, nx = local_y + dy, local_x + dx
            if 0 <= ny < child_size and 0 <= nx < child_size:
                continue
            neighbor = self.templates[symbol].get((row + dy, col + dx))
            entrance = (ny % child_size, nx % child_size)
            if neighbor is not None and entrance in self.boundary(neighbor, level - 1):
                yield (y + dy, x + dx), 1

    def routes(self, symbol, level, start):
        return self.graphs[(symbol, level)][start]

    def summarize(self, level, log=False, preview_limit=8):
        if log:
            print("Recursion step 0: mundane room summaries", flush=True)
            for symbol in self.rooms:
                print_room_summary(symbol, 0, self.cell_size,
                                   self.graphs[(symbol, 0)], preview_limit,
                                   self.pruning[(symbol, 0)])

        for step in range(self.level + 1, level + 1):
            started = perf_counter()
            size = self.cell_size ** (step + 1)
            if log:
                print(f"Recursion step {step}: combining step {step - 1} summaries", flush=True)
            for symbol in self.rooms:
                child_size = self.cell_size ** step
                nodes = (
                    (row * child_size + y, col * child_size + x)
                    for (row, col), child in self.templates[symbol].items()
                    for y, x in self.boundary(child, step - 1)
                )
                adjacency = {node: dict(self.moves(symbol, step, node)) for node in nodes}
                adjacency, boundary, stats = prune_block(
                    adjacency, self.boundary(symbol, step), size
                )
                self.boundaries[(symbol, step)] = boundary
                self.pruning[(symbol, step)] = stats
                graph = {
                    start: self.calculate_routes(symbol, step, start, adjacency)
                    for start in boundary
                }
                self.graphs[(symbol, step)] = graph
                if log:
                    print_room_summary(symbol, step, size, graph, preview_limit, stats)
            self.level = step
            if log:
                print(f"Completed recursion step {step} in {perf_counter() - started:.3f}s", flush=True)

    def calculate_routes(self, symbol, level, start, adjacency):
        # All child weights already exist at level - 1.
        targets = set(self.boundary(symbol, level)) - {start}
        distances = {start: 0}
        queue = [(0, start)]
        result = {}
        parent = {start: None} if self.keep_paths else None
        while queue and targets:
            distance, position = heappop(queue)
            if distance != distances[position]:
                continue
            if position in targets:
                targets.remove(position)
                result[position] = distance
            for neighbor, cost in adjacency[position].items():
                next_distance = distance + cost
                if next_distance < distances.get(neighbor, float('inf')):
                    distances[neighbor] = next_distance
                    if parent is not None:
                        parent[neighbor] = position
                    heappush(queue, (next_distance, neighbor))
        if parent is not None:
            self.parents[(symbol, level, start)] = parent
        return result

    def expand_path(self, symbol, level, start, end):
        if start == end:
            return [start]
        if level == 0:
            return self.local_paths[(symbol, start, end)]

        self.routes(symbol, level, start)
        parent = self.parents[(symbol, level, start)]
        route = trace_route(parent, end)
        return self.expand_route(symbol, level, route)

    def expand_route(self, symbol, level, route):
        path = [route[0]]
        if level == 0:
            for start, end in zip(route, route[1:]):
                path.extend(self.local_paths[(symbol, start, end)][1:])
            return path

        child_size = self.cell_size ** level
        for first, last in zip(route, route[1:]):
            row, y = divmod(first[0], child_size)
            col, x = divmod(first[1], child_size)
            end_row, end_y = divmod(last[0], child_size)
            end_col, end_x = divmod(last[1], child_size)
            if (row, col) == (end_row, end_col):
                child = self.templates[symbol][(row, col)]
                local_path = self.expand_path(child, level - 1, (y, x), (end_y, end_x))
                path.extend((row * child_size + dy, col * child_size + dx)
                            for dy, dx in local_path[1:])
            else:
                path.append(last)
        return path


def trace_route(parent, state):
    route = []
    while state is not None:
        route.append(state)
        state = parent[state]
    return route[::-1]


def print_room_summary(symbol, step, size, graph, preview_limit, pruning=(0, 0)):
    entries = sorted(graph)
    path_count = sum(len(routes) for routes in graph.values()) // 2
    preview_entries = entries if preview_limit is None else entries[:preview_limit]
    routes = (
        (start, end, distance)
        for start in entries
        for end, distance in sorted(graph[start].items())
        if start < end
    )
    preview_paths = list(routes if preview_limit is None else islice(routes, preview_limit))
    print(f'  Key "{symbol}", step {step}: block {size} x {size}, '
          f'{len(entries)} entries, {path_count} reachable entry pairs', flush=True)
    print(f"    Pruned {pruning[0]} nodes and {pruning[1]} entrances", flush=True)
    print(f"    Entries (row, column): {preview_entries}"
          + (" ..." if len(preview_entries) < len(entries) else ""), flush=True)
    print(f"    Paths (entry, exit, steps): {preview_paths}"
          + (" ..." if len(preview_paths) < path_count else ""), flush=True)


def walk_maze(blocks, level):
    """Select the shortest left-to-right route from the finished T summary."""
    blocks.summarize(level)
    graph = blocks.graphs[('T', level)]
    max_x = blocks.cell_size ** (level + 1) - 1
    best = None
    for start, routes in graph.items():
        if start[1] != 0:
            continue
        if start[1] == max_x:
            best = (0, start, start)
            break
        for end, distance in routes.items():
            if end[1] == max_x and (best is None or distance < best[0]):
                best = (distance, start, end)
    if best is None:
        return 0, []
    distance, start, end = best
    path = blocks.expand_path('T', level, start, end) if blocks.keep_paths else []
    return distance, path


def solve_part_I(expansion_num=2, show=False, summary_limit=8):
    """Build and report each recursion step; summary_limit=None prints every route."""
    if expansion_num < 0:
        raise ValueError("expansion_num must be nonnegative")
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

    level = expansion_num + 1
    blocks = RecursiveBlocks(rooms, cell_size, keep_paths=show)
    print(f"Prepared room templates in {perf_counter() - step_started:.3f}s", flush=True)
    print(f"Recursive levels: {level}; maze side: {cell_size ** (level + 1)}")

    step_started = perf_counter()
    blocks.summarize(level, log=True, preview_limit=summary_limit)
    print(f"Built recursive summaries in {perf_counter() - step_started:.3f}s", flush=True)

    step_started = perf_counter()
    length, path = walk_maze(blocks, level)
    print(f"Selected final T route in {perf_counter() - step_started:.3f}s", flush=True)
    print(f"Total solve time: {perf_counter() - started:.3f}s", flush=True)

    print(f"Path length: {length}")

    if show:
        step_started = perf_counter()
        field = ImplicitField(rooms, cell_size, expansion_num)
        visualize(path, field)
        print(f"Visualization open for {perf_counter() - step_started:.3f}s", flush=True)

    return length

if __name__ == "__main__":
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
