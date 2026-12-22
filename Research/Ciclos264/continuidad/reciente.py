"""Enlaces verificados contra la textura original y la reciente, sin sumar los desplazamientos."""

from identidad import Identity


class Recent:
    def __init__(self, first, origin, axis):
        self.fixed = Identity(first, origin, axis)
        self.previous = None
        self.axis = axis
        self.time = None

    def locate(self, gray, time):
        self.fixed.score = 0
        strict = self.fixed.locate(gray)
        point = strict
        if (
            point is None
            and self.previous is not None
            and self.fixed.score >= 0.7
            and 0 < time - self.time <= 0.10001
        ):
            # La búsqueda inicial propone y la textura reciente solo confirma.
            candidate = self.fixed.aligned
            probe = Identity(self.previous, self.origin, self.axis)
            confirm = probe.locate(gray)
            if (
                confirm is not None
                and ((candidate - confirm) ** 2).sum() < (0.05 * self.fixed.d) ** 2
            ):
                point = candidate
        if point is not None:
            self.origin = point
            self.previous = gray
            self.time = time
        return strict, point
