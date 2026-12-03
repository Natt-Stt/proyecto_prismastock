import hashlib

import pandas as pd
import streamlit as st

from database import cargar_productos, guardar_productos, initialize_database
from exportar import resumen_excel
from prismastock import (
    ajustar_movimientos,
    analizar_periodo,
    datos_demo,
    inventario_en_el_tiempo,
    primer_dia_sin_stock,
)

CODE = "Código"
INITIAL_STOCK = "Stock inicial"
MINIMUM_STOCK = "Stock mínimo"
OPTIMAL_STOCK = "Stock óptimo"
STOCK_COLUMNS = [INITIAL_STOCK, MINIMUM_STOCK, OPTIMAL_STOCK]
DEMO_MODE = "Demostración"

initialize_database()

st.set_page_config(
    page_title="PrismaStock | Inventario",
    page_icon="📦",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root {
        color-scheme: dark;
        --page: #101816;
        --sidebar: #182622;
        --surface: #1e2d28;
        --border: #354940;
        --text: #f1f5f2;
        --muted: #b7c7bf;
        --accent: #82ddb0;
    }
    .stApp { background: var(--page); color: var(--text); }
    [data-testid="stSidebar"] { background: var(--sidebar); }
    [data-testid="stHeader"] { background: rgba(16, 24, 22, 0.9); }
    .brand { border-bottom: 1px solid var(--border); padding-bottom: 1rem; margin-bottom: 1rem; }
    .brand h1, h1, h2, h3, h4 { color: var(--accent); }
    .brand h1 { margin-bottom: 0.2rem; }
    .brand p, .stCaption, [data-testid="stCaptionContainer"] { color: var(--muted); }
    .stMarkdown, .stText, label, [data-testid="stWidgetLabel"] { color: var(--text); }
    div[data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--border);
        padding: 1rem;
        border-radius: 0.5rem;
    }
    div[data-testid="stMetricLabel"], div[data-testid="stMetricDelta"] { color: var(--muted); }
    div[data-testid="stMetricValue"] { color: var(--accent); }
    [data-baseweb="input"], [data-baseweb="select"], [data-baseweb="textarea"] {
        background: var(--surface);
        border-color: var(--border);
    }
    [data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
        color: var(--text);
        -webkit-text-fill-color: var(--text);
    }
    div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {
        border: 1px solid var(--border);
        border-radius: 0.5rem;
    }
    div.stButton > button[kind="primary"], div.stDownloadButton > button {
        background: #246b50;
        border-color: #3a956c;
        color: #ffffff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def demo_products():
    codes, names, initial, minimum, optimal, _, _, _ = datos_demo()
    return pd.DataFrame(
        {
            CODE: codes,
            "Producto": names,
            INITIAL_STOCK: initial,
            MINIMUM_STOCK: minimum,
            OPTIMAL_STOCK: optimal,
        }
    )


def movement_frame(product_names, values):
    days = len(values[0]) if values else 0
    data = {
        f"Día {day + 1}": [row[day] for row in values] for day in range(days)
    }
    frame = pd.DataFrame(data, index=range(len(product_names)))
    frame.insert(0, "Producto", product_names)
    return frame


def movement_values(frame):
    """Valores de un editor de movimientos; una celda vacía cuenta como 0."""
    return frame.drop(columns="Producto").apply(pd.to_numeric, errors="coerce").fillna(0)


def compute_results(products, sales_matrix, restock_matrix, days, horizon):
    initial = products[INITIAL_STOCK].astype(int).tolist()
    minimum = products[MINIMUM_STOCK].astype(int).tolist()
    optimal = products[OPTIMAL_STOCK].astype(int).tolist()
    codes = products[CODE].astype(str).tolist()
    names = products["Producto"].astype(str).tolist()

    results = analizar_periodo(initial, minimum, optimal,
                               sales_matrix, restock_matrix, days)
    rows = []
    for index, r in enumerate(results):
        rows.append(
            {
                CODE: codes[index],
                "Producto": names[index],
                "Inicial": r["inicial"],
                "Ventas": r["vendidas"],
                "Reposiciones": r["recibidas"],
                "Stock actual": r["final"],
                "Mínimo": minimum[index],
                "Consumo/día": r["consumo"],
                "Días al mínimo": r["dias_minimo"],
                "Estado": r["estado"],
                "Comprar": r["comprar"],
                "Días al agotamiento": r["dias_agotamiento"],
            }
        )

    projection = pd.DataFrame(
        {
            names[i]: [
                max(inventario_en_el_tiempo(r["final"], r["consumo"], day), 0)
                for day in range(horizon + 1)
            ]
            for i, r in enumerate(results)
        },
        index=[f"Día {day}" for day in range(horizon + 1)],
    )
    return (
        pd.DataFrame(rows),
        projection,
        sum(r["vendidas"] for r in results),
        sum(r["final"] for r in results),
    )


st.markdown(
    """
    <div class="brand">
      <h1>PrismaStock</h1>
      <p>Control y proyección de inventario para pequeños negocios.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Configuración")
    mode = st.radio("Datos", [DEMO_MODE, "Mi inventario"])
    period_days = st.number_input(
        "Días del período",
        min_value=1,
        max_value=365,
        value=5 if mode == DEMO_MODE else 7,
    )
    horizon = st.slider("Días a proyectar", 1, 30, 7)

is_demo = mode == DEMO_MODE
if is_demo:
    default_products = demo_products()
else:
    saved_products = cargar_productos()
    default_products = pd.DataFrame(
        saved_products,
        columns=[CODE, "Producto", INITIAL_STOCK, MINIMUM_STOCK, OPTIMAL_STOCK],
    )
    if default_products.empty:
        default_products = pd.DataFrame(
            [
                {
                    CODE: "P01",
                    "Producto": "Producto nuevo",
                    INITIAL_STOCK: 0,
                    MINIMUM_STOCK: 0,
                    OPTIMAL_STOCK: 1,
                }
            ]
        )

products = st.data_editor(
    default_products,
    key="products_demo" if is_demo else "products_custom",
    num_rows="dynamic",
    hide_index=True,
    column_config={
        CODE: st.column_config.TextColumn(required=True),
        "Producto": st.column_config.TextColumn(required=True),
        INITIAL_STOCK: st.column_config.NumberColumn(min_value=0, step=1, required=True),
        MINIMUM_STOCK: st.column_config.NumberColumn(min_value=0, step=1, required=True),
        OPTIMAL_STOCK: st.column_config.NumberColumn(min_value=1, step=1, required=True),
    },
)

tab_summary, tab_movements, tab_projection = st.tabs(
    ["Resumen", "Movimientos", "Proyección"]
)

valid_products = not products.empty
if valid_products:
    # Las filas totalmente vacías se ignoran; las incompletas invalidan el catálogo.
    products = products.dropna(how="all").copy()
    products[CODE] = products[CODE].fillna("").astype(str).str.strip().str.upper()
    products["Producto"] = products["Producto"].fillna("").astype(str).str.strip()
    stocks = products[STOCK_COLUMNS].apply(pd.to_numeric, errors="coerce")
    valid_products = bool(
        not products.empty
        and (products[CODE] != "").all()
        and (products["Producto"] != "").all()
        and products[CODE].is_unique
        and products["Producto"].str.lower().is_unique
        and stocks.notna().all().all()
        and (stocks >= 0).all().all()
        and (stocks % 1 == 0).all().all()
        and (stocks[OPTIMAL_STOCK] > stocks[MINIMUM_STOCK]).all()
    )
    if valid_products:
        products[STOCK_COLUMNS] = stocks.astype(int)

if not valid_products:
    st.warning(
        "Complete el catálogo: códigos y nombres sin repetir, stocks enteros "
        "sin celdas vacías y stock óptimo mayor que el mínimo."
    )
else:
    if not is_demo and st.button("Guardar catálogo en SQLite"):
        product_rows = [
            (
                str(row[CODE]),
                str(row["Producto"]),
                int(row[INITIAL_STOCK]),
                int(row[MINIMUM_STOCK]),
                int(row[OPTIMAL_STOCK]),
            )
            for _, row in products.iterrows()
        ]
        guardar_productos(product_rows)
        st.success(
            "Catálogo guardado. Se cargará la próxima vez que abras tu inventario."
        )

    product_names = products["Producto"].tolist()
    product_codes = products[CODE].tolist()
    day_count = int(period_days)

    # Lo ingresado se recuerda por código de producto, para no perderlo al
    # agregar o renombrar productos, o al cambiar los días del período.
    memory_key = f"movements_{mode}"
    if memory_key not in st.session_state:
        if is_demo:
            demo_codes, *_, demo_sales, demo_restocks, _ = datos_demo()
            st.session_state[memory_key] = {
                "sales": dict(zip(demo_codes, demo_sales)),
                "restocks": dict(zip(demo_codes, demo_restocks)),
            }
        else:
            st.session_state[memory_key] = {"sales": {}, "restocks": {}}
    memory = st.session_state[memory_key]

    signature = hashlib.sha1(
        repr((mode, day_count, tuple(product_codes))).encode("utf-8")
    ).hexdigest()[:12]
    base_keys = {kind: f"{kind}_base_{mode}" for kind in ("sales", "restocks")}
    if st.session_state.get(f"signature_{mode}") != signature:
        st.session_state[f"signature_{mode}"] = signature
        for kind, base_key in base_keys.items():
            st.session_state[base_key] = movement_frame(
                product_names,
                ajustar_movimientos(memory[kind], product_codes, day_count),
            )
    for base_key in base_keys.values():
        st.session_state[base_key]["Producto"] = product_names

    day_columns = {
        "Producto": st.column_config.TextColumn(disabled=True),
        **{
            f"Día {day + 1}": st.column_config.NumberColumn(min_value=0, step=1)
            for day in range(day_count)
        },
    }
    with tab_movements:
        st.subheader("Movimientos del período")
        st.caption(
            "Una celda vacía cuenta como 0. La reposición de un día se suma "
            "antes de descontar las ventas de ese día."
        )
        left, right = st.columns(2)
        with left:
            st.markdown("**Ventas**")
            sales = st.data_editor(
                st.session_state[base_keys["sales"]],
                key=f"sales_editor_{signature}",
                hide_index=True,
                column_config=day_columns,
            )
        with right:
            st.markdown("**Reposiciones recibidas**")
            restocks = st.data_editor(
                st.session_state[base_keys["restocks"]],
                key=f"restocks_editor_{signature}",
                hide_index=True,
                column_config=day_columns,
            )

    sales_values = movement_values(sales)
    restock_values = movement_values(restocks)
    numeric_valid = all(
        (values >= 0).all().all() and (values % 1 == 0).all().all()
        for values in (sales_values, restock_values)
    )

    stock_problems = []
    if numeric_valid:
        sales_matrix = sales_values.astype(int).values.tolist()
        restock_matrix = restock_values.astype(int).values.tolist()
        for index, code in enumerate(product_codes):
            memory["sales"][code] = sales_matrix[index]
            memory["restocks"][code] = restock_matrix[index]
            day = primer_dia_sin_stock(
                int(products[INITIAL_STOCK].iloc[index]),
                sales_matrix[index],
                restock_matrix[index],
            )
            if day is not None:
                stock_problems.append(
                    f"{code} - {product_names[index]}: el día {day} se vende "
                    "más de lo que hay en bodega."
                )

    if numeric_valid and not stock_problems:
        summary, projection, total_sold, total_stock = compute_results(
            products, sales_matrix, restock_matrix, day_count, horizon
        )
        with tab_summary:
            metric_a, metric_b, metric_c = st.columns(3)
            metric_a.metric("Unidades vendidas", f"{total_sold:,}")
            metric_b.metric("Existencias finales", f"{total_stock:,}")
            metric_c.metric(
                "Productos con alerta",
                int((summary["Estado"] != "Normal").sum()),
            )

            st.subheader("Estado por producto")
            st.dataframe(
                summary[
                    [
                        CODE,
                        "Producto",
                        "Inicial",
                        "Ventas",
                        "Reposiciones",
                        "Stock actual",
                        "Mínimo",
                        "Estado",
                    ]
                ],
                hide_index=True,
                width="stretch",
            )

            alerts = summary[summary["Estado"] != "Normal"]
            if alerts.empty:
                st.success("Ningún producto requiere reposición por ahora.")
            else:
                st.subheader("Atención de reposición")
                for _, item in alerts.iterrows():
                    message = (
                        f"{item[CODE]} - {item['Producto']}: "
                        f"{item['Stock actual']} unidades "
                        f"(mínimo {item['Mínimo']}). "
                        f"Comprar {item['Comprar']} unidades."
                    )
                    if item["Estado"] == "ALERTA CRÍTICA":
                        st.error(message)
                    else:
                        st.warning(message)

            st.download_button(
                "Descargar resumen en Excel",
                resumen_excel(summary, projection, day_count),
                "prismastock_resumen.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

        with tab_projection:
            st.subheader("Stock proyectado")
            st.line_chart(projection, height=360)
            st.dataframe(projection, width="stretch")
    elif not numeric_valid:
        st.warning("Los movimientos deben ser números enteros iguales o mayores que cero.")
    else:
        st.error(
            "Revise los movimientos: el stock no puede quedar negativo.\n\n"
            + "\n".join(f"- {problem}" for problem in stock_problems)
        )
