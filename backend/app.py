
import os
import sqlite3
import hashlib
import subprocess

from datetime import datetime, timezone
from flask import Flask, request, redirect, url_for, render_template_string
from werkzeug.utils import secure_filename


app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
DATABASE = os.path.join(BASE_DIR, "evidence.db")

# Node.js script location
BLOCKCHAIN_SCRIPT = os.path.abspath(
    os.path.join(BASE_DIR, "..", "blockchain", "register_evidence.mjs")
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------- DATABASE ----------------

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            upload_time TEXT NOT NULL,
            blockchain_tx TEXT
        )
    """)

    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(evidence)"
        ).fetchall()
    ]

    if "blockchain_tx" not in columns:
        connection.execute(
            "ALTER TABLE evidence ADD COLUMN blockchain_tx TEXT"
        )
    connection.execute("""
    CREATE TABLE IF NOT EXISTS custody (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        evidence_id INTEGER NOT NULL,
        handler TEXT NOT NULL,
        action TEXT NOT NULL,
        remarks TEXT,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (evidence_id) REFERENCES evidence(id)
    )
""")

    connection.commit()
    connection.close()


initialize_database()


# ---------------- SHA-256 ----------------

def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# ---------------- BLOCKCHAIN ----------------

def register_on_blockchain(evidence_id, file_hash):
    result = subprocess.run(
        [
            "node",
            BLOCKCHAIN_SCRIPT,
            str(evidence_id),
            file_hash
        ],
        capture_output=True,
        text=True,
        cwd=os.path.dirname(BLOCKCHAIN_SCRIPT)
    )

    if result.returncode != 0:
        raise Exception(result.stderr.strip() or "Blockchain registration failed")

    tx_hash = result.stdout.strip()

    if not tx_hash.startswith("0x"):
        raise Exception("Invalid transaction hash returned by Node.js")

    return tx_hash


def get_blockchain_hash(evidence_id):
    result = subprocess.run(
        [
            "node",
            os.path.join(
                os.path.dirname(BLOCKCHAIN_SCRIPT),
                "verify_evidence.mjs"
            ),
            str(evidence_id)
        ],
        capture_output=True,
        text=True,
        cwd=os.path.dirname(BLOCKCHAIN_SCRIPT)
    )

    if result.returncode != 0:
        raise Exception(result.stderr.strip() or "Blockchain verification failed")

    return result.stdout.strip()


# ---------------- HTML DASHBOARD ----------------


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Cyber Evidence Ledger</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #0b1220;
            color: #e5e7eb;
        }

        header {
            background: #111c30;
            padding: 22px 40px;
            border-bottom: 1px solid #26364f;
        }

        header h1 {
            margin: 0;
            color: #60a5fa;
            font-size: 26px;
        }

        header p {
            color: #94a3b8;
            margin-bottom: 0;
        }

        .container {
            max-width: 1100px;
            margin: 35px auto;
            padding: 0 20px;
        }

        .hero {
            background: linear-gradient(135deg, #172b4d, #10233a);
            border: 1px solid #29466b;
            padding: 28px;
            border-radius: 14px;
            margin-bottom: 25px;
        }

        .hero h2 {
            color: #93c5fd;
            margin-top: 0;
        }

        .hero p {
            color: #cbd5e1;
        }

        .upload-box {
            background: #111c30;
            border: 1px solid #26364f;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 30px;
        }

        input[type=file] {
            margin: 15px 0;
            color: #cbd5e1;
            max-width: 100%;
        }

        button {
            background: #2563eb;
            color: white;
            border: none;
            padding: 11px 20px;
            border-radius: 7px;
            cursor: pointer;
            font-weight: bold;
        }

        button:hover {
            background: #1d4ed8;
        }

        .section-title {
            color: #93c5fd;
            margin-bottom: 18px;
        }

        .evidence {
            background: #111c30;
            border: 1px solid #26364f;
            padding: 22px;
            border-radius: 12px;
            margin-bottom: 18px;
            overflow-wrap: anywhere;
        }

        .evidence h3 {
            color: #60a5fa;
            margin-top: 0;
        }

        .hash {
            color: #4ade80;
            font-size: 13px;
            overflow-wrap: anywhere;
        }

        .tx {
            color: #c4b5fd;
            font-size: 13px;
            overflow-wrap: anywhere;
        }

        .label {
            color: #94a3b8;
            font-size: 13px;
        }

        .actions {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            margin-top: 18px;
        }

        a {
            color: #60a5fa;
            text-decoration: none;
            font-weight: bold;
        }

        a:hover {
            text-decoration: underline;
        }

        .empty {
            color: #94a3b8;
            padding: 20px;
            background: #111c30;
            border-radius: 10px;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #64748b;
            border-top: 1px solid #26364f;
            margin-top: 45px;
        }

    </style>
</head>

<body>

<header>
    <h1>🔐 Cyber Evidence Ledger</h1>
    <p>Blockchain-Based Cyber Incident Evidence Integrity System</p>
</header>

<div class="container">

    <div class="hero">
        <h2>Digital Evidence Management</h2>
        <p>
            Securely upload digital evidence, generate SHA-256
            fingerprints, register evidence hashes on the blockchain,
            and track evidence custody records.
        </p>
    </div>

    <div class="upload-box">
        <h2>Upload New Evidence</h2>

        <form action="/upload" method="POST"
              enctype="multipart/form-data">

            <input type="file" name="evidence" required>

            <br>

            <button type="submit">
                + Upload Evidence
            </button>

        </form>
    </div>

    <h2 class="section-title">Registered Evidence</h2>

    {% for item in evidence %}

    <div class="evidence">

        <h3>Evidence #{{ item.id }}</h3>

        <p>
            <span class="label">Filename</span><br>
            {{ item.filename }}
        </p>

        <p>
            <span class="label">SHA-256 Fingerprint</span>
        </p>

        <p class="hash">{{ item.file_hash }}</p>

        <p>
            <span class="label">Upload Timestamp</span><br>
            {{ item.upload_time }}
        </p>

        <p>
            <span class="label">Blockchain Transaction</span>
        </p>

        <p class="tx">
            {{ item.blockchain_tx or "Not registered" }}
        </p>

        <div class="actions">

            <a href="/verify/{{ item.id }}">
                Verify Integrity →
            </a>

            <a href="/custody/{{ item.id }}">
                Chain of Custody →
            </a>

        </div>

    </div>

    {% else %}

        <div class="empty">
            No evidence uploaded yet. Upload your first evidence file.
        </div>

    {% endfor %}

</div>

<footer>
    Cyber Evidence Ledger | Academic Minor Project | 2026
</footer>

</body>
</html>
"""



# ---------------- HOME ----------------

@app.route("/")
def home():

    connection = get_db_connection()

    evidence = connection.execute(
        "SELECT * FROM evidence ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return render_template_string(HTML, evidence=evidence)


# ---------------- UPLOAD EVIDENCE ----------------

@app.route("/upload", methods=["POST"])
def upload_evidence():

    uploaded_file = request.files.get("evidence")

    if not uploaded_file or not uploaded_file.filename:
        return "Please select a file.", 400

    filename = secure_filename(uploaded_file.filename)

    if not filename:
        return "Invalid filename.", 400

    upload_time = datetime.now(timezone.utc).isoformat()

    connection = get_db_connection()

    try:
        # Insert temporary record to obtain a unique evidence ID
        cursor = connection.execute(
            """
            INSERT INTO evidence
            (filename, file_hash, upload_time)
            VALUES (?, ?, ?)
            """,
            (filename, "PENDING", upload_time)
        )

        evidence_id = cursor.lastrowid

        # Use evidence ID in stored filename to avoid overwriting
        stored_filename = f"{evidence_id}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, stored_filename)

        uploaded_file.save(file_path)

        file_hash = calculate_sha256(file_path)

        # Register SHA-256 hash on blockchain
        tx_hash = register_on_blockchain(
            evidence_id,
            file_hash
        )

        # Update SQLite record after blockchain confirmation
        connection.execute(
            """
            UPDATE evidence
            SET filename = ?, file_hash = ?, blockchain_tx = ?
            WHERE id = ?
            """,
            (stored_filename, file_hash, tx_hash, evidence_id)
        )

        connection.commit()

    except Exception as error:
        connection.rollback()
        return f"Evidence registration failed: {error}", 500

    finally:
        connection.close()

    return redirect(url_for("home"))


# ---------------- VERIFY EVIDENCE ----------------

@app.route("/verify/<int:evidence_id>")
def verify_evidence(evidence_id):

    connection = get_db_connection()

    evidence = connection.execute(
        "SELECT * FROM evidence WHERE id = ?",
        (evidence_id,)
    ).fetchone()

    connection.close()

    if evidence is None:
        return "Evidence not found.", 404

    if not evidence["blockchain_tx"]:
        return "This evidence has not been registered on the blockchain.", 400

    file_path = os.path.join(
        UPLOAD_FOLDER,
        evidence["filename"]
    )

    if not os.path.exists(file_path):
        return """
        <h1 style='color:red'>EVIDENCE FILE MISSING!</h1>
        <a href='/'>Back to Dashboard</a>
        """

    try:
        current_hash = calculate_sha256(file_path)

        blockchain_hash = get_blockchain_hash(evidence_id)

        if current_hash == blockchain_hash:
            return """
            <h1 style='color:green'>INTEGRITY VERIFIED</h1>
            <p>The file matches the SHA-256 hash recorded on the blockchain.</p>
            <a href='/'>Back to Dashboard</a>
            """

        return """
        <h1 style='color:red'>TAMPERING DETECTED!</h1>
        <p>The file does not match the blockchain-recorded hash.</p>
        <a href='/'>Back to Dashboard</a>
        """

    except Exception as error:
        return f"Verification failed: {error}", 500


@app.route("/custody/<int:evidence_id>", methods=["GET", "POST"])
def custody_history(evidence_id):

    connection = get_db_connection()

    evidence = connection.execute(
        "SELECT * FROM evidence WHERE id = ?",
        (evidence_id,)
    ).fetchone()

    if evidence is None:
        connection.close()
        return "Evidence not found", 404

    if request.method == "POST":

        handler = request.form.get("handler", "").strip()
        action = request.form.get("action", "").strip()
        remarks = request.form.get("remarks", "").strip()

        if not handler or not action:
            connection.close()
            return "Handler and action are required.", 400

        timestamp = datetime.now(timezone.utc).isoformat()

        connection.execute("""
            INSERT INTO custody
            (evidence_id, handler, action, remarks, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (evidence_id, handler, action, remarks, timestamp))

        connection.commit()

    history = connection.execute("""
        SELECT * FROM custody
        WHERE evidence_id = ?
        ORDER BY id DESC
    """, (evidence_id,)).fetchall()

    connection.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Chain of Custody</title>
        <style>
            body {
                font-family: Arial;
                background: #f1f4f9;
                padding: 30px;
            }
            .container {
                max-width: 750px;
                margin: auto;
                background: white;
                padding: 25px;
                border-radius: 10px;
            }
            input, select, textarea {
                width: 100%;
                padding: 10px;
                margin: 8px 0;
                box-sizing: border-box;
            }
            button {
                background: #183153;
                color: white;
                padding: 10px 20px;
                border: none;
                cursor: pointer;
            }
            .record {
                border: 1px solid #ddd;
                padding: 15px;
                margin-top: 12px;
                border-radius: 8px;
            }
        </style>
    </head>
    <body>
    <div class="container">

        <h1>Chain of Custody</h1>

        <h3>Evidence: {{ evidence.filename }}</h3>
        <p>Evidence ID: {{ evidence.id }}</p>

        <h2>Add Custody Record</h2>

        <form method="POST">

            <label>Handler Name</label>
            <input type="text" name="handler"
                   placeholder="Enter handler name" required>

            <label>Action</label>
            <select name="action" required>
                <option value="">Select action</option>
                <option value="Evidence Collected">Evidence Collected</option>
                <option value="Evidence Transferred">Evidence Transferred</option>
                <option value="Evidence Examined">Evidence Examined</option>
                <option value="Evidence Stored">Evidence Stored</option>
                <option value="Evidence Accessed">Evidence Accessed</option>
            </select>

            <label>Remarks</label>
            <textarea name="remarks"
                      placeholder="Enter additional details"></textarea>

            <button type="submit">Add Custody Record</button>

        </form>

        <h2>Custody History</h2>

        {% for record in history %}
        <div class="record">
            <strong>Handler:</strong> {{ record.handler }}<br>
            <strong>Action:</strong> {{ record.action }}<br>
            <strong>Remarks:</strong> {{ record.remarks or "None" }}<br>
            <strong>Timestamp:</strong> {{ record.timestamp }}
        </div>
        {% else %}
            <p>No custody records yet.</p>
        {% endfor %}

        <br>
        <a href="/">Back to Dashboard</a>

    </div>
    </body>
    </html>
    """, evidence=evidence, history=history)


@app.route("/test-tamper/<int:evidence_id>", methods=["POST"])
def test_tamper(evidence_id):
    # Test-only route. Disabled unless explicitly enabled.
    if os.environ.get("ENABLE_TAMPER_TEST") != "true":
        return "Tamper testing is disabled.", 403

    connection = get_db_connection()
    evidence = connection.execute(
        "SELECT * FROM evidence WHERE id = ?",
        (evidence_id,)
    ).fetchone()
    connection.close()

    if evidence is None:
        return "Evidence not found.", 404

    file_path = os.path.join(UPLOAD_FOLDER, evidence["filename"])

    if not os.path.isfile(file_path):
        return "Evidence file not found.", 404

    with open(file_path, "ab") as file:
        file.write(b"\nTEST MODIFICATION")

    return "Test modification applied. Now verify this evidence."


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)
