import numpy as np
from scipy.spatial import ConvexHull
from shapely.geometry import LineString, Point


def nearest_point_old(X, x):
    lines = LineString(X)
    point = Point(x)
    distance = lines.project(point)
    y = lines.interpolate(distance)
    return y, distance


def nearest_point(X, x):
    X = np.asarray(X)
    hull = ConvexHull(X)
    min_dist, best_inter = float("inf"), None
    for simplex in hull.simplices:
        line = LineString(X[simplex])
        intersection = line.interpolate(line.project(Point(x)))
        distance = intersection.distance(Point(x))
        if distance < min_dist:
            min_dist, best_inter = distance, intersection
    return best_inter, min_dist


def main():
    X = [(1, 0), (0.29, 0.29), (0.1, 0.2), (0, 1)]
    hull = ConvexHull(X)
    lines = [(hull.points[a], hull.points[b]) for a, b in hull.simplices]
    print(lines)
    x = (1, 1)
    y, distance = nearest_point(X, x)
    print(f"The intersection point is {y} and its distance from {x} is {distance:.2f}.")
    x = (0, 0)
    y, distance = nearest_point(X, x)
    print(f"The intersection point is {y} and its distance from {x} is {distance:.2f}.")


if __name__ == "__main__":
    main()
