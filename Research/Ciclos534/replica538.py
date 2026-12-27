"""Segunda prueba intacta para la hipótesis de complementariedad. Sin reentrenar."""

from banco538 import b

b.GROUPS = {"repA": range(31084001, 31084033), "repB": range(31085001, 31085033)}
if __name__ == "__main__":
    b.main()
