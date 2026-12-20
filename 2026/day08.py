from math import isqrt

filepath = "day08.txt"


def read_file():
    result = []
    with open(filepath) as file:
        for line in file.readlines():
            if line.startswith('Seed'):
                result.append(line.strip()[6:])
            if line.startswith('Password start'):
                result.append(int(line.strip()[16:]))
            if line.startswith('Password length'):
                result.append(int(line.strip()[17:]))

    return result


def make_step(input, n):
    to_copy = input[n-1:2*n-1]
    return input + to_copy[::-1]

def solve_part_I():
    commands = read_file()
    print(commands)

    input = commands[0]
    i = 1
    start = commands[1]
    length = commands[2]

    while len(input) < start + length:
        input = make_step(input, i)
        i += 1

    print(input)

    result = input[commands[1]-1:commands[1]+commands[2]-1]
    print(result)


    return 0


def solve_part_II():
    commands = read_file()
    print(commands)

    seed = commands[0]
    seed_length = len(seed)

    i = 1
    start = commands[1]
    length = commands[2]

    start = start + 100000000000000

    result = ''
    for position in range(start, start + length):

        while position > seed_length:
            n = (isqrt(8 * (position - seed_length) - 7) + 1) // 2

            current_length = seed_length + n * (n + 1) // 2

            position = n + current_length - position

        result += seed[position - 1]

    return result


# result_1 = solve_part_I()
# print(result_1)


result_2 = solve_part_II()
print(result_2)
