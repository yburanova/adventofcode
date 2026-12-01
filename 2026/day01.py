from collections import Counter
import math

file_path = "day01.txt"

INITIAL = 50

def load_data(filepath):
    return [int(line.strip()) for line in open(filepath)]


def solve_part_I():
    ids = load_data(file_path)

    searched_ids = [id for id, count in Counter(ids).most_common(3)]

    ids_prod = math.prod(searched_ids)

    return ids_prod

def solve_part_II():
    ids = load_data(file_path)

    searched_ids = [id for id, count in Counter(ids).most_common()[-3:]]

    ids_prod = math.prod(searched_ids)

    return ids_prod



result_1 = solve_part_I()
print(result_1)

result_2 = solve_part_II()
print(result_2)