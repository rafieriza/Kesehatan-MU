import csv
import io
import os
import mysql.connector
from dotenv import load_dotenv
from flask import Flask, Response

load_dotenv()

app = Flask(__name__)


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 26070)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        connect_timeout=5,
    )


@app.route("/export-csv")
def export_csv():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id, title, summary, source, url, image_url, published_at, created_at
            FROM artikel_kesehatan
            ORDER BY id ASC
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        output = io.StringIO()
        if rows:
            writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

        csv_content = "\ufeff" + output.getvalue()
        return Response(
            csv_content,
            mimetype="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": "attachment; filename=dataset_kesehatan_mu.csv"
            },
        )
    except Exception as e:
        return f"GAGAL export CSV: {str(e)}", 500
