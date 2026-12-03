from collections import Counter
import math

filepath = "day03.txt"

INITIAL = 50

def load_data():
    trees = []
    all_lines = [line.strip() for line in open(filepath)]
    for i, line in enumerate(all_lines):
        for j, sign in enumerate(line):
            if sign == '#':
                trees.append((j, i)) # (x,y)

    return trees


def solve_part_I():
    trees = load_data()
    print(trees)
    found_squares = 0

    while len(trees) > 3:
        corner_to_search = trees[0]
        trees = trees[1:]

        second_corners = [i for i in trees if i[1] == corner_to_search[1]]

        for second_corner in second_corners:
            y2 = corner_to_search[1] + (second_corner[0] - corner_to_search[0])
            third_corner = (corner_to_search[0], y2)
            forth_corner = (second_corner[0], y2)

            print(f"1st: {corner_to_search}; 2nd: {second_corner}; 3rd: {third_corner}; 4th: {forth_corner}", end="")
            if third_corner in trees and forth_corner in trees:
                found_squares += 1
                print(" - square!")
    print()
    return found_squares


def solve_part_II():
    trees = load_data()
    print(trees)
    found_squares = 0

    while len(trees) > 3:
        corner_to_search = trees[0]
        x1 = corner_to_search[0]
        y1 = corner_to_search[1]
        trees = trees[1:]

        for second_corner in trees:
            if second_corner[0] <= corner_to_search[0]:
                continue
            x2 = second_corner[0]
            y2 = second_corner[1]

            y3 = y1 + (x2 - x1)
            x3 = x1 - (y2 - y1)

            if x3 < 0 or y3 < 0:
                continue

            third_corner = (x3, y3)

            y4 = y3 + (y2 - y1)
            x4 = x3 + (x2 - x1)

            if x4 < 0 or y4 < 0:
                continue

            forth_corner = (x4, y4)

            print(f"1st: {corner_to_search}; 2nd: {second_corner}; 3rd: {third_corner}; 4th: {forth_corner}", end="")
            if third_corner in trees and forth_corner in trees:
                found_squares += 1
                print(" - square!")

            print()
    return found_squares



result_1 = solve_part_I()
print(result_1)

result_2 = solve_part_II()
print(result_2)