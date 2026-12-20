filepath = "day07.txt"

def load_data(filepath):
    return [line.strip() for line in open(filepath)]


def extract_instructions(lines):
    instructions = {}
    for line in lines:
        if 'is at' in line:
            tokens = line.split(' is at ')
            what = tokens[0]
            pos = tokens[1].split(',')
            instructions.setdefault(what, {})
            instructions[what]['pos'] = (int(pos[0]), int(pos[1]))
        elif 'is between' in line:
            tokens = line.split(' is between ')
            what = tokens[0]
            between = tokens[1].split(' and ')
            instructions.setdefault(what, {})
            instructions[what].setdefault('between', []).append(
                tuple(between)
            )
        elif 'from' in line:
            tokens = line.split(' is ')
            what = tokens[0]
            relation = tokens[1].split(' from ')
            pos = relation[0].split(',')
            instructions.setdefault(what, {})
            instructions[what][relation[-1]] = (
                int(pos[0]), int(pos[1])
            )
    return instructions


def get_position(current_key, current_values, known_positions, all_instructions):
    if current_key in known_positions:
        return all_instructions[current_key]['pos']

    if 'between' in current_values:
        x1,x2 = current_values['between']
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
    x = (pos_2[0] - pos_1[0]) // 2 + pos_1[0]
    y = (pos_2[1] - pos_1[1]) // 2 + pos_1[1]
    return x, y

def calculate_relative(start, delta):
    x = start[0] + delta[0]
    y = start[1] + delta[1]
    return x, y




def get_relative(a, b, all_instructions):
    if a == b:
        return (0, 0)
    if b in all_instructions.get(a, {}):
        return all_instructions[a][b]
    if a in all_instructions.get(b, {}):
        dx, dy = all_instructions[b][a]
        return -dx, -dy


def get_position_with_unknown(known_positions, all_instructions, not_yet_found_keys):

    last_known_len_known_positions = len(known_positions)

    unknown_reversed_keys = {}
    unknown_between_keys = {}
    inverted_between = {}
    while 'X' not in known_positions:

        if len(known_positions) != last_known_len_known_positions:
            print(f"Currently known positions: {len(known_positions)}, unknown: {len(not_yet_found_keys)}")
            last_known_len_known_positions = len(known_positions)

        found_keys = set()
        unknown_instructions = {k:v for k,v in all_instructions.items() if k in not_yet_found_keys}

        for current_key, current_values in list(all_instructions.items()):

            if 'between' in current_values:
                for x1, x2 in current_values['between']:
                    endpoints = tuple(sorted((x1, x2)))
                    for middle in inverted_between.setdefault(endpoints, set()):
                        if middle != current_key:
                            current_values[middle] = (0, 0)
                            all_instructions[middle][current_key] = (0, 0)
                    inverted_between[endpoints].add(current_key)

                    for a, b in ((x1, x2), (x2, x1)):
                        if b in all_instructions.get(a, {}):
                            dx, dy = all_instructions[a][b]
                            x, y = calculate_between((0, 0), (dx, dy))
                            current_values[a] = (x - dx, y - dy)
                            current_values[b] = (x, y)
                            all_instructions[a][current_key] = (dx - x, dy - y)
                            all_instructions.setdefault(b, {})[current_key] = (-x, -y)
                            break

                    for a, b in ((x1, x2), (x2, x1)):
                        delta = get_relative(current_key, a, all_instructions)
                        if delta is None or get_relative(a, b, all_instructions) is not None:
                            continue

                        dx, dy = delta
                        current_values[b] = (-dx, -dy)
                        all_instructions.setdefault(b, {})[current_key] = (dx, dy)
                        all_instructions[b][a] = (2 * dx, 2 * dy)
                        all_instructions.setdefault(a, {})[b] = (-2 * dx, -2 * dy)
                        break

                    for (y1, y2), middles in inverted_between.items():
                        for a, b in ((y1, y2), (y2, y1)):
                            delta_1 = get_relative(x1, a, all_instructions)
                            if delta_1 is None:
                                continue
                            delta_2 = get_relative(x2, b, all_instructions)
                            if delta_2 is None:
                                continue

                            dx, dy = calculate_between(delta_1, delta_2)
                            for middle in middles:
                                if middle != current_key:
                                    current_values[middle] = (dx, dy)
                                    all_instructions[middle][current_key] = (-dx, -dy)
                            break

                    if x1 in known_positions and x2 in known_positions:
                        pos_1 = all_instructions[x1]['pos']
                        pos_2 = all_instructions[x2]['pos']
                        x, y = calculate_between(pos_1, pos_2)
                        all_instructions[current_key]['pos'] = (x, y)
                        known_positions.add(current_key)
                        found_keys.add(current_key)
                        continue

                    unknown_between_keys.setdefault(x1, set()).add(
                        (current_key, x2)
                    )

                    unknown_between_keys.setdefault(x2, set()).add(
                        (current_key, x1)
                    )

                if len(current_values['between']) > 1:
                    between = current_values['between']

                    for i in range(len(between)):
                        x1, y1 = between[i]

                        for j in range(i + 1, len(between)):
                            x2, y2 = between[j]

                            if x1 == x2:
                                a, b = y1, y2
                            elif x1 == y2:
                                a, b = y1, x2
                            elif y1 == x2:
                                a, b = x1, y2
                            elif y1 == y2:
                                a, b = x1, x2
                            else:
                                continue

                            if a != b:
                                all_instructions.setdefault(a, {})[b] = (0, 0)
                                all_instructions.setdefault(b, {})[a] = (0, 0)


            keys = [key for key in current_values.keys() if key not in ('pos', 'between')]
            for key in keys:
                if key == current_key:
                    continue

                dx1, dy1 = current_values[key]
                for other_key, delta in all_instructions.get(key, {}).items():
                    if other_key in ('pos', 'between', current_key) or other_key in current_values:
                        continue

                    dx2, dy2 = delta
                    dx = dx1 + dx2
                    dy = dy1 + dy2
                    current_values[other_key] = (dx, dy)
                    all_instructions.setdefault(other_key, {})[current_key] = (-dx, -dy)

                if key in known_positions:
                    pos_key = all_instructions[key]['pos']
                    x, y = calculate_relative(pos_key, current_values[key])
                    all_instructions[current_key]['pos'] = (x, y)
                    known_positions.add(current_key)
                    found_keys.add(current_key)
                    continue

                unknown_reversed_keys.setdefault(key, {})[current_key] = current_values[key]
                all_instructions.setdefault(key, {})[current_key] = (-current_values[key][0], -current_values[key][1])

            if len(keys) > 1:
                for i in range(len(keys)):
                    key_1 = keys[i]
                    dx1, dy1 = current_values[key_1]

                    for j in range(i + 1, len(keys)):
                        key_2 = keys[j]
                        dx2, dy2 = current_values[key_2]

                        dx = dx2 - dx1
                        dy = dy2 - dy1

                        all_instructions.setdefault(key_1, {})[key_2] = (dx, dy)
                        all_instructions.setdefault(key_2, {})[key_1] = (-dx, -dy)

        #print(f"Unknown keys: {unknown_reversed_keys}")
        for key, value in unknown_reversed_keys.items():

            if key in known_positions:
                continue

            keys_to_prove = [key_to_prove for key_to_prove in value.keys() if key_to_prove != 'pos']

            for key_to_prove in keys_to_prove:
                if key_to_prove in known_positions:
                    pos_key = all_instructions[key_to_prove]['pos']
                    pos_deltas = value[key_to_prove]

                    x, y = calculate_relative(pos_key, (-pos_deltas[0], -pos_deltas[1]))
                    all_instructions.setdefault(key, {})['pos'] = (x, y)
                    known_positions.add(key)
                    found_keys.add(key)
                    break

        #print(f"Unknown reversed betweens: {unknown_between_keys}")
        for key, values in unknown_between_keys.items():

            if key in known_positions:
                continue

            for middle, far in values:
                if middle in known_positions and far in known_positions:
                    middle_pos = all_instructions[middle]['pos']
                    far_pos = all_instructions[far]['pos']

                    x = 2 * middle_pos[0] - far_pos[0]
                    y = 2 * middle_pos[1] - far_pos[1]

                    all_instructions.setdefault(key, {})['pos'] = (x, y)
                    known_positions.add(key)
                    found_keys.add(key)
                    break

        not_yet_found_keys = [i for i in not_yet_found_keys if i not in found_keys]







def solve_part_II():
    lines = load_data(filepath)

    instructions = extract_instructions(lines)

    instr_known_positions = set(key for key, value in instructions.items() if 'pos' in value)
    instr_unknown_positions =[key for key, value in instructions.items() if 'pos' not in value]


    get_position_with_unknown(instr_known_positions, instructions, instr_unknown_positions)

    #print(instructions)
    #print(f"Unknown: {instr_unknown_positions}")

    return instructions['X']


# result_1 = solve_part_I()
# print(result_1)


if __name__ == '__main__':
    result_2 = solve_part_II()
    print(result_2)
