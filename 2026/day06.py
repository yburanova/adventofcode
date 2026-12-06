from pyvis.network import Network
import networkx as nx
from collections import namedtuple
import numpy as np

filepath = "day06.txt"

Node = namedtuple('Node', 'label outputs')

def read_file():
    nodes = []
    with open(filepath) as file:
        for line in file.readlines():
            tokens = line.strip().split("-")
            node = Node(tokens[0], tokens[1].split(','))
            nodes.append(node)

    return nodes

def create_graph(nodes):
    graph_list = {node.label: node.outputs for node in nodes}
    #print(graph_list)
    G = nx.DiGraph(graph_list)
    #visualize(G)
    return G

def visualize(G):
    nt = Network('600px', '600px', directed=True)
    nt.from_nx(G)
    nt.show('nx.html', notebook=False)


def solve_part_I():
    nodes = read_file()
    print(nodes)

    G = create_graph(nodes).to_undirected()

    center = nx.center(G)

    print(center)

    return 0


def solve_part_II():
    nodes = read_file()

    G = create_graph(nodes).to_undirected()

    # Find corner nodes
    corners = [v for v in G if G.degree(v) == 2]

    # Select first corner
    A = corners[0]
    print(A)
    dA = nx.single_source_shortest_path_length(G, A)

    # Find an adjacent corner
    B = min(
        (v for v in corners if v != A),
        key=lambda v: dA[v]
    )
    print(B)

    dB = nx.single_source_shortest_path_length(G, B)
    L = dA[B]

    pos = {}

    for v in G.nodes:
        x = (dA[v] - dB[v] + L) / 2
        y = (dA[v] + dB[v] - L) / 2

        pos[v] = (x, y)


    visualize(G)

    nx.set_node_attributes(G, pos, "pos")

    print(f"Node '1': {G.nodes['1']['pos']}")
    print(f"Node '2': {G.nodes['2']['pos']}")
    print(f"Node '3': {G.nodes['3']['pos']}")
    print(f"Node '2026': {G.nodes['2026']['pos']}")

    known = {
        '1': (47, 30),
        '2': (29, 59),
        '3': (56, 35)
    }

    offset = np.mean([
        np.array(known[v]) + np.array(pos[v])
        for v in known
    ], axis=0)

    coords = {
        v: tuple(offset - np.array(p))
        for v, p in pos.items()
    }

    nx.set_node_attributes(G, coords, "pos")

    print(coords['2026'])

    return 0



# result_1 = solve_part_I()
# print(result_1)


result_2 = solve_part_II()
print(result_2)
