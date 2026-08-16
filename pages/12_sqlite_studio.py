from __future__ import annotations
import csv
import io
import json
import sqlite3
import time
from typing import TYPE_CHECKING, Optional, List, Tuple, Any, Dict
import customtkinter as ctk

from core.base_page import BasePage
from components.metric_card import MetricCard

try:
    from CTkTable import CTkTable
    HAS_CTKTABLE = True
except ImportError:
    HAS_CTKTABLE = False

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "SQL Database Studio",
    "icon": "🗄️",
    "order": 12,
    "category": "Development",
    "description": "In-memory SQLite database explorer with schema browser, query presets, CTkTable results, and CSV export."
}


class SqliteStudioPage(BasePage):
    """
    In-Memory SQLite Database Studio.
    Provides schema browsing, query editing with pre-built SQL templates,
    execution timing metrics, tabular results with CTkTable, and CSV/JSON export.
    """

    PRESET_QUERIES = {
        "🔥 Top 10 High-Value Orders (JOIN)": (
            "SELECT \n"
            "    o.id AS order_id,\n"
            "    c.full_name AS customer,\n"
            "    c.country,\n"
            "    o.order_date,\n"
            "    printf('$%.2f', o.total_amount) AS total_amount,\n"
            "    o.status,\n"
            "    o.payment_method\n"
            "FROM orders o\n"
            "JOIN customers c ON o.customer_id = c.id\n"
            "ORDER BY o.total_amount DESC\n"
            "LIMIT 10;"
        ),
        "📊 Revenue by Category (GROUP BY)": (
            "SELECT \n"
            "    cat.category_name,\n"
            "    COUNT(DISTINCT oi.order_id) AS total_orders,\n"
            "    SUM(oi.quantity) AS units_sold,\n"
            "    printf('$%.2f', SUM(oi.quantity * oi.item_price)) AS total_revenue\n"
            "FROM categories cat\n"
            "JOIN products p ON cat.id = p.category_id\n"
            "JOIN order_items oi ON p.id = oi.product_id\n"
            "GROUP BY cat.category_name\n"
            "ORDER BY SUM(oi.quantity * oi.item_price) DESC;"
        ),
        "⭐ VIP Customers & Lifetime Spend": (
            "SELECT \n"
            "    c.id AS customer_id,\n"
            "    c.full_name,\n"
            "    c.loyalty_tier,\n"
            "    c.country,\n"
            "    COUNT(o.id) AS total_orders,\n"
            "    printf('$%.2f', COALESCE(SUM(o.total_amount), 0)) AS lifetime_spend\n"
            "FROM customers c\n"
            "LEFT JOIN orders o ON c.id = o.customer_id\n"
            "GROUP BY c.id\n"
            "ORDER BY SUM(o.total_amount) DESC\n"
            "LIMIT 10;"
        ),
        "⚠️ Low Stock Inventory Alert (< 15 Units)": (
            "SELECT \n"
            "    p.id AS product_id,\n"
            "    p.product_name,\n"
            "    cat.category_name,\n"
            "    printf('$%.2f', p.unit_price) AS unit_price,\n"
            "    p.stock_qty,\n"
            "    p.rating\n"
            "FROM products p\n"
            "JOIN categories cat ON p.category_id = cat.id\n"
            "WHERE p.stock_qty < 15\n"
            "ORDER BY p.stock_qty ASC;"
        ),
        "📦 Full Product Catalog with Categories": (
            "SELECT \n"
            "    p.id,\n"
            "    p.product_name,\n"
            "    cat.category_name,\n"
            "    printf('$%.2f', p.unit_price) AS price,\n"
            "    p.stock_qty AS in_stock,\n"
            "    p.rating || ' ★' AS rating\n"
            "FROM products p\n"
            "JOIN categories cat ON p.category_id = cat.id\n"
            "ORDER BY cat.category_name, p.product_name;"
        ),
        "⏱️ Recent Orders & Payment Breakdown": (
            "SELECT \n"
            "    o.id AS order_id,\n"
            "    c.full_name,\n"
            "    o.order_date,\n"
            "    printf('$%.2f', o.total_amount) AS amount,\n"
            "    o.payment_method,\n"
            "    o.status\n"
            "FROM orders o\n"
            "JOIN customers c ON o.customer_id = c.id\n"
            "ORDER BY o.order_date DESC\n"
            "LIMIT 15;"
        )
    }

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.db_conn: Optional[sqlite3.Connection] = None
        self.last_result_headers: List[str] = []
        self.last_result_rows: List[List[Any]] = []
        self.table_widget: Optional[Any] = None

        self.create_header(
            title="SQL Database Studio",
            subtitle="In-memory SQLite query explorer with schema inspector, templates, live execution, and CTkTable export"
        )
        self._init_database()
        self._build_ui()

    # ----------------------------------------------------
    # In-Memory SQLite Setup & Seed Data
    # ----------------------------------------------------
    def _init_database(self):
        """Creates in-memory SQLite DB populated with rich relational schema."""
        self.db_conn = sqlite3.connect(":memory:")
        cursor = self.db_conn.cursor()

        # 1. Categories
        cursor.execute("""
            CREATE TABLE categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL UNIQUE,
                description TEXT
            );
        """)
        categories_data = [
            (1, "Electronics", "Gadgets, computing, audio and display accessories"),
            (2, "Developer Tools", "Keyboards, monitors, desks and developer gear"),
            (3, "Cloud Services", "Compute instances, managed databases, CDN credits"),
            (4, "Books & Courses", "Software engineering, DevOps and AI architecture guides"),
            (5, "Office & Workspace", "Ergonomic chairs, LED lamps and desk organizers"),
            (6, "Wearables & IoT", "Smartwatches, sensors, microcontrollers")
        ]
        cursor.executemany("INSERT INTO categories VALUES (?, ?, ?);", categories_data)

        # 2. Customers
        cursor.execute("""
            CREATE TABLE customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                country TEXT NOT NULL,
                loyalty_tier TEXT NOT NULL,
                joined_date TEXT NOT NULL
            );
        """)
        customers_data = [
            (1, "Alice Montgomery", "alice.m@techcorp.io", "United States", "Platinum", "2024-01-15"),
            (2, "David Chen", "dchen@cloudscale.net", "Canada", "Gold", "2024-02-10"),
            (3, "Elena Rostova", "elena.r@nordicdev.se", "Sweden", "Diamond", "2023-11-04"),
            (4, "Rajesh Kumar", "rajesh.k@innovate.in", "India", "Gold", "2024-03-01"),
            (5, "Sarah Jenkins", "s.jenkins@apexmedia.co.uk", "United Kingdom", "Silver", "2024-04-12"),
            (6, "Mateo Silva", "mateo@latamtech.br", "Brazil", "Bronze", "2024-05-19"),
            (7, "Yuki Tanaka", "yuki.t@tokyosystems.jp", "Japan", "Diamond", "2023-09-22"),
            (8, "Liam O'Connor", "liam@dublinhub.ie", "Ireland", "Silver", "2024-06-05"),
            (9, "Amira Al-Mansoor", "amira@emiratescloud.ae", "United Arab Emirates", "Platinum", "2023-12-18"),
            (10, "Felix Becker", "felix@berlinlabs.de", "Germany", "Gold", "2024-01-29"),
            (11, "Chloe Dubois", "chloe@parisdigital.fr", "France", "Bronze", "2024-07-02"),
            (12, "Lucas Santos", "lucas@lisboncode.pt", "Portugal", "Silver", "2024-02-24"),
            (13, "Zackary Miller", "zmiller@austinstudio.us", "United States", "Platinum", "2023-10-11"),
            (14, "Nadia Petrova", "nadia@sofiasoft.bg", "Bulgaria", "Bronze", "2024-06-28"),
            (15, "Oliver Wright", "oliver@sydneyai.com.au", "Australia", "Diamond", "2023-08-30")
        ]
        cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?);", customers_data)

        # 3. Products
        cursor.execute("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                stock_qty INTEGER NOT NULL,
                rating REAL NOT NULL,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            );
        """)
        products_data = [
            (1, "Mechanical Keyboard 75% Wireless", 2, 149.99, 45, 4.9),
            (2, "4K Ultra-Wide 34-inch Monitor", 1, 599.00, 12, 4.8),
            (3, "Noise-Canceling ANC Headphones", 1, 249.50, 28, 4.7),
            (4, "High-Memory Cloud VPS (32GB RAM)", 3, 89.00, 999, 4.9),
            (5, "Ergonomic Lumbar Office Chair", 5, 380.00, 8, 4.6),
            (6, "Architecting Distributed Systems Book", 4, 49.95, 120, 4.95),
            (7, "Smart IoT Development Kit v3", 6, 79.99, 14, 4.5),
            (8, "Low-Latency Edge CDN Bundle (10TB)", 3, 120.00, 999, 4.8),
            (9, "USB-C Dual 4K Docking Station", 1, 179.00, 32, 4.7),
            (10, "Standing Desk Dual-Motor Frame", 5, 450.00, 6, 4.85),
            (11, "Python Performance & Internals Guide", 4, 39.99, 85, 4.9),
            (12, "Wireless Vertical Ergonomic Mouse", 2, 69.90, 52, 4.6),
            (13, "Managed Postgres HA Cluster", 3, 220.00, 999, 4.95),
            (14, "Smart Environmental Sensor Bar", 6, 45.00, 11, 4.3),
            (15, "Aluminum Monitor Arm Heavy-Duty", 5, 95.00, 22, 4.7)
        ]
        cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?);", products_data)

        # 4. Orders
        cursor.execute("""
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            );
        """)
        orders_data = [
            (1001, 1, "2024-07-01", 1248.99, "Completed", "Credit Card"),
            (1002, 3, "2024-07-02", 950.00, "Completed", "Wire Transfer"),
            (1003, 7, "2024-07-03", 2180.00, "Completed", "Corporate Invoice"),
            (1004, 2, "2024-07-05", 298.99, "Completed", "PayPal"),
            (1005, 9, "2024-07-08", 1680.00, "Completed", "Credit Card"),
            (1006, 15, "2024-07-10", 3140.00, "Completed", "Corporate Invoice"),
            (1007, 4, "2024-07-12", 149.99, "Shipped", "Credit Card"),
            (1008, 10, "2024-07-14", 829.90, "Processing", "Stripe"),
            (1009, 5, "2024-07-15", 89.94, "Completed", "PayPal"),
            (1010, 13, "2024-07-17", 1420.00, "Processing", "Credit Card"),
            (1011, 6, "2024-07-19", 69.90, "Completed", "Credit Card"),
            (1012, 8, "2024-07-20", 599.00, "Pending", "Crypto"),
            (1013, 11, "2024-07-22", 119.98, "Completed", "Apple Pay"),
            (1014, 12, "2024-07-25", 450.00, "Completed", "Credit Card"),
            (1015, 3, "2024-07-28", 1850.00, "Completed", "Corporate Invoice"),
            (1016, 1, "2024-08-01", 648.99, "Completed", "Credit Card"),
            (1017, 15, "2024-08-03", 890.00, "Shipped", "Wire Transfer"),
            (1018, 7, "2024-08-05", 420.00, "Processing", "Corporate Invoice"),
            (1019, 2, "2024-08-07", 780.00, "Completed", "PayPal"),
            (1020, 14, "2024-08-10", 124.95, "Completed", "Credit Card")
        ]
        cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?);", orders_data)

        # 5. Order Items
        cursor.execute("""
            CREATE TABLE order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                item_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            );
        """)
        order_items_data = [
            (1, 1001, 2, 1, 599.00),
            (2, 1001, 1, 2, 149.99),
            (3, 1001, 5, 1, 350.01),
            (4, 1002, 10, 2, 450.00),
            (5, 1002, 14, 1, 50.00),
            (6, 1003, 13, 8, 220.00),
            (7, 1003, 8, 3, 140.00),
            (8, 1004, 1, 1, 149.99),
            (9, 1004, 12, 2, 69.90),
            (10, 1004, 11, 1, 39.20),
            (11, 1005, 2, 2, 599.00),
            (12, 1005, 9, 2, 179.00),
            (13, 1005, 15, 1, 124.00),
            (14, 1006, 13, 12, 220.00),
            (15, 1006, 4, 5, 89.00),
            (16, 1006, 8, 1, 55.00),
            (17, 1007, 1, 1, 149.99),
            (18, 1008, 2, 1, 599.00),
            (19, 1008, 12, 1, 69.90),
            (20, 1008, 6, 2, 49.95),
            (21, 1008, 11, 1, 60.10),
            (22, 1009, 6, 1, 49.95),
            (23, 1009, 11, 1, 39.99),
            (24, 1010, 5, 2, 380.00),
            (25, 1010, 10, 1, 450.00),
            (26, 1010, 15, 2, 95.00),
            (27, 1010, 14, 1, 20.00),
            (28, 1011, 12, 1, 69.90),
            (29, 1012, 2, 1, 599.00),
            (30, 1013, 6, 2, 49.95),
            (31, 1013, 14, 1, 20.08),
            (32, 1014, 10, 1, 450.00),
            (33, 1015, 13, 7, 220.00),
            (34, 1015, 4, 3, 89.00),
            (35, 1015, 8, 1, 43.00),
            (36, 1016, 2, 1, 599.00),
            (37, 1016, 6, 1, 49.99),
            (38, 1017, 5, 2, 380.00),
            (39, 1017, 15, 1, 95.00),
            (40, 1017, 14, 1, 35.00),
            (41, 1018, 13, 1, 220.00),
            (42, 1018, 4, 2, 89.00),
            (43, 1018, 8, 1, 22.00),
            (44, 1019, 10, 1, 450.00),
            (45, 1019, 1, 1, 149.99),
            (46, 1019, 9, 1, 179.00),
            (47, 1020, 6, 2, 49.95),
            (48, 1020, 14, 1, 25.05)
        ]
        cursor.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?);", order_items_data)
        self.db_conn.commit()

    def _build_ui(self):
        main_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # ==================== 1. TOP METRICS ROW ====================
        stats_row = ctk.CTkFrame(main_scroll, fg_color="transparent")
        stats_row.pack(fill="x", pady=(0, 14))
        stats_row.columnconfigure((0, 1, 2, 3), weight=1, uniform="db_kpis")

        self.card_tables = MetricCard(stats_row, title="Database Tables", value="5 Tables", subtitle="In-Memory SQLite", icon="🗄️")
        self.card_tables.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        self.card_records = MetricCard(stats_row, title="Total Records", value="116 Rows", subtitle="Pre-populated seed data", icon="📊")
        self.card_records.grid(row=0, column=1, padx=4, sticky="nsew")

        self.card_latency = MetricCard(stats_row, title="Query Latency", value="0.0 ms", subtitle="Last execution time", icon="⚡")
        self.card_latency.grid(row=0, column=2, padx=4, sticky="nsew")

        self.card_rows = MetricCard(stats_row, title="Rows Returned", value="0 Rows", subtitle="Current result set", icon="📋")
        self.card_rows.grid(row=0, column=3, padx=(6, 0), sticky="nsew")

        # ==================== 2. TWO-COLUMN WORK AREA ====================
        work_area = ctk.CTkFrame(main_scroll, fg_color="transparent")
        work_area.pack(fill="both", expand=True, pady=(0, 14))
        work_area.columnconfigure(0, weight=3, minsize=260)  # Left Schema Browser
        work_area.columnconfigure(1, weight=7)               # Right Query Studio

        # ----------------- LEFT: SCHEMA & PRESETS -----------------
        left_col = ctk.CTkFrame(work_area, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        # Schema Card
        schema_card = self.create_card(left_col)
        schema_card.pack(fill="x", pady=(0, 12))

        s_hdr = ctk.CTkFrame(schema_card, fg_color="transparent")
        s_hdr.pack(fill="x", padx=14, pady=(12, 6))

        ctk.CTkLabel(
            s_hdr,
            text="📑 Schema Browser",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        ).pack(side="left")

        refresh_schema_btn = ctk.CTkButton(
            s_hdr,
            text="🔄 Refresh",
            width=65,
            height=24,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=self._refresh_schema_tree
        )
        refresh_schema_btn.pack(side="right")

        self.schema_container = ctk.CTkFrame(schema_card, fg_color="transparent")
        self.schema_container.pack(fill="x", padx=12, pady=(0, 12))
        self._refresh_schema_tree()

        # Query Presets Card
        presets_card = self.create_card(left_col)
        presets_card.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            presets_card,
            text="💡 SQL Query Templates",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        ).pack(fill="x", padx=14, pady=(12, 6))

        self.preset_menu = ctk.CTkOptionMenu(
            presets_card,
            values=list(self.PRESET_QUERIES.keys()),
            command=self._on_preset_selected,
            height=28
        )
        self.preset_menu.pack(fill="x", padx=12, pady=(0, 10))

        # Preset Quick Action Buttons
        for q_name in list(self.PRESET_QUERIES.keys())[:3]:
            short_name = q_name.split("(")[0].strip()
            p_btn = ctk.CTkButton(
                presets_card,
                text=short_name,
                height=28,
                anchor="w",
                font=ctk.CTkFont(size=11),
                fg_color=("gray85", "gray22"),
                hover_color=("gray75", "gray30"),
                text_color=("black", "white"),
                command=lambda name=q_name: self._load_and_run_preset(name)
            )
            p_btn.pack(fill="x", padx=12, pady=(0, 6))

        # DB Maintenance Tools
        tools_card = self.create_card(left_col)
        tools_card.pack(fill="x")

        ctk.CTkLabel(
            tools_card,
            text="🛠️ Database Controls",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        ).pack(fill="x", padx=14, pady=(12, 6))

        reset_btn = ctk.CTkButton(
            tools_card,
            text="🔄 Reset Sample Database",
            height=28,
            fg_color=("#9e6a03", "#d29922"),
            hover_color=("#825600", "#bb8009"),
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._reset_database
        )
        reset_btn.pack(fill="x", padx=12, pady=(0, 8))

        dump_btn = ctk.CTkButton(
            tools_card,
            text="💾 Export Entire DB Schema (.sql)",
            height=28,
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            font=ctk.CTkFont(size=11),
            command=self._export_schema_sql
        )
        dump_btn.pack(fill="x", padx=12, pady=(0, 12))

        # ----------------- RIGHT: QUERY EDITOR & RESULTS -----------------
        right_col = ctk.CTkFrame(work_area, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # SQL Editor Card
        editor_card = self.create_card(right_col)
        editor_card.pack(fill="x", pady=(0, 12))

        ed_hdr = ctk.CTkFrame(editor_card, fg_color="transparent")
        ed_hdr.pack(fill="x", padx=16, pady=(12, 6))

        ctk.CTkLabel(
            ed_hdr,
            text="💻 SQL Query Editor",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(side="left")

        # Action Buttons in Editor Header
        self.run_btn = ctk.CTkButton(
            ed_hdr,
            text="▶ Run Query",
            width=110,
            height=28,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("#1f883d", "#238636"),
            hover_color=("#1a7f37", "#2ea043"),
            command=self.execute_sql
        )
        self.run_btn.pack(side="right", padx=(6, 0))

        format_btn = ctk.CTkButton(
            ed_hdr,
            text="✨ Format SQL",
            width=90,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=self._format_sql
        )
        format_btn.pack(side="right", padx=4)

        clear_btn = ctk.CTkButton(
            ed_hdr,
            text="Clear",
            width=60,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=lambda: self.query_box.delete("1.0", "end")
        )
        clear_btn.pack(side="right")

        # Multi-line Textbox
        self.query_box = ctk.CTkTextbox(
            editor_card,
            height=140,
            font=ctk.CTkFont(family="Courier", size=12),
            fg_color=("gray95", "gray12")
        )
        self.query_box.pack(fill="x", padx=16, pady=(0, 14))

        # Default query in editor
        default_query = self.PRESET_QUERIES["🔥 Top 10 High-Value Orders (JOIN)"]
        self.query_box.insert("1.0", default_query)

        # Status & Action Bar
        status_card = self.create_card(right_col)
        status_card.pack(fill="x", pady=(0, 12))

        st_row = ctk.CTkFrame(status_card, fg_color="transparent")
        st_row.pack(fill="x", padx=16, pady=10)

        self.status_pill = ctk.CTkLabel(
            st_row,
            text="● Ready to execute queries",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#1a7f37", "#3fb950"),
            anchor="w"
        )
        self.status_pill.pack(side="left", fill="x", expand=True)

        self.export_csv_btn = ctk.CTkButton(
            st_row,
            text="📥 Export CSV",
            width=95,
            height=26,
            font=ctk.CTkFont(size=11),
            command=self._export_csv
        )
        self.export_csv_btn.pack(side="right", padx=(6, 0))

        self.copy_json_btn = ctk.CTkButton(
            st_row,
            text="📋 Copy JSON",
            width=90,
            height=26,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=self._copy_results_json
        )
        self.copy_json_btn.pack(side="right")

        # ==================== 3. TABULAR RESULTS GRID ====================
        results_card = self.create_card(right_col)
        results_card.pack(fill="both", expand=True)

        r_hdr = ctk.CTkFrame(results_card, fg_color="transparent")
        r_hdr.pack(fill="x", padx=16, pady=(12, 6))

        self.results_title_lbl = ctk.CTkLabel(
            r_hdr,
            text="📊 Results Data Grid (0 rows)",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        self.results_title_lbl.pack(side="left")

        self.table_scroll = ctk.CTkScrollableFrame(results_card, height=300, fg_color="transparent")
        self.table_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Auto-execute initial default query
        self.execute_sql()

    # ----------------------------------------------------
    # Schema Browser Logic
    # ----------------------------------------------------
    def _refresh_schema_tree(self):
        """Discovers tables and column definitions from SQLite metadata."""
        for w in self.schema_container.winfo_children():
            w.destroy()

        if not self.db_conn:
            return

        cursor = self.db_conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
        tables = [row[0] for row in cursor.fetchall()]

        total_rows_count = 0

        for tbl in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {tbl};")
            count = cursor.fetchone()[0]
            total_rows_count += count

            # Table row button
            t_row = ctk.CTkFrame(self.schema_container, fg_color=("gray88", "gray20"), corner_radius=6)
            t_row.pack(fill="x", pady=2)

            t_btn = ctk.CTkButton(
                t_row,
                text=f"📁 {tbl} ({count} rows)",
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
                height=26,
                fg_color="transparent",
                text_color=("black", "white"),
                hover_color=("gray78", "gray28"),
                command=lambda t=tbl: self._load_table_query(t)
            )
            t_btn.pack(side="left", fill="x", expand=True, padx=4, pady=2)

            # Columns dropdown / inspect icon
            cursor.execute(f"PRAGMA table_info({tbl});")
            cols = cursor.fetchall()
            col_summary = ", ".join([f"{c[1]} ({c[2]})" for c in cols[:3]])
            if len(cols) > 3:
                col_summary += f" +{len(cols)-3} more"

            c_sub = ctk.CTkLabel(
                self.schema_container,
                text=f"   ↳ {col_summary}",
                font=ctk.CTkFont(size=10),
                text_color=("gray50", "gray60"),
                anchor="w"
            )
            c_sub.pack(fill="x", padx=6, pady=(0, 2))

        self.card_tables.update_value(f"{len(tables)} Tables")
        self.card_records.update_value(f"{total_rows_count} Rows")

    def _load_table_query(self, table_name: str):
        query = f"SELECT * FROM {table_name} LIMIT 50;"
        self.query_box.delete("1.0", "end")
        self.query_box.insert("1.0", query)
        self.execute_sql()
        self.show_toast("Table Selected", f"Loaded '{table_name}' table query", level="info", duration_ms=1800)

    # ----------------------------------------------------
    # SQL Execution Engine
    # ----------------------------------------------------
    def execute_sql(self):
        """Parses and executes the query in the editor, measuring latency."""
        sql_query = self.query_box.get("1.0", "end").strip()
        if not sql_query:
            self.show_toast("Empty Query", "Please enter a SQL statement.", level="warning")
            return

        if not self.db_conn:
            self._init_database()

        start_time = time.perf_counter()
        cursor = self.db_conn.cursor()

        try:
            # Execute statement
            cursor.execute(sql_query)
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0

            if cursor.description is not None:
                # SELECT query returned rows
                headers = [col[0] for col in cursor.description]
                rows = cursor.fetchall()
                self.last_result_headers = headers
                self.last_result_rows = rows

                self._render_results_table(headers, rows)

                self.card_latency.update_value(f"{elapsed_ms:.1f} ms")
                self.card_rows.update_value(f"{len(rows)} Rows")
                self.status_pill.configure(
                    text=f"✅ Success: {len(rows)} rows returned in {elapsed_ms:.2f} ms",
                    text_color=("#1a7f37", "#3fb950")
                )
            else:
                # INSERT / UPDATE / DELETE / DDL
                self.db_conn.commit()
                affected = cursor.rowcount
                self.last_result_headers = ["Status", "Affected Rows", "Execution Time"]
                self.last_result_rows = [["Query Executed Successfully", affected, f"{elapsed_ms:.2f} ms"]]
                self._render_results_table(self.last_result_headers, self.last_result_rows)

                self.card_latency.update_value(f"{elapsed_ms:.1f} ms")
                self.card_rows.update_value(f"{affected} Affected")
                self.status_pill.configure(
                    text=f"✅ Statement executed: {affected} rows affected ({elapsed_ms:.2f} ms)",
                    text_color=("#1a7f37", "#3fb950")
                )
                self._refresh_schema_tree()

        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            self.status_pill.configure(
                text=f"❌ Error: {str(e)}",
                text_color=("#cf222e", "#f85149")
            )
            self._render_error(str(e))
            self.show_toast("SQL Error", str(e), level="error", duration_ms=4000)

    def _render_results_table(self, headers: List[str], rows: List[Tuple[Any, ...]]):
        """Renders SQL result grid using CTkTable."""
        for w in self.table_scroll.winfo_children():
            w.destroy()

        self.results_title_lbl.configure(text=f"📊 Results Data Grid ({len(rows)} rows • {len(headers)} columns)")

        if not rows:
            lbl = ctk.CTkLabel(
                self.table_scroll,
                text="Query executed successfully. Result set is empty (0 rows).",
                font=ctk.CTkFont(size=12),
                text_color=("gray40", "gray60")
            )
            lbl.pack(pady=30)
            return

        table_data = [headers]
        for row in rows:
            table_data.append([str(val) if val is not None else "NULL" for val in row])

        if HAS_CTKTABLE:
            self.table_widget = CTkTable(
                master=self.table_scroll,
                values=table_data,
                header_color=("gray80", "gray25"),
                colors=[("gray95", "gray18"), ("gray90", "gray22")],
                hover_color=("gray85", "gray28"),
                corner_radius=8
            )
            self.table_widget.pack(fill="both", expand=True)
        else:
            # Fallback simple table
            for row_idx, r in enumerate(table_data[:100]):
                rf = ctk.CTkFrame(
                    self.table_scroll,
                    fg_color=("gray80", "gray25") if row_idx == 0 else ("gray92", "gray18"),
                    height=28
                )
                rf.pack(fill="x", pady=1)
                for col in r:
                    ctk.CTkLabel(
                        rf,
                        text=str(col),
                        width=120,
                        anchor="w",
                        font=ctk.CTkFont(weight="bold" if row_idx == 0 else "normal")
                    ).pack(side="left", padx=6)

    def _render_error(self, error_msg: str):
        for w in self.table_scroll.winfo_children():
            w.destroy()
        err_box = ctk.CTkFrame(self.table_scroll, fg_color=("#ffebe9", "#3b1718"), corner_radius=8)
        err_box.pack(fill="x", padx=12, pady=16)
        ctk.CTkLabel(
            err_box,
            text=f"⚠️ SQL Execution Failed:\n\n{error_msg}",
            font=ctk.CTkFont(family="Courier", size=12, weight="bold"),
            text_color=("#cf222e", "#ff7b72"),
            justify="left",
            anchor="w"
        ).pack(padx=16, pady=12, anchor="w")

    # ----------------------------------------------------
    # Formatting, Presets, and Export Actions
    # ----------------------------------------------------
    def _format_sql(self):
        """Simple, clean keyword formatter for the SQL editor."""
        keywords = [
            "SELECT", "FROM", "WHERE", "JOIN", "LEFT JOIN", "RIGHT JOIN", "INNER JOIN",
            "ON", "GROUP BY", "ORDER BY", "HAVING", "LIMIT", "INSERT INTO", "VALUES",
            "UPDATE", "SET", "DELETE", "CREATE TABLE", "DROP TABLE", "AS", "DISTINCT",
            "AND", "OR", "DESC", "ASC", "COUNT", "SUM", "AVG", "MIN", "MAX", "COALESCE", "PRINTF"
        ]
        sql = self.query_box.get("1.0", "end")
        import re
        for kw in sorted(keywords, key=len, reverse=True):
            pattern = re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE)
            sql = pattern.sub(kw, sql)
        self.query_box.delete("1.0", "end")
        self.query_box.insert("1.0", sql.strip() + "\n")
        self.show_toast("SQL Formatted", "SQL keywords standardized to uppercase.", level="info", duration_ms=1500)

    def _on_preset_selected(self, preset_name: str):
        if preset_name in self.PRESET_QUERIES:
            self.query_box.delete("1.0", "end")
            self.query_box.insert("1.0", self.PRESET_QUERIES[preset_name])

    def _load_and_run_preset(self, preset_name: str):
        self._on_preset_selected(preset_name)
        self.preset_menu.set(preset_name)
        self.execute_sql()

    def _reset_database(self):
        self._init_database()
        self._refresh_schema_tree()
        self.execute_sql()
        self.show_toast("Database Reset", "In-memory database re-seeded with fresh sample records.", level="success")

    def _export_csv(self):
        if not self.last_result_rows:
            self.show_toast("No Data", "Run a query first before exporting.", level="warning")
            return

        export_dir = self.config.get("default_export_dir", str(ctk.os.path.expanduser("~")))
        file_path = ctk.filedialog.asksaveasfilename(
            initialdir=export_dir,
            initialfile=f"query_result_{int(time.time())}.csv",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(self.last_result_headers)
                writer.writerows(self.last_result_rows)
            self.show_toast("CSV Exported", f"Saved {len(self.last_result_rows)} records to CSV", level="success")
        except Exception as e:
            self.show_toast("Export Failed", str(e), level="error")

    def _copy_results_json(self):
        if not self.last_result_rows or not self.last_result_headers:
            self.show_toast("No Data", "No active query results to copy.", level="warning")
            return

        data_list = []
        for r in self.last_result_rows:
            row_dict = {}
            for col_name, val in zip(self.last_result_headers, r):
                row_dict[col_name] = val
            data_list.append(row_dict)

        try:
            json_str = json.dumps(data_list, indent=2)
            self.clipboard_clear()
            self.clipboard_append(json_str)
            self.show_toast("Copied JSON", f"Copied {len(data_list)} JSON records to clipboard!", level="success")
        except Exception as e:
            self.show_toast("Copy Failed", str(e), level="error")

    def _export_schema_sql(self):
        if not self.db_conn:
            return

        export_dir = self.config.get("default_export_dir", str(ctk.os.path.expanduser("~")))
        file_path = ctk.filedialog.asksaveasfilename(
            initialdir=export_dir,
            initialfile=f"sqlite_studio_dump_{int(time.time())}.sql",
            defaultextension=".sql",
            filetypes=[("SQL Files", "*.sql"), ("All Files", "*.*")]
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                for line in self.db_conn.iterdump():
                    f.write(f"{line}\n")
            self.show_toast("Schema Exported", "Entire database dumped to .sql file!", level="success")
        except Exception as e:
            self.show_toast("Dump Failed", str(e), level="error")

    def on_unmount(self):
        super().on_unmount()
