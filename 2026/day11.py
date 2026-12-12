filepath = "day11.txt"

def load_data(filepath):
    return [line.strip() for line in open(filepath)]


def process_line(acc, line):
    _, instruction = line.split(" = ")


    if 'if' in instruction:
        instruction, condition = instruction.split(' if ')
        acc_cond, gl, cond_value = condition.split(' ')
        if gl == '>':
            if acc < int(cond_value):
                return acc
        if gl == '<':
            if acc > int(cond_value):
                return acc

    p1, op, p2 = instruction.split(' ')
    if p1 == 'acc':
        p1 = acc
        p2 = int(p2)
    if p2 == 'acc':
        p2 = acc
        p1 = int(p1)

    if op == '+':
        return p1 + p2
    else:
        return p1 - p2

def solve_part_I():
    lines = load_data(filepath)
    print(lines)
    acc = 2026

    for line in lines:
        acc = process_line(acc, line)

    return acc

# result_1 = solve_part_I()
# print(result_1)


def reverse_process_line(ids, line):
    next_ids = []
    _, instruction = line.split(" = ")

    condition = ''
    if 'if' in instruction:
        instruction, condition = instruction.split(' if ')
        acc_cond, gl, cond_value = condition.split(' ')
        cond_value = int(cond_value)

    for id in ids:

        id_to_check = perform_instruction(id, instruction)

        if condition != '':
            if gl == '>':
                next_ids.append(
                    (max(id_to_check[0], cond_value + 1), id_to_check[1])
                )
                next_ids.append(
                    (id[0], min(id[1], cond_value))
                )
            if gl == '<':
                next_ids.append(
                    (id_to_check[0], min(id_to_check[1], cond_value - 1))
                )
                next_ids.append(
                    (max(id[0], cond_value), id[1])
                )

        else:
            next_ids.append(id_to_check)



    return merge_intervals(next_ids)


def merge_intervals(id_intervals):
    merged_ids = []

    for id_interval in sorted(id_intervals):

        if id_interval[0] > id_interval[1]:
            continue

        if len(merged_ids) == 0:
            merged_ids.append(id_interval)

        elif id_interval[0] <= merged_ids[-1][1] + 1:
            merged_ids[-1] = (
                merged_ids[-1][0],
                max(merged_ids[-1][1], id_interval[1])
            )

        else:
            merged_ids.append(id_interval)

    return merged_ids


def perform_instruction(id, instruction):
    p1, op, p2 = instruction.split(' ')
    if op == '+':
        if p1 == 'acc':
            return id[0] - int(p2), id[1] - int(p2)
        else:
            return id[0] - int(p1), id[1] - int(p1)
    else:
        if p1 == 'acc':
            return id[0] + int(p2), id[1] + int(p2)
        else:
            return int(p1) - id[1], int(p1) - id[0]


def count_ids(ids):
    return sum(id[1] - id[0] + 1 for id in ids)

def solve_part_II():
    lines = load_data(filepath)[::-1]

    ids = []
    ids.append((2026, 2026))

    for line in lines:
        ids = reverse_process_line(ids, line)
        print(f"for line {line}: found ids: {count_ids(ids)}")

    return count_ids(ids)


result_2 = solve_part_II()
print(result_2)
