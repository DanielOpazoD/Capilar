"""Estrés separado en 40 manos nuevas, con actividad de un dedo vecino."""

from banco538 import b, design

b.GROUPS = {"vecino": range(31086001, 31086041)}


def challenge(seed):
    return dict(design(seed), neighbor=True)


b.design = challenge
if __name__ == "__main__":
    b.main()
