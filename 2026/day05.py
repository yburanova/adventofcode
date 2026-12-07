from functools import partial
from itertools import product
from typing import Callable


import sys
print(sys.getrecursionlimit())

sys.setrecursionlimit(10000)
print(sys.getrecursionlimit())

filepath = "day05.txt"


def load_data(filepath):
    return [line.strip() for line in open(filepath)][0]

def press_A(current, num):
    if current == 0:
        return num
    return int(str(current) + str(num))

def press_star_A(current, num):
    if current == 0:
        return 0
    return current*num

def press_delety_by_A(current, num):
    return current // num

def press_change_A_to_B(current, num_a, num_b):
    return int(str(current).replace(str(num_a), str(num_b)))

def press_oct(current):
    return int(oct(current)[2:])

def press_bksp(current):
    return current // 10


def create_handlers(buttons):
    handlers: dict[str, Callable[[int], int]] = {}
    for button in buttons:
        if '*' in button:
            handlers[button] = partial(press_star_A, num=int(button[1:]))
        elif '/' in button:
            handlers[button] = partial(press_delety_by_A, num=int(button[1:]))
        elif '->' in button:
            tokens = button.split('->')
            handlers[button] = partial(press_change_A_to_B, num_a=int(tokens[0]), num_b=int(tokens[1]))
        elif 'oct' in button:
            handlers[button] = partial(press_oct)
        elif 'bksp' in button:
            handlers[button] = partial(press_bksp)
        else:
            handlers[button] = partial(press_A, num=int(button))
    print(handlers)
    return handlers


def recursive_handler(handlers, current_handler, current_num, distinct_nums):
    value = handlers[current_handler](current_num)
    if value >= 10000:
        return

    if value in distinct_nums:
        return

    distinct_nums.add(value)
    print(f"Current amount: {len(distinct_nums)}")

    for handler in handlers:
        recursive_handler(handlers, handler, value, distinct_nums)



def solve_part_I():
    line = load_data(filepath)
    buttons = [token[1:-1] for token in line.split()]
    print(buttons)

    handlers = create_handlers(buttons)

    distinct_nums = set()

    for variation in product(buttons, repeat=3):
        result = 0
        for button_var in variation:
            result = handlers[button_var](result)

        distinct_nums.add(result)

    print(distinct_nums)

    return sum(distinct_nums)


def solve_part_II():
    line = load_data(filepath)
    buttons = [token[1:-1] for token in line.split()]
    print(buttons)

    handlers = create_handlers(buttons)

    distinct_nums = set()
    distinct_nums.add(0)
    for handler in handlers:
        recursive_handler(handlers, handler, 0, distinct_nums)

    print(distinct_nums)

    return sum(distinct_nums)


# result_1 = solve_part_I()
# print(result_1)

result_2 = solve_part_II()
print(result_2)