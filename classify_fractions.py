"""
Script para clasificar fracciones arancelarias en categorías sectoriales.
Usa como referencia principal: descripción de la fracción y clasificación SCIAN.
"""

import pandas as pd

# ── Mapeo SCIAN → Categoría reclasificada ─────────────────────────────────────
SCIAN_MAP = {
    # Química
    "Fabricación de otros productos químicos":                                     "Química",
    "Fabricación de otros productos químicos básicos orgánicos":                   "Química",
    "Fabricación de otros productos químicos básicos inorgánicos":                 "Química",
    "Fabricación de jabones, limpiadores y dentífricos":                           "Química",
    "Fabricación de adhesivos":                                                    "Química",
    "Fabricación de cosméticos, perfumes y otras preparaciones de tocador":        "Química",
    "Fabricación de explosivos":                                                   "Química",
    "Fabricación de gases industriales":                                           "Química",
    "Fabricación de aceites y grasas lubricantes":                                 "Química",
    "Fabricación de tintas para impresión":                                        "Química",
    "Fabricación de velas y veladoras":                                            "Química",
    "Fabricación de cerillos":                                                     "Química",

    # Resinas sintéticas → Química (polímeros en formas primarias, base química)
    "Fabricación de resinas sintéticas":                                           "Química",

    # Productos plásticos y de caucho
    "Fabricación de otros productos de hule":                                      "Productos plásticos y de caucho",
    "Fabricación de llantas y cámaras":                                            "Productos plásticos y de caucho",
    "Fabricación de tubería y conexiones, y tubos para embalaje":                  "Productos plásticos y de caucho",
    "Fabricación de hules sintéticos":                                             "Productos plásticos y de caucho",
    "Revitalización de llantas":                                                   "Productos plásticos y de caucho",
    "Fabricación de espumas y productos de poliestireno":                          "Productos plásticos y de caucho",

    # Papel, imprenta e industria editorial
    "Impresión de formas continuas y otros impresos":                              "Papel, imprenta e industria editorial",
    "Impresión de libros, periódicos y revistas":                                  "Papel, imprenta e industria editorial",
    "Fabricación de pulpa":                                                        "Papel, imprenta e industria editorial",
    "Fabricación de envases de cartón":                                            "Papel, imprenta e industria editorial",
    "Fabricación de cartón y cartoncillo a partir de pulpa":                       "Papel, imprenta e industria editorial",
    "Fabricación de pañales desechables y productos sanitarios":                   "Papel, imprenta e industria editorial",

    # Industria de la madera
    "Aserraderos integrados":                                                      "Industria de la madera",
    "Fabricación de productos de materiales trenzables, excepto palma":            "Industria de la madera",
    "Tala de árboles":                                                             "Industria de la madera",
    "Recolección de productos forestales":                                         "Industria de la madera",

    # Fabricación de otros productos minerales no metálicos
    "Fabricación de cemento y productos a base de cemento en plantas integradas":  "Fabricación de otros productos minerales no metálicos",
    "Minería de piedra caliza":                                                    "Fabricación de otros productos minerales no metálicos",

    # Alimentos, bebidas y tabaco
    "Elaboración de derivados y fermentos lácteos":                                "Alimentos, bebidas y tabaco",
    "Elaboración de féculas y otros almidones y sus derivados":                    "Alimentos, bebidas y tabaco",

    # Textiles, artículos de vestir e industria del cuero
    "Fabricación de bolsos de mano, maletas y similares":                          "Textiles, artículos de vestir e industria del cuero",
    "Fabricación de artículos deportivos":                                         "Textiles, artículos de vestir e industria del cuero",

    # Equipo profesional y científico
    "Fabricación de material desechable de uso médico":                            "Equipo profesional y científico",
}


# ── Reglas por capítulo SA (primeros 2 dígitos de fracción) ───────────────────
CHAPTER_MAP = {
    "30": "Química",                                    # Productos farmacéuticos
    "32": "Química",                                    # Colorantes, pinturas, barnices
    "33": "Química",                                    # Aceites esenciales, cosméticos
    "34": "Química",                                    # Jabones, preparaciones de limpieza
    "35": "Química",                                    # Albuminoides, almidones, colas
    "36": "Química",                                    # Pólvoras, explosivos, pirotecnia
    "37": "Química",                                    # Productos fotográficos
    "38": "Química",                                    # Productos químicos diversos
    "39": "Química",                                    # Plásticos en formas primarias/artículos
    "40": "Productos plásticos y de caucho",            # Caucho y sus manufacturas
    "42": "Textiles, artículos de vestir e industria del cuero",  # Artículos de cuero, bolsos
    "44": "Industria de la madera",                     # Madera y artículos de madera
    "45": "Industria de la madera",                     # Corcho y sus manufacturas
    "46": "Industria de la madera",                     # Manufacturas de trenzado, cestería
    "47": "Papel, imprenta e industria editorial",      # Pulpa de madera, papel reciclado
    "48": "Papel, imprenta e industria editorial",      # Papel y cartón, manufacturas
    "49": "Papel, imprenta e industria editorial",      # Productos editoriales, impresos
}


def get_chapter(fraccion):
    """Obtiene el capítulo SA (2 primeros dígitos)."""
    s = str(fraccion).strip()
    if len(s) >= 2 and s[:2].isdigit():
        return s[:2]
    return None


def classify_row(row):
    """Clasifica una fila usando SCIAN → Capítulo → Descripción como cascada."""
    scian = str(row["Clasif SCIAN"]).strip()
    descripcion = str(row["Descripción"]).upper().strip()
    fraccion = row["Fracción"]
    chapter = get_chapter(fraccion)

    # 1. SCIAN directo
    if scian in SCIAN_MAP:
        cat = SCIAN_MAP[scian]
        # Refinamiento para capítulos 39/40: artículos plásticos (3916-3926, 4001-4017)
        # que no son resinas → "Productos plásticos y de caucho"
        if chapter in ("39", "40"):
            # Solo resinas sintéticas primarias (3901-3915) van a Química
            # Artículos plásticos (3916-3926) y caucho (40xx) → Productos plásticos
            try:
                frac_num = int(str(fraccion)[:4])
                if chapter == "39" and frac_num >= 3916:
                    return "Productos plásticos y de caucho"
                if chapter == "40":
                    return "Productos plásticos y de caucho"
            except (ValueError, TypeError):
                pass
        return cat

    # 2. "Otras industrias manufactureras" → descripción primero, luego capítulo SA
    if scian == "Otras industrias manufactureras":
        # Chequear palabras clave de descripción ANTES del capítulo SA
        if any(kw in descripcion for kw in ["BOTIQUIN", "MEDIC", "QUIRURG", "CLINICO",
                                            "CATETER", "SONDA", "VENDA", "ESTERIL"]):
            return "Equipo profesional y científico"
        if chapter in CHAPTER_MAP:
            base = CHAPTER_MAP[chapter]
            # Capítulo 39 artículos de plástico → Productos plásticos y de caucho
            if chapter == "39":
                try:
                    frac_num = int(str(fraccion)[:4])
                    if frac_num >= 3916:
                        return "Productos plásticos y de caucho"
                except (ValueError, TypeError):
                    pass
                return "Química"
            return base
        if any(kw in descripcion for kw in ["PLASTICO", "EMPAQUE", "HULE", "CAUCHO", "JUNTA", "SELLO"]):
            return "Productos plásticos y de caucho"
        if any(kw in descripcion for kw in ["MADERA", "MARCO", "MUEBLE", "CORCHO"]):
            return "Industria de la madera"
        return "Química"

    # 3. SCIAN = "---" o vacío → usar capítulo SA, luego descripción
    if scian in ("---", "", "nan", "None"):
        if chapter in CHAPTER_MAP:
            base = CHAPTER_MAP[chapter]
            if chapter == "39":
                try:
                    frac_num = int(str(fraccion)[:4])
                    if frac_num >= 3916:
                        return "Productos plásticos y de caucho"
                except (ValueError, TypeError):
                    pass
                return "Química"
            return base

        # Sin capítulo claro: inferir por descripción
        desc_keywords = {
            "Alimentos, bebidas y tabaco": [
                "ALIMENTO", "BEBIDA", "TABACO", "COMIDA", "CEREAL", "TRIGO", "MAIZ",
                "AZUCAR", "SAL ", "CARNE", "PESCADO", "FRUTA", "VEGETAL", "LACTEO",
                "LECHE", "QUESO", "MANTEQUILLA", "ACEITE VEGETAL", "HARINA",
            ],
            "Textiles, artículos de vestir e industria del cuero": [
                "TELA", "TEJIDO", "FIBRA", "HILO", "ROPA", "VESTIDO", "PRENDA",
                "CUERO", "PIEL", "CALZADO", "BOLSO", "MALETA",
            ],
            "Industria de la madera": [
                "MADERA", "TABLA", "ROBLE", "PINO", "CAOBA", "TRONCO", "TABLERO",
                "CONTRACHAPADO", "MDF", "PARQUET", "BAMBU", "BEJUCO", "MIMBRE",
            ],
            "Papel, imprenta e industria editorial": [
                "PAPEL", "CARTON", "CELULOSA", "IMPRES", "LIBRO", "REVISTA",
                "PERIODICO", "CUADERNO", "FORMULARIO",
            ],
            "Productos plásticos y de caucho": [
                "PLASTICO", "POLIETILENO", "POLIPROPILENO", "PVC", "POLIMERO",
                "HULE", "CAUCHO", "GOMA", "NEUMATICO", "LLANTA", "TUBERIA",
            ],
            "Química": [
                "QUIMICO", "REACTIVO", "SOLUCION", "ACIDO", "BASE SODADA", "CAL",
                "ALBUMINA", "PLASMA", "INSULINA", "FARMACO", "MEDICAMENTO",
                "PIGMENTO", "TINTE", "BARNIZ", "PINTURA", "ACEITE ESENCIAL",
                "RESINA", "ADHESIVO", "GAS INDUSTRIAL", "SOLVENTE",
            ],
            "Equipo profesional y científico": [
                "CATETER", "SONDA", "VENDA", "APOSI", "MEMBRANA", "ESTERIL",
                "CIRUGIA", "MEDIC", "BOTIQUIN", "INSTRUMENTAL",
            ],
        }
        for cat, keywords in desc_keywords.items():
            if any(kw in descripcion for kw in keywords):
                return cat

        return "Química"  # fallback

    # 4. SCIAN desconocido → capítulo SA
    if chapter in CHAPTER_MAP:
        base = CHAPTER_MAP[chapter]
        if chapter == "39":
            try:
                frac_num = int(str(fraccion)[:4])
                if frac_num >= 3916:
                    return "Productos plásticos y de caucho"
            except (ValueError, TypeError):
                pass
        return base

    return "Química"  # fallback final


# ── Procesamiento ─────────────────────────────────────────────────────────────
def main():
    df = pd.read_excel("Catálogo 2.xlsx")
    print(f"Registros cargados: {len(df)}")

    df["Categoría reclasificada"] = df.apply(classify_row, axis=1)

    # Verificar que no haya sin clasificar
    sin_cat = df["Categoría reclasificada"].isna().sum()
    print(f"Registros sin clasificar: {sin_cat}")

    # Distribución
    print("\nDistribución por Categoría reclasificada:")
    print(df["Categoría reclasificada"].value_counts().to_string())

    # Guardar resultado
    output_path = "Catálogo_Reclasificado.xlsx"
    df.to_excel(output_path, index=False)
    print(f"\nArchivo guardado: {output_path}")
    return df


if __name__ == "__main__":
    df_result = main()
