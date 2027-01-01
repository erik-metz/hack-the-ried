"""Route missing GTFS shapes on connected regional OSM passenger tracks."""
import heapq
import math
from collections import OrderedDict
from itertools import pairwise

MAX_SNAP_M = 250
SNAP_PENALTY = 3


def distance(a, b):
    return math.hypot((a[0]-b[0])*111320, (a[1]-b[1])*111320*math.cos(math.radians(a[0])))


class RailGeometry:
    def __init__(self, edges):
        self.nodes = {}
        self.graph = {}
        self.cache = OrderedDict()
        for left, right, a, b in edges:
            self.nodes[left] = (a[1], a[0])
            self.nodes[right] = (b[1], b[0])
            length = distance(self.nodes[left], self.nodes[right])
            self.graph.setdefault(left, {})[right] = length
            self.graph.setdefault(right, {})[left] = length

    def route(self, a, b):
        key = (tuple(a), tuple(b))
        if key in self.cache:
            return self.cache[key]
        result = self._route(a, b)
        self.cache[key] = result
        if len(self.cache) > 4096:
            self.cache.popitem(last=False)
        return result

    def _snap(self, point):
        """The closest node on each nearby strand of track, with its snap cost.

        Only local minima count: a stop next to a level crossing must not end on
        an earlier node of the same track, which would skip the crossing.
        """
        near = {n: d for n, p in self.nodes.items() if (d := distance(point, p)) <= MAX_SNAP_M}
        return {n: SNAP_PENALTY*d for n, d in near.items()
                if all(d <= near.get(m, float('inf')) for m in self.graph[n])}

    def _route(self, a, b):
        if not self.nodes:
            return None
        # Parallel tracks are often separate components because crossovers are not
        # imported. Try every track near each stop instead of only the closest
        # node; the snap penalty still prefers the track the stop belongs to.
        starts, ends = self._snap(a), self._snap(b)
        if not starts or not ends or min(starts, key=starts.get) == min(ends, key=ends.get):
            return None
        limit = distance(a, b)*1.8+500
        costs = dict(starts)
        travelled = dict.fromkeys(starts, 0)
        previous = {}
        queue = [(cost, node) for node, cost in starts.items()]
        heapq.heapify(queue)
        best, end = float('inf'), None
        while queue:
            cost, node = heapq.heappop(queue)
            if cost >= best:
                break
            if cost != costs[node]:
                continue
            if node in ends and travelled[node] and cost+ends[node] < best:
                best, end = cost+ends[node], node
            for neighbour, length in self.graph[node].items():
                candidate = cost+length
                if candidate < costs.get(neighbour, float('inf')) and travelled[node]+length <= limit:
                    costs[neighbour] = candidate
                    travelled[neighbour] = travelled[node]+length
                    previous[neighbour] = node
                    heapq.heappush(queue, (candidate, neighbour))
        if end is None:
            return None
        path = [end]
        while path[-1] in previous:
            path.append(previous[path[-1]])
        return [self.nodes[n] for n in reversed(path)]

    def trajectory(self, points):
        output = []
        supported = []
        for left, right in pairwise(points):
            output.append(left)
            if right[0] <= left[0] or distance(left[1:], right[1:]) < 20:
                continue
            path = self.route(left[1:], right[1:])
            if not path:
                continue
            lengths = [0]
            for a, b in pairwise(path):
                lengths.append(lengths[-1]+distance(a, b))
            if not lengths[-1]:
                continue
            segment = [[left[0]+(right[0]-left[0])*length/lengths[-1], *point]
                       for length, point in zip(lengths, path)]
            supported.append(segment)
            output.extend(segment[1:-1])
        if points:
            output.append(points[-1])
        return output, supported


_geometry_key = None
_geometry = None


async def load_geometry(conn, now):
    global _geometry_key, _geometry
    row = await (await conn.execute("""SELECT payload_sha256,data FROM collected_datasets
        WHERE dataset='map/layers/crossings' AND expires_at>%s ORDER BY fetched_at DESC LIMIT 1""", (now,))).fetchone()
    if not row:
        return None
    if row[0] != _geometry_key:
        _geometry_key = row[0]
        _geometry = RailGeometry(row[1].get('rail_edges', []))
    return _geometry
