from itertools import combinations

filepath = "day07.txt"

def load_data(filepath):
    with open(filepath) as file:
        return [line.strip() for line in file if line.strip()]


def extract_instructions(lines):
    instructions = {}
    for line in lines:
        what, relation = line.split(' is ')
        values = instructions.setdefault(what, {})

        if relation.startswith('between '):
            between = relation.removeprefix('between ').split(' and ')
            values.setdefault('between', []).append(tuple(between))
        else:
            if relation.startswith('at '):
                pos = relation.removeprefix('at ')
                key = 'pos'
            else:
                pos, key = relation.split(' from ')

            x, y = pos.split(',')
            values[key] = (int(x), int(y))
    return instructions


def get_position(current_key, current_values, known_positions, all_instructions):
    if current_key in known_positions:
        return all_instructions[current_key]['pos']

    if 'between' in current_values:
        x1, x2 = current_values['between'][0]
        pos_1 = get_position(x1, all_instructions[x1], known_positions, all_instructions)
        pos_2 = get_position(x2, all_instructions[x2], known_positions, all_instructions)
        x, y = calculate_between(pos_1, pos_2)

    else:
        key = [key for key in current_values.keys() if key != 'pos'][0]
        pos_key = get_position(key, all_instructions[key], known_positions, all_instructions)
        x, y = calculate_relative(pos_key, current_values[key])

    all_instructions[current_key]['pos'] = (x, y)
    known_positions.add(current_key)
    return x, y


def solve_part_I():
    lines = load_data(filepath)

    instructions = extract_instructions(lines)

    instr_known_positions = set(key for key, value in instructions.items() if 'pos' in value)
    shovel = get_position('SHOVEL', instructions['SHOVEL'], instr_known_positions, instructions)

    print(instructions)

    return shovel


def calculate_between(pos_1, pos_2):
    x = (pos_1[0] + pos_2[0]) // 2
    y = (pos_1[1] + pos_2[1]) // 2
    return x, y


def calculate_relative(start, delta):
    x = start[0] + delta[0]
    y = start[1] + delta[1]
    return x, y


def set_relative(a, b, delta, instructions):
    if a == b:
        return

    dx, dy = delta
    instructions.setdefault(a, {})[b] = (dx, dy)
    instructions.setdefault(b, {})[a] = (-dx, -dy)


def get_relative(a, b, instructions):
    if a == b:
        return (0, 0)
    return instructions[a].get(b)


def prepare_instructions(instructions):
    between = []
    for key, values in list(instructions.items()):
        for other_key, delta in values.items():
            if other_key not in ('pos', 'between'):
                set_relative(key, other_key, delta, instructions)

        opposite = {}
        for a, b in values.get('between', []):
            between.append((key, a, b))
            instructions.setdefault(a, {})
            instructions.setdefault(b, {})

            # Same midpoint and one shared endpoint
            for x1, x2 in ((a, b), (b, a)):
                if x1 in opposite:
                    set_relative(x2, opposite[x1], (0, 0), instructions)
                opposite[x1] = x2
    return between


def connect_midpoints(between, instructions):
    for (middle_1, a, b), (middle_2, c, d) in combinations(between, 2):
        if middle_1 == middle_2 or middle_2 in instructions[middle_1]:
            continue

        for x1, x2 in ((c, d), (d, c)):
            delta_1 = get_relative(a, x1, instructions)
            if delta_1 is None:
                continue
            delta_2 = get_relative(b, x2, instructions)
            if delta_2 is None:
                continue

            delta = calculate_between(delta_1, delta_2)
            set_relative(middle_1, middle_2, delta, instructions)
            break


def connect_endpoints(middle, a, b, instructions):
    delta = get_relative(a, b, instructions)
    if delta is not None:
        dx, dy = delta
        x, y = calculate_between((0, 0), delta)
        set_relative(middle, a, (x - dx, y - dy), instructions)
        set_relative(middle, b, (x, y), instructions)
        return

    for x1, x2 in ((a, b), (b, a)):
        delta = get_relative(middle, x1, instructions)
        if delta is not None:
            dx, dy = delta
            set_relative(x2, middle, delta, instructions)
            set_relative(x2, x1, (2 * dx, 2 * dy), instructions)
            break


def connect_relative_positions(instructions):
    for key, values in instructions.items():
        for other_key, delta in list(values.items()):
            if other_key in ('pos', 'between'):
                continue

            for far, other_delta in instructions[other_key].items():
                if far in ('pos', 'between', key) or far in values:
                    continue

                pos = calculate_relative(delta, other_delta)
                set_relative(key, far, pos, instructions)


def update_relations(between, instructions):
    for middle, a, b in between:
        connect_endpoints(middle, a, b, instructions)
    connect_midpoints(between, instructions)
    connect_relative_positions(instructions)


def update_positions(between, instructions, known_positions):
    for middle, a, b in between:
        if a in known_positions and b in known_positions:
            instructions[middle]['pos'] = calculate_between(instructions[a]['pos'], instructions[b]['pos'])
            known_positions.add(middle)
        elif middle in known_positions:
            for x1, x2 in ((a, b), (b, a)):
                if x1 in known_positions:
                    x, y = instructions[middle]['pos']
                    dx, dy = instructions[x1]['pos']
                    instructions[x2]['pos'] = (2 * x - dx, 2 * y - dy)
                    known_positions.add(x2)

    for key, values in instructions.items():
        if key in known_positions:
            continue

        for other_key, delta in values.items():
            if other_key in known_positions:
                values['pos'] = calculate_relative(instructions[other_key]['pos'], delta)
                known_positions.add(key)
                break


def get_position_with_unknown(known_positions, all_instructions, not_yet_found_keys):
    between = prepare_instructions(all_instructions)
    while 'X' not in known_positions:
        last_known = len(known_positions)

        update_relations(between, all_instructions)
        update_positions(between, all_instructions, known_positions)

        if len(known_positions) != last_known and 'X' not in known_positions:
            not_yet_found_keys = [key for key in not_yet_found_keys if key not in known_positions]
            print(f"Currently known positions: {len(known_positions)}, unknown: {len(not_yet_found_keys)}")


def solve_part_II():
    lines = load_data(filepath)

    instructions = extract_instructions(lines)

    instr_known_positions = set(key for key, value in instructions.items() if 'pos' in value)
    instr_unknown_positions = [key for key, value in instructions.items() if 'pos' not in value]

    get_position_with_unknown(instr_known_positions, instructions, instr_unknown_positions)

    return instructions['X']


# result_1 = solve_part_I()
# print(result_1)


if __name__ == '__main__':
    result_2 = solve_part_II()
    print(result_2)
