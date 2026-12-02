file_path = "day02.txt"

waypoints = 'roygbv'


def solve_part_I():
    with open(file_path) as file:
        program = file.read().strip()

    deltas = []
    waypoints_copy = waypoints[1:]

    while len(program) != 0:

        if program[0] not in waypoints_copy:
            waypoints_copy = waypoints_copy + waypoints

        index = waypoints_copy.index(program[0])
        waypoints_copy = waypoints_copy[index + 1:]

        deltas.append(index + 1)

        program = program[1:]
    print(deltas)

    return sum(deltas)


def solve_part_II():
    priority = {"r": 0, "v": 1, "b": 2, "g": 3, "y": 4, "o": 5}

    with open(file_path) as file:
        program = file.read().strip()

    print(program)
    program = "".join(sorted(program, key=lambda ch: priority.get(ch)))
    print(program)

    deltas = []
    waypoints_copy = waypoints[1:]

    while len(program) != 0:

        if program[0] not in waypoints_copy:
            waypoints_copy = waypoints_copy + waypoints

        index = waypoints_copy.index(program[0])
        waypoints_copy = waypoints_copy[index + 1:]

        deltas.append(index + 1)

        program = program[1:]
    print(deltas)

    return sum(deltas)



# result_1 = solve_part_I()
# print(result_1)

result_2 = solve_part_II()
print(result_2)
