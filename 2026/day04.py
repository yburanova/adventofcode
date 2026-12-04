from itertools import product, repeat

filepath = "day04.txt"


def load_data(filepath):
    return [line.strip() for line in open(filepath)]

def is_muster(muster, line):
    while len(muster) < len(line):
        muster += muster

    for i in range(len(line)):
        if line[i] != muster[i] and muster[i] != '?' and line[i] != '?':
            return False

    return True


def solve_part_I():
    barcodes = load_data(filepath)
    #print(barcodes)
    instructions = 0

    for barcode in barcodes:
        solutions = []
        unique_chars = set(barcode)
        unique_chars_len = len(unique_chars)
        print(f"Barcode: {barcode}; ", end='')

        min_length = len(barcode)

        if unique_chars_len == 1:
            print(f"can be combined with 1 char, the barcode was: {barcode}")
            instructions += 1
            continue

        if '?' not in unique_chars:

            for i in range(len(unique_chars), len(barcode)):
                muster_to_check = barcode[:i]
                if len(set(muster_to_check)) < len(unique_chars):
                    continue
                if len(muster_to_check) >= min_length:
                    continue

                if is_muster(muster_to_check, barcode):
                    if min_length > len(muster_to_check):
                        min_length = len(muster_to_check)
                        solutions.append(muster_to_check)

            if min_length == len(barcode):
                solutions.append(barcode)

            instructions += min_length
            print(f"can be combined with {min_length} chars, for example: {solutions}")
            continue


        questions_to_find = barcode.count('?')
        possible_chars = unique_chars - set('?')

        possibilities = product(possible_chars, repeat=questions_to_find)

        for possibility in possibilities:
            #print(f"Generated possibility: {possibility}")
            # if len(set(possibility)) < len(possible_chars):
            #     continue
            barcode_copy = list(barcode)

            for c in possibility:
                index_of_question = barcode_copy.index('?')
                barcode_copy[index_of_question] = c

            barcode_option = "".join(barcode_copy)

            for i in range(len(possible_chars), len(barcode)):
                muster_to_check = barcode_option[:i]
                if len(set(muster_to_check)) < len(possible_chars):
                    continue
                if len(muster_to_check) >= min_length:
                    continue

                if is_muster(muster_to_check, barcode_option):
                    if min_length > len(muster_to_check):
                        min_length = len(muster_to_check)
                        solutions.append(muster_to_check)

            if min_length == len(barcode):
                solutions.append(barcode_option)

            if min_length == len(possible_chars):
                break

        print(f"can be combined with {min_length} chars, for example: {solutions}")
        instructions += min_length


    return instructions



def solve_part_II():
    barcode = "".join(load_data(filepath))

    for i in range(6, len(barcode)):
        muster_to_check = barcode[:i]

        if is_muster(muster_to_check, barcode):
            return i

    return 0



result_1 = solve_part_I()
print(result_1)

result_2 = solve_part_II()
print(result_2)