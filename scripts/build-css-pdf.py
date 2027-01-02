#!/usr/bin/env python3
"""Deriva la variante de Tailwind para PDF a partir del CSS compilado.

WeasyPrint 65 no entiende las capas @layer ni el selector :host que emite
Tailwind v4, asi que esta variante deshace las capas, descarta la capa
properties y deja los tokens del tema bajo :root.

Uso: build-css-pdf.py <entrada.css> <salida.css>
"""

import sys


def deshacer_capas(css):
    salida = []
    i = 0
    largo = len(css)
    while i < largo:
        if css.startswith("/*", i):
            fin = css.find("*/", i + 2)
            fin = largo if fin == -1 else fin + 2
            salida.append(css[i:fin])
            i = fin
            continue
        if css[i] in "\"'":
            comilla = css[i]
            j = i + 1
            while j < largo:
                if css[j] == "\\":
                    j += 2
                    continue
                if css[j] == comilla:
                    j += 1
                    break
                j += 1
            salida.append(css[i:j])
            i = j
            continue
        if css.startswith("@layer", i):
            j = i + 6
            while j < largo and css[j] not in "{;":
                j += 1
            if j >= largo:
                break
            if css[j] == ";":
                i = j + 1
                continue
            nombre = css[i + 6:j].strip()
            profundidad = 1
            k = j + 1
            while k < largo and profundidad:
                if css[k] == "{":
                    profundidad += 1
                elif css[k] == "}":
                    profundidad -= 1
                k += 1
            if nombre == "properties":
                inicio = css.rfind("{", j, k)
                fin = css.find("}", inicio)
                if inicio != -1 and fin != -1:
                    salida.append(":root{" + css[inicio + 1:fin] + "}")
            else:
                salida.append(deshacer_capas(css[j + 1:k - 1]))
            i = k
            continue
        salida.append(css[i])
        i += 1
    return "".join(salida)


def main():
    if len(sys.argv) != 3:
        print("uso: build-css-pdf.py <entrada.css> <salida.css>", file=sys.stderr)
        return 1
    with open(sys.argv[1], encoding="utf-8") as archivo:
        css = archivo.read()
    css = deshacer_capas(css)
    css = css.replace(":root,:host{", ":root{").replace(":root, :host{", ":root{")
    with open(sys.argv[2], "w", encoding="utf-8") as archivo:
        archivo.write(css)
    return 0


if __name__ == "__main__":
    sys.exit(main())
