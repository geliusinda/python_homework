#Task5

import math

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        if not isinstance(other, Point):
            return False
        return self.x == other.x and self.y == other.y

    def __str__(self):
        return f"Point at ({self.x}, {self.y})"

    def distance_to(self, other_point):
        dx = self.x - other_point.x
        dy = self.y - other_point.y
        return math.sqrt(dx * dx + dy * dy)

class Vector(Point):
    def __str__(self):
        return f"Vector [{self.x}, {self.y}]"

    def __add__(self, other):
        if isinstance(other, Vector):
            return Vector(self.x + other.x, self.y + other.y)
        return NotImplemented

if __name__ == "__main__":
    home = Point(1, 2)
    work = Point(4, 6)

    print(home)
    print(f"Same as work? {home == work}")
    print(f"Distance to work: {home.distance_to(work):.2f}")

    velocity1 = Vector(3, -1)
    velocity2 = Vector(-2, 5)

    print("\nVectors:")
    print("v1:", velocity1)
    print("v2:", velocity2)

    combined = velocity1 + velocity2
    print("Combined vector:", combined)
