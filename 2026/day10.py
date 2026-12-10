from collections import namedtuple

filepath = "day10.txt"

Region = namedtuple('Region', 'paths crystals robots shelters')
directions = ['up', 'right', 'down', 'left']
direction_map = {
    'up': (-1, 0, '^'),
    'right': (0, 1, '>'),
    'down': (1, 0, 'v'),
    'left': (0, -1, '<')
}

def read_file():
    all_lines = [line.strip() for line in open(filepath)]

    regions = []
    paths = []
    crystals = []
    robots = []
    shelters = []

    for y, line in enumerate(all_lines):
        if len(line) == 0:
            regions.append(Region(paths, crystals, robots, shelters))
            paths = []
            shelters = []
            robots = []
            crystals = []
            continue

        for x, sign in enumerate(line):

            if sign == '@':
                robots.append((y,x))
            if sign == 'S':
                shelters.append((y,x))
            if sign == '#':
                crystals.append((y,x))
            if sign == '.':
                paths.append((y,x))

    if paths or crystals or robots or shelters:
        regions.append(Region(paths, crystals, robots, shelters))

    return regions

def get_next_positions(pos, available_positions):
    next_positions = []

    for direction in directions:
        dy, dx, _ = direction_map[direction]
        next_pos = (pos[0] + dy, pos[1] + dx)

        if next_pos in available_positions:
            next_positions.append(next_pos)

    return next_positions

def find_shelter_distances(robot, available_positions, shelters):
    queue = [(robot, 0)]
    visited = {robot}
    shelter_distances = {}

    while queue:
        pos, distance = queue.pop(0)

        if pos in shelters:
            shelter_distances[pos] = distance

        if len(shelter_distances) == len(shelters):
            break

        next_positions = get_next_positions(pos, available_positions)

        for next_pos in next_positions:

            if next_pos in visited:
                continue

            visited.add(next_pos)
            queue.append((next_pos, distance + 1))

    return shelter_distances

def get_region_distances(region):
    available_positions = set(
        region.paths + region.robots + region.shelters
    )
    shelters = set(region.shelters)

    robot_distances = {}

    for robot in region.robots:
        robot_distances[robot] = find_shelter_distances(
            robot, available_positions, shelters
        )

    return robot_distances


def solve_part_I():
    regions = read_file()

    result = 1

    for i, region in enumerate(regions):
        robot_distances = get_region_distances(region)
        region_sum = 0

        for start, robot_distance in robot_distances.items():
            print(f"For region {i}, for the robot at {start} found distances: {robot_distance}")
            region_sum += sum(robot_distance.values())

        result *= region_sum

    return result


# result_1 = solve_part_I()
# print(result_1)

def get_next_state(robots, direction, available_positions):
    dy, dx, _ = direction_map[direction]

    occupied = set(robots)

    ordered_robots = sorted(
        robots, reverse=direction in ('right', 'down')
    )

    for robot in ordered_robots:
        next_pos = (robot[0] + dy, robot[1] + dx)

        if next_pos not in available_positions:
            continue

        if next_pos in occupied:
            continue

        occupied.remove(robot)
        occupied.add(next_pos)

    return tuple(sorted(occupied))


def get_robot_goals(region, transitions):
    goals = {}
    occupied = set()

    for robot in region.robots:
        queue = [robot]
        visited = {robot}

        for pos in queue:
            for direction in directions:
                next_pos = transitions[pos, direction]

                if next_pos in visited:
                    continue

                visited.add(next_pos)
                queue.append(next_pos)

        shelters = visited.intersection(region.shelters)

        if occupied.intersection(visited) or len(shelters) != 1:
            raise ValueError('Unexpected region structure')

        occupied.update(visited)
        goals[robot] = next(iter(shelters))

    return goals


def get_robot_transitions(region):
    available_positions = set(
        region.paths + region.robots + region.shelters
    )

    transitions = {}
    previous_positions = {}

    for pos in available_positions:
        for direction in directions:
            dy, dx, _ = direction_map[direction]
            next_pos = (pos[0] + dy, pos[1] + dx)

            if next_pos not in available_positions:
                next_pos = pos

            transitions[pos, direction] = next_pos

            previous_positions.setdefault(
                (next_pos, direction), []
            ).append(pos)

    return transitions, previous_positions


def get_pattern_distances(pattern, goals, previous_positions):
    target = tuple(goals[robot] for robot in pattern)

    distances = {target: 0}
    queue = [target]

    for state in queue:
        for direction in directions:

            previous_states = [()]

            for pos in state:
                previous_states = [
                    prefix + (previous_pos,)
                    for prefix in previous_states
                    for previous_pos in previous_positions.get(
                        (pos, direction), []
                    )
                ]

            for previous_state in previous_states:

                if previous_state in distances:
                    continue

                distances[previous_state] = distances[state] + 1
                queue.append(previous_state)

    return distances


def get_best_pattern(robots, goals, previous_positions, size=4):
    pattern = ()

    for _ in range(min(size, len(robots))):
        best_distance = -1

        for robot in robots:

            if robot in pattern:
                continue

            candidate = pattern + (robot,)

            distances = get_pattern_distances(
                candidate, goals, previous_positions
            )

            distance = distances.get(candidate)

            if distance is None:
                return None, None

            if distance > best_distance:
                best_distance = distance
                best_pattern = candidate
                best_distances = distances

        pattern = best_pattern

    return pattern, best_distances


def find_broadcast_distance_fast(region):
    if not region.robots:
        return 0

    transitions, previous_positions = get_robot_transitions(region)
    goals = get_robot_goals(region, transitions)

    robots = tuple(region.robots)

    pattern, distances = get_best_pattern(
        robots, goals, previous_positions
    )

    if pattern is None:
        return None

    indexes = [robots.index(robot) for robot in pattern]

    target = tuple(goals[robot] for robot in robots)

    queue = {distances[pattern]: [(robots, 0)]}
    visited = {robots: 0}

    while queue:
        priority = min(queue)

        state, distance = queue[priority].pop()

        if not queue[priority]:
            del queue[priority]

        if distance != visited[state]:
            continue

        if state == target:
            return distance

        for direction in directions:

            next_state = tuple(
                transitions[pos, direction] for pos in state
            )

            next_distance = distance + 1

            if next_state in visited:
                if visited[next_state] <= next_distance:
                    continue

            pattern_state = tuple(
                next_state[i] for i in indexes
            )

            remaining = distances.get(pattern_state)

            if remaining is None:
                continue

            visited[next_state] = next_distance

            priority = next_distance + remaining

            queue.setdefault(priority, []).append(
                (next_state, next_distance)
            )

    return None


def solve_part_II():
    regions = read_file()

    result = 1

    for i, region in enumerate(regions):
        distance = find_broadcast_distance_fast(region)

        print(f"for region {i}: distance: {distance}")

        result *= distance

    return result


result_2 = solve_part_II()
print(result_2)
