filepath = "day09.txt"

import sys
print(sys.getrecursionlimit())

sys.setrecursionlimit(150*150)
print(sys.getrecursionlimit())

def read_file():
    all_lines = [line.strip() for line in open(filepath)]
    mainboard = [
        ['.']*len(all_lines[0]) for _ in ['.']*len(all_lines)
    ]
    for y, line in enumerate(all_lines):
        for x, sign in enumerate(line):
            mainboard[y][x] = sign

    return mainboard

directions = [(0,1,'RIGHT'), (1,0, 'BOTTOM'),(0,-1, 'LEFT'),(-1,0, 'TOP')]

def define_border_type(coords, mainboard, direction): # coords = (y,x)
    new_y = coords[0] + direction[0]
    new_x = coords[1] + direction[1]

    if new_x < 0 or new_y < 0 or new_y >= len(mainboard) or new_x >= len(mainboard[0]):
        return '#'

    if mainboard[new_y][new_x] != '.':
        return mainboard[new_y][new_x]

    return '.'

def get_border(borders, key):
    tops = [border for border in borders if border[0][2] == key]
    top = tops[0][1] if len(tops) > 0 else 'X'
    return top

def find_type(borders):

    top = get_border(borders, 'TOP')
    right = get_border(borders, 'RIGHT')
    left = get_border(borders, 'LEFT')
    bottom = get_border(borders, 'BOTTOM')

    blocks_top = top in ['#', 'L', 'J', '-']
    blocks_left = left in ['#', '|', '7', 'J']
    blocks_right = right in ['#', '|', 'F', 'L']
    blocks_bottom = bottom in ['#', 'F', '7', '-']

    line_from_top = top in ['|', '7', 'F']
    line_from_left = left in ['F', 'L', '-']
    line_from_right = right in['7', 'J', '-']
    line_from_bottom = bottom in ['|', 'L', 'J']

    if blocks_right and blocks_top:
        return '7'
    if blocks_right and blocks_bottom:
        return 'J'
    if blocks_left and blocks_top:
        return 'F'
    if blocks_left and blocks_bottom:
        return 'L'
    if blocks_top and blocks_bottom:
        return '-'
    if blocks_left and blocks_right:
        return '|'


    if line_from_top and line_from_right:
        return 'L'
    if line_from_top and line_from_left:
        return 'J'
    if line_from_bottom and line_from_right:
        return 'F'
    if line_from_bottom and line_from_left:
        return '7'
    if line_from_left and line_from_right:
        return '-'
    if line_from_top and line_from_bottom:
        return '|'

    return '.'


def define_trace(coords, mainboard): # coords = (y,x)
    where_border = gather_borders(coords, mainboard)

    if len(where_border) > 1:
        print(f"At {coords} found boundaries {where_border}")
        mainboard[coords[0]][coords[1]] = find_type(where_border)

    if mainboard[coords[0]][coords[1]] != '.':
        return True

    return False


def gather_borders(coords, mainboard):
    where_border = []
    for direction in directions:
        border_type = define_border_type(coords, mainboard, direction)
        if border_type != '.':
            where_border.append((direction, border_type))
    return where_border


def print_ticket(mainboard):
    prices = {
        '|': 2,
        '-': 3,
        'F': 5,
        '7': 7,
        'L': 11,
        'J': 13
    }

    total_price = 0

    for y, line in enumerate(mainboard):
        for x, sign in enumerate(line):
            if sign in prices:
                total_price += prices[sign] * (x*1000 + y + 1)

    return total_price

def print_mainboard(mainboard):
    print()
    for line in mainboard:
        print(line)

def calculate_board(mainboard):
    changes = 1

    while changes != 0:
        changes = 0
        for y in range(len(mainboard)):
            for x in range(len(mainboard[0])):
                if mainboard[y][x] == '.':
                    if define_trace((y, x), mainboard):
                        changes += 1
        print_mainboard(mainboard)

    return mainboard

def solve_part_I():
    mainboard = read_file()

    print_mainboard(mainboard)

    calculate_board(mainboard)

    return print_ticket(mainboard)


def find_possible_types(borders):

    top = get_border(borders, 'TOP')
    right = get_border(borders, 'RIGHT')
    left = get_border(borders, 'LEFT')
    bottom = get_border(borders, 'BOTTOM')

    blocks_top = top in ['#', 'L', 'J', '-']
    blocks_left = left in ['#', '|', '7', 'J']
    blocks_right = right in ['#', '|', 'F', 'L']
    blocks_bottom = bottom in ['#', 'F', '7', '-']

    line_from_top = top in ['|', '7', 'F']
    line_from_left = left in ['F', 'L', '-']
    line_from_right = right in['7', 'J', '-']
    line_from_bottom = bottom in ['|', 'L', 'J']

    blocked_count = sum([
        blocks_top,
        blocks_right,
        blocks_left,
        blocks_bottom
    ])

    connected_count = sum([
        line_from_top,
        line_from_right,
        line_from_left,
        line_from_bottom
    ])

    if blocked_count > 2 or connected_count > 2:
        return []

    if blocks_right and blocks_top:
        return ['7']
    if blocks_right and blocks_bottom:
        return ['J']
    if blocks_left and blocks_top:
        return ['F']
    if blocks_left and blocks_bottom:
        return ['L']
    if blocks_top and blocks_bottom:
        return ['-']
    if blocks_left and blocks_right:
        return ['|']


    if line_from_top and line_from_right:
        return ['L']
    if line_from_top and line_from_left:
        return ['J']
    if line_from_bottom and line_from_right:
        return ['F']
    if line_from_bottom and line_from_left:
        return ['7']
    if line_from_left and line_from_right:
        return ['-']
    if line_from_top and line_from_bottom:
        return ['|']

    if blocks_top and line_from_left:
        return ['-', '7']
    if blocks_top and line_from_right:
        return ['-', 'F']
    if blocks_top and line_from_bottom:
        return ['7', 'F']

    if blocks_left and line_from_top:
        return ['|', 'L']
    if blocks_left and line_from_bottom:
        return ['|', 'F']
    if blocks_left and line_from_right:
        return ['L', 'F']

    if blocks_right and line_from_top:
        return ['|', 'J']
    if blocks_right and line_from_bottom:
        return ['|', '7']
    if blocks_right and line_from_left:
        return ['J', '7']

    if blocks_bottom and line_from_left:
        return ['-', 'J']
    if blocks_bottom and line_from_right:
        return ['-', 'L']
    if blocks_bottom and line_from_top:
        return ['J', 'L']


    if blocks_top:
        return ['-', 'F', '7']
    if blocks_left:
        return ['|', 'F', 'L']
    if blocks_right:
        return ['|', 'J', '7']
    if blocks_bottom:
        return ['-', 'J', 'L']

    if line_from_top:
        return ['|', 'J', 'L']
    if line_from_bottom:
        return ['|', 'F', '7']
    if line_from_left:
        return ['-', '7', 'J']
    if line_from_right:
        return ['-', 'L', 'F']

    return ['-', '|', 'L', 'F', '7', 'J']

def can_go_direction(current_trace):
    # directions = [(0,1,'RIGHT'), (1,0, 'BOTTOM'),(0,-1, 'LEFT'),(-1,0, 'TOP')]
    if current_trace == 'F':
        return [directions[0], directions[1]]
    if current_trace == 'L':
        return [directions[3], directions[0]]
    if current_trace == '7':
        return [directions[1], directions[2]]
    if current_trace == 'J':
        return [directions[2], directions[3]]
    if current_trace == '|':
        return [directions[1], directions[3]]
    if current_trace == '-':
        return [directions[0], directions[2]]
    if current_trace == '#':
        return []


def fill_trace(coords, trace, mainboard, changes):
    y, x = coords
    mainboard[y][x] = trace
    changes.append(coords)

    for dy, dx, _ in directions:
        new_y, new_x = y + dy, x + dx
        if define_border_type(coords, mainboard, (dy, dx)) != '.':
            continue

        new_coords = (new_y, new_x)
        possible_types = find_possible_types(gather_borders(new_coords, mainboard))
        if not possible_types:
            return False
        if len(possible_types) == 1:
            if not fill_trace(new_coords, possible_types[0], mainboard, changes):
                return False
    return True


def has_short_loop(changes, mainboard, mainboard_size):
    checked = set()
    for coords in changes:
        previous = None
        current = coords
        length = 0

        while current not in checked:
            y, x = current
            if y < 0 or x < 0 or y >= len(mainboard) or x >= len(mainboard[0]):
                return True
            trace = mainboard[y][x]
            if trace == '.':
                break
            if trace == '#':
                return True

            checked.add(current)
            a, b = get_connections(current, trace)
            if previous is not None and previous not in (a, b):
                return True

            previous, current = current, b if a == previous else a
            length += 1
            if current == coords and length < mainboard_size:
                return True

    return False


def fill_forced_traces(mainboard, mainboard_size):
    # Try each trace and undo all tiles it forces before trying the next one.
    changes = 1
    while changes:
        changes = 0
        for y, line in enumerate(mainboard):
            for x, sign in enumerate(line):
                if sign != '.':
                    continue

                coords = (y, x)
                possible_types = []
                for trace in find_possible_types(gather_borders(coords, mainboard)):
                    filled = []
                    if fill_trace(coords, trace, mainboard, filled):
                        if not has_short_loop(filled, mainboard, mainboard_size):
                            possible_types.append(trace)

                    for new_y, new_x in filled:
                        mainboard[new_y][new_x] = '.'

                if not possible_types:
                    return False
                if len(possible_types) == 1:
                    fill_trace(coords, possible_types[0], mainboard, [])
                    changes += 1

    return True


def find_snake(coords, mainboard, mainboard_size, snake, visited=None):
    if visited is None:
        visited = set(snake)

    y, x = coords
    if y < 0 or x < 0 or y >= len(mainboard) or x >= len(mainboard[0]):
        return False

    current_trace = mainboard[y][x]
    if snake and len(snake) == mainboard_size:
        return coords == snake[0] and snake[-1] in get_connections(coords, current_trace)

    if coords in visited or current_trace == '#':
        return False

    if current_trace == '.':
        borders = gather_borders(coords, mainboard)
        possible_types = find_possible_types(borders)
    else:
        possible_types = [current_trace]

    for trace in possible_types:
        connections = get_connections(coords, trace)
        if snake and snake[-1] not in connections:
            continue

        mainboard[y][x] = trace
        snake.append(coords)
        visited.add(coords)

        for new_coords in connections:
            if len(snake) > 1 and new_coords == snake[-2]:
                continue
            if find_snake(new_coords, mainboard, mainboard_size, snake, visited):
                return True

        visited.remove(coords)
        snake.pop()
        mainboard[y][x] = current_trace

    return False


def get_connections(coords, trace):
    return [(coords[0] + dy, coords[1] + dx) for dy, dx, _ in can_go_direction(trace)]


def solve_part_II():
    mainboard = read_file()

    print_mainboard(mainboard)

    calculate_board(mainboard)
    mainboard_size = sum(1 for line in mainboard for sign in line if sign != '#')

    if not fill_forced_traces(mainboard, mainboard_size):
        return None
    if not find_snake((0,0), mainboard, mainboard_size, []):
        return None


    return print_ticket(mainboard)


# result_1 = solve_part_I()
# print(result_1)

if __name__ == '__main__':
    result_2 = solve_part_II()
    print(result_2)
