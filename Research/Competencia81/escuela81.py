import capturar81
from datos81 import prepare

if __name__ == "__main__":
    capturar81.SETS = {"escuelaA": 3651001, "escuelaB": 3652001}
    capturar81.main()
    prepare(("escuelaA", "escuelaB"), "ampliado")
