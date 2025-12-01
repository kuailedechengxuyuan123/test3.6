from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route("/checkout", methods=["POST"])
def checkout():
    # 补充：处理请求体为空的情况（原代码未覆盖）
    if not request.is_json:
        return jsonify({"error": "request must be JSON"}), 400

    data = request.get_json()
    items = data.get("items", [])

    if not items:
        return jsonify({"error": "empty cart"}), 400

    # 计算总价（保持原逻辑）
    total = sum(i["price"] * i["quantity"] for i in items)
    return jsonify({"total": total, "status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)  # 绑定所有地址，支持 CI 环境访问