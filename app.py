from flask import Flask, jsonify, request
import json
from datetime import datetime, timezone


def load_json(path, root_key):
    try:
        with open(path, "r") as file:
            data = json.load(file)
    except FileNotFoundError:
        print(f"{path} not found, creating empty structure.")
        data = {}
    except json.JSONDecodeError as e:
        raise ValueError(f"{path} contains invalid JSON: {e}")

    if not isinstance(data, dict):
        raise ValueError(f"{path} must be a JSON object")

    if root_key not in data:
        data[root_key] = []

    value = data[root_key]

    if not isinstance(value, list):
        raise ValueError(f"{root_key} must be a list")

    return data[root_key]


products = load_json("products.json", "products")
history = load_json("stock-history.json", "history")


def save_file(fileName, data):
    with open(fileName, "w") as file:
        json.dump(data, file, indent=2)


app = Flask(__name__)


@app.route("/products", methods=["GET"])
def get_products():
    return {"success": True, "data": products}, 200


@app.route("/products/<int:id>", methods=["GET"])
def get_product_by_id(id):
    for product in products:
        if product["id"] == id:
            return {"success": True, "data": product}, 200
    return {"success": False, "error": "Item not found"}, 404


@app.route("/products/<int:id>", methods=["DELETE"])
def delete_product(id):
    for i, product in enumerate(products):
        if product["id"] == id:
            products.pop(i)
            save_file("products.json", {"products": products})
            return {"success": True, "message": "product deleted"}, 200
    return {"success": False, "error": "Product not found"}, 404


@app.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True)
    if data is None:
        return {"success": False, "error": "Valid JSON object is required"}, 400
    if not isinstance(data, dict):
        return {"success": False, "error": "Data should be a JSON object"}, 400

    name = data.get("name")
    stock = data.get("stock")

    if not name or stock is None:
        return {"success": False, "error": "name and stock is required"}, 400

    if not isinstance(name, str):
        return {"success": False, "error": "name should be a string"}, 400

    if name.strip() == "":
        return {"success": False, "error": "name should not be empty"}, 400

    clean_name = name.strip()
    normalised_name = clean_name.lower()

    if not isinstance(stock, int) or isinstance(stock, bool):
        return {"success": False, "error": "stock should be an integer"}, 400

    if stock < 0:
        return {
            "success": False,
            "error": "stock must be greater than or equal to 0",
        }, 400

    for product in products:
        if product["name"].lower().strip() == normalised_name:
            return {"success": False, "error": "product already exists"}, 400

    new_id = products[-1]["id"] + 1 if products else 1

    product = {
        "id": new_id,
        "name": clean_name,
        "stock": stock,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    products.insert(0, product)
    save_file("products.json", {"products": products})
    return {"success": True, "data": product}, 201


@app.route("/products/<int:id>", methods=["PATCH"])
def update_stock(id):
    product = None
    for p in products:
        if p["id"] == id:
            product = p
            break

    if product is None:
        return {"success": False, "error": "Product not found"}, 404

    data = request.get_json(silent=True)

    if data is None:
        return {"success": False, "error": "Valid JSON object is required"}, 400

    if not isinstance(data, dict):
        return {"success": False, "error": "Data should be a JSON object"}, 400

    if not "change" in data:
        return {"success": False, "error": "Change is required"}, 400

    if not "reason" in data:
        return {"success": False, "error": "Reason is required"}, 400

    change = data["change"]
    previous_stock = product["stock"]
    reason = data["reason"]

    if not isinstance(change, int) or isinstance(change, bool):
        return {"success": False, "error": "Change should be an integer"}, 400

    if change == 0:
        return {"success": False, "error": "Change should not be 0"}, 400

    if not isinstance(reason, str):
        return {"success": False, "error": "Reason should be a string"}, 400
    
    if reason.strip() == "":
        return {"success": False, "error": "Reason should not be empty"}, 400

    if product["stock"] + change < 0:
        return {"success": False, "error": "Stock can't go below 0"}, 400
    else:
        product["stock"] += change
        save_file("products.json", {"products": products})
        i = history[-1]["id"] + 1 if history else 1
        log = {
            "id": i,
            "product_id": product["id"],
            "previous_stock": previous_stock,
            "change": change,
            "current_stock": product["stock"],
            "reason": reason,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        history.insert(0, log)
        save_file("stock-history.json", {"history": history})
        return {"success": True, "data": product}, 200
    
@app.route("/stock-history", methods = ["GET"])
def get_history():
    if history:
        return {"success": True, "data": history}, 200
    return {"success": True, "data": []}, 200

@app.route("/stock-history/<int: product_id>")
def det_history_by_id(product_id):
    logs = [log for log in history if log["product_id"] == product_id]
    if logs:
        return {"success": True, "data": logs}, 200
    return {"success": False, "error": "History not found"}, 404

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port="5000")
