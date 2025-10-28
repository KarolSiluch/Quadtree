import pygame
from random import random, uniform


class Point:
    def __init__(self, x, y, direction: pygame.Vector2, velocity: int):
        self._x, self._y = x, y
        self._direction = direction * velocity

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    def update(self):
        self._x += self._direction.x
        self._y += self._direction.y

        if self._x < 0 or self.x > screen_size:
            self._direction.x *= -1

        if self._y < 0 or self.y > screen_size:
            self._direction.y *= -1

    def print(self, display: pygame.Surface):
        pygame.draw.circle(display, 'red', (self._x, self._y), 3)


class ParentNode:
    def __init__(self, max_n: int, x, y, r, depth):
        self._x, self._y = x, y
        self._r = r
        self._child_nodes: dict[str, LeafNode | ParentNode] = {
            'ul': LeafNode(max_n, x, y, r // 2, depth + 1),
            'ur': LeafNode(max_n, x + r // 2, y, r // 2, depth + 1),
            'dl': LeafNode(max_n, x, y + r // 2, r // 2, depth + 1),
            'dr': LeafNode(max_n, x + r // 2, y + r // 2, r // 2, depth + 1)
        }

    def replace_child_node(self, id, point: Point):
        if new_child_node := self._child_nodes[id].add(point):
            self._child_nodes[id] = new_child_node

    def add(self, point: Point):
        if point.x < self._x + self._r // 2 and point.y < self._y + self._r // 2:
            self.replace_child_node('ul', point)
        elif point.x >= self._x + self._r // 2 and point.y < self._y + self._r // 2:
            self.replace_child_node('ur', point)
        elif point.x < self._x + self._r // 2 and point.y >= self._y + self._r // 2:
            self.replace_child_node('dl', point)
        elif point.x >= self._x + self._r // 2 and point.y >= self._y + self._r // 2:
            self.replace_child_node('dr', point)

    def print(self, display: pygame.Surface):
        for node in self._child_nodes.values():
            node.print(display)


class LeafNode:
    def __init__(self, max_n, x, y, r, depth):
        self._x, self._y = x, y
        self._r = r
        self._max_n = max_n
        self._points: list[Point] = []
        self._depth = depth

    def add(self, point: Point) -> None | ParentNode:
        if len(self._points) >= self._max_n and self._depth < 10:
            new_parent = ParentNode(self._max_n, self._x, self._y, self._r, self._depth)
            new_parent.add(point)
            for point in self._points:
                new_parent.add(point)
            return new_parent
        else:
            self._points.append(point)

    def print(self, display: pygame.Surface):
        color = 255 * (min(10, self._depth)) / 10
        pygame.draw.rect(display, (color, color, color), pygame.Rect(self._x, self._y, self._r, self._r), 1)
        for point in self._points:
            point.print(display)


class QuadTree:
    def __init__(self, max_n: int, x, y, r):
        self._max_n = max_n
        self._x, self._y = x, y
        self._r = r
        self._root = LeafNode(max_n, x, y, r, 0)
        self._points: list[Point] = []

    def update(self):
        self._root = LeafNode(self._max_n, self._x, self._y, self._r, 0)
        for point in self._points:
            point.update()
            self.add_to_root(point)

    def add_to_root(self, point: Point):
        if new_root := self._root.add(point):
            self._root = new_root

    def add(self, point: Point) -> None:
        self._points.append(point)
        self.add_to_root(point)

    def print(self, display: pygame.Surface):
        self._root.print(display)


running = True
screen_size = 1024
display = pygame.display.set_mode((screen_size, screen_size))
clock = pygame.time.Clock()
tree = QuadTree(2, 0, 0, screen_size)
for _ in range(200):
    tree.add(Point(screen_size * random(), screen_size * random(), pygame.Vector2(uniform(-1, 1), uniform(-1, 1)).normalize(), 5 * random()))
last_mouse_status = False
mouse_status = False


while running:
    clock.tick(60)
    last_mouse_status = mouse_status
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type in {pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP}:
            if event.button == 1:
                mouse_status = pygame.MOUSEBUTTONDOWN == event.type

    tree.update()
    if mouse_status and not last_mouse_status:
        tree.add(Point(*pygame.mouse.get_pos(), pygame.Vector2(random(), random()).normalize(), 0 * random()))
    display.fill('white')
    tree.print(display)
    pygame.display.update()
