from flask import Flask, request, jsonify
import os, json

from enclave import SecureEnclave
from feature_extractor import extract_features
from ipfs_client import upload_to_ipfs
from blockchain import log_verification

app = Flask(__name__)
enclave = SecureEnclave()

DB_FILE = "verifier_db.json"

def load_db():
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)

@app.route("/verify", methods=["POST"])
def verify():
    file = request.files["video"]
    path = f"./uploads/{file.filename}"
    file.save(path)

    # Step 1: Extract features
    features = extract_features(path)

    # Step 2: TEE processing
    analysis = enclave.process(features)

    # Step 3: Hash
    with open(path, "rb") as f:
        data_bytes = f.read()

    data_hash = enclave.hash_data(data_bytes)

    # Step 4: IPFS
    ipfs_hash = upload_to_ipfs(path)

    # Step 5: Blockchain
    tx_hash, payload = log_verification(
        data_hash,
        analysis["result"],
        ipfs_hash
    )

    # Step 6: Save locally for verification
    db = load_db()
    db[data_hash] = {
        "result": analysis,
        "ipfs": ipfs_hash,
        "tx": tx_hash
    }
    save_db(db)

    return jsonify({
        "analysis": analysis,
        "hash": data_hash,
        "ipfs": ipfs_hash,
        "tx": tx_hash
    })


# 🔍 NEW: VERIFY LATER FEATURE
@app.route("/verify/<data_hash>", methods=["GET"])
def verify_later(data_hash):
    db = load_db()

    if data_hash in db:
        return jsonify({
            "status": "FOUND",
            "data": db[data_hash]
        })
    else:
        return jsonify({"status": "NOT FOUND"}), 404


if __name__ == "__main__":
    os.makedirs("uploads", exist_ok=True)
    app.run(debug=True)