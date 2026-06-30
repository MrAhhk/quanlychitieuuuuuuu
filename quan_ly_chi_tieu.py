import os, json, uuid
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

DATA_FILE = "chi_tieu.json"
app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

# ── Dữ liệu ──────────────────────────────────────────────

def gen_id():
    return str(uuid.uuid4())[:12]

def load():
    if not os.path.exists(DATA_FILE):
        sample_expenses = [
            {"id": gen_id(), "date": "15/05/2026", "description": "Mua giáo trình Python nâng cao", "amount": 135000, "category": "Học tập"},
            {"id": gen_id(), "date": "20/05/2026", "description": "Ăn buffet lẩu cùng gia đình",    "amount": 450000, "category": "Ăn uống"},
            {"id": gen_id(), "date": "25/05/2026", "description": "Mua vé xem phim rạp",            "amount": 90000,  "category": "Giải trí"},
            {"id": gen_id(), "date": "26/05/2026", "description": "Đổ xăng xe máy",                 "amount": 60000,  "category": "Đi lại"},
            {"id": gen_id(), "date": "27/05/2026", "description": "Mua vitamin C và thuốc bổ",       "amount": 220000, "category": "Sức khỏe"},
            {"id": gen_id(), "date": "27/05/2026", "description": "Đi ăn sáng phở bò",              "amount": 45000,  "category": "Ăn uống"},
        ]
        sample_incomes = [
            {"id": gen_id(), "date": "05/06/2026", "description": "Lương tháng 5", "amount": 18000000, "category": "Lương", "type": "active"},
            {"id": gen_id(), "date": "15/06/2026", "description": "Thuê phòng homestay", "amount": 4500000, "category": "Cho thuê", "type": "passive"}
        ]
        sample_assets = [
            {"id": gen_id(), "date": "01/01/2026", "description": "Căn hộ chung cư cho thuê", "amount": 1800000000, "category": "Bất động sản", "passive_income": 4500000},
            {"id": gen_id(), "date": "15/03/2026", "description": "Sổ tiết kiệm ngân hàng", "amount": 200000000, "category": "Tiết kiệm", "passive_income": 1000000}
        ]
        sample_liabilities = [
            {"id": gen_id(), "date": "10/04/2026", "description": "Vay trả góp mua laptop", "amount": 15000000, "category": "Nợ tiêu dùng", "expense_generated": 1500000},
            {"id": gen_id(), "date": "01/05/2026", "description": "Dư nợ thẻ tín dụng", "amount": 8000000, "category": "Thẻ tín dụng", "expense_generated": 400000}
        ]
        sample = {
            "expenses": sample_expenses,
            "incomes": sample_incomes,
            "assets": sample_assets,
            "liabilities": sample_liabilities
        }
        save(sample)
        return sample
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Di trú dữ liệu cũ dạng list
        if isinstance(data, list):
            data = {
                "expenses": data,
                "incomes": [],
                "assets": [],
                "liabilities": []
            }
            save(data)

        if "expenses" not in data:
            data["expenses"] = []
        if "incomes" not in data:
            data["incomes"] = []
        if "assets" not in data:
            data["assets"] = []
        if "liabilities" not in data:
            data["liabilities"] = []

        # Thêm id cho bản ghi cũ nếu thiếu
        updated = False
        for item in data["expenses"]:
            if "id" not in item:
                item["id"] = gen_id()
                updated = True
        for item in data["incomes"]:
            if "id" not in item:
                item["id"] = gen_id()
                updated = True
        for item in data["assets"]:
            if "id" not in item:
                item["id"] = gen_id()
                updated = True
        for item in data["liabilities"]:
            if "id" not in item:
                item["id"] = gen_id()
                updated = True
        if updated:
            save(data)
        return data
    except Exception:
        return {"expenses": [], "incomes": [], "assets": [], "liabilities": []}

def save(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ── Routes ────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/api/financials", methods=["GET"])
def get_financials():
    return jsonify(load())

@app.route("/api/expenses", methods=["GET"])
def get_expenses():
    return jsonify(load().get("expenses", []))

@app.route("/api/expenses", methods=["POST"])
def add_expense():
    body = request.get_json() or {}
    date        = body.get("date", "").strip()
    description = body.get("description", "").strip()
    category    = body.get("category", "Khác").strip()
    try:
        amount = int(body.get("amount", 0))
        assert amount > 0
    except Exception:
        return jsonify({"error": "Số tiền không hợp lệ"}), 400
    if not date:
        return jsonify({"error": "Thiếu ngày"}), 400
    if not description:
        return jsonify({"error": "Thiếu nội dung"}), 400

    item = {"id": gen_id(), "date": date, "description": description, "amount": amount, "category": category}
    data = load()
    data["expenses"].append(item)
    save(data)
    return jsonify(item), 201

@app.route("/api/expenses/<eid>", methods=["DELETE"])
def delete_expense(eid):
    data = load()
    expenses = data.get("expenses", [])
    new_expenses = [x for x in expenses if x.get("id") != eid]
    if len(new_expenses) == len(expenses):
        return jsonify({"error": "Không tìm thấy"}), 404
    data["expenses"] = new_expenses
    save(data)
    return jsonify({"ok": True})

@app.route("/api/incomes", methods=["GET"])
def get_incomes():
    return jsonify(load().get("incomes", []))

@app.route("/api/incomes", methods=["POST"])
def add_income():
    body = request.get_json() or {}
    date        = body.get("date", "").strip()
    description = body.get("description", "").strip()
    category    = body.get("category", "Khác").strip()
    income_type = body.get("type", "active").strip() # active or passive
    try:
        amount = int(body.get("amount", 0))
        assert amount > 0
    except Exception:
        return jsonify({"error": "Số tiền không hợp lệ"}), 400
    if not date:
        return jsonify({"error": "Thiếu ngày"}), 400
    if not description:
        return jsonify({"error": "Thiếu nội dung"}), 400

    item = {
        "id": gen_id(),
        "date": date,
        "description": description,
        "amount": amount,
        "category": category,
        "type": income_type
    }
    data = load()
    data["incomes"].append(item)
    save(data)
    return jsonify(item), 201

@app.route("/api/incomes/<iid>", methods=["DELETE"])
def delete_income(iid):
    data = load()
    incomes = data.get("incomes", [])
    new_incomes = [x for x in incomes if x.get("id") != iid]
    if len(new_incomes) == len(incomes):
        return jsonify({"error": "Không tìm thấy"}), 404
    data["incomes"] = new_incomes
    save(data)
    return jsonify({"ok": True})

@app.route("/api/assets", methods=["GET"])
def get_assets():
    return jsonify(load().get("assets", []))

@app.route("/api/assets", methods=["POST"])
def add_asset():
    body = request.get_json() or {}
    date           = body.get("date", "").strip()
    description    = body.get("description", "").strip()
    category       = body.get("category", "Khác").strip()
    try:
        amount = int(body.get("amount", 0))
        assert amount > 0
    except Exception:
        return jsonify({"error": "Giá trị tài sản không hợp lệ"}), 400
    try:
        passive_income = int(body.get("passive_income", 0))
        assert passive_income >= 0
    except Exception:
        return jsonify({"error": "Thu nhập bị động không hợp lệ"}), 400
    if not date:
        return jsonify({"error": "Thiếu ngày"}), 400
    if not description:
        return jsonify({"error": "Thiếu nội dung"}), 400

    item = {
        "id": gen_id(),
        "date": date,
        "description": description,
        "amount": amount,
        "category": category,
        "passive_income": passive_income
    }
    data = load()
    data["assets"].append(item)
    save(data)
    return jsonify(item), 201

@app.route("/api/assets/<aid>", methods=["DELETE"])
def delete_asset(aid):
    data = load()
    assets = data.get("assets", [])
    new_assets = [x for x in assets if x.get("id") != aid]
    if len(new_assets) == len(assets):
        return jsonify({"error": "Không tìm thấy"}), 404
    data["assets"] = new_assets
    save(data)
    return jsonify({"ok": True})

@app.route("/api/liabilities", methods=["GET"])
def get_liabilities():
    return jsonify(load().get("liabilities", []))

@app.route("/api/liabilities", methods=["POST"])
def add_liability():
    body = request.get_json() or {}
    date              = body.get("date", "").strip()
    description       = body.get("description", "").strip()
    category          = body.get("category", "Khác").strip()
    try:
        amount = int(body.get("amount", 0))
        assert amount > 0
    except Exception:
        return jsonify({"error": "Giá trị tiêu sản không hợp lệ"}), 400
    try:
        expense_generated = int(body.get("expense_generated", 0))
        assert expense_generated >= 0
    except Exception:
        return jsonify({"error": "Chi phí phát sinh không hợp lệ"}), 400
    if not date:
        return jsonify({"error": "Thiếu ngày"}), 400
    if not description:
        return jsonify({"error": "Thiếu nội dung"}), 400

    item = {
        "id": gen_id(),
        "date": date,
        "description": description,
        "amount": amount,
        "category": category,
        "expense_generated": expense_generated
    }
    data = load()
    data["liabilities"].append(item)
    save(data)
    return jsonify(item), 201

@app.route("/api/liabilities/<lid>", methods=["DELETE"])
def delete_liability(lid):
    data = load()
    liabilities = data.get("liabilities", [])
    new_liabilities = [x for x in liabilities if x.get("id") != lid]
    if len(new_liabilities) == len(liabilities):
        return jsonify({"error": "Không tìm thấy"}), 404
    data["liabilities"] = new_liabilities
    save(data)
    return jsonify({"ok": True})

# ── Chạy ─────────────────────────────────────────────────

if __name__ == "__main__":
    print("Server: http://localhost:5001")
    app.run(debug=True, port=5001)

