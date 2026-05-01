from web3 import Web3
import json
import time

INFURA_URL = "https://polygon-mumbai.infura.io/v3/"
PRIVATE_KEY = "PRIVATE_KEY"
ACCOUNT = "ADDRESS"

w3 = Web3(Web3.HTTPProvider(INFURA_URL))

def log_verification(data_hash, result, ipfs_hash):
    payload = {
        "hash": data_hash,
        "result": result,
        "ipfs": ipfs_hash,
        "time": int(time.time())
    }

    tx = {
        'to': ACCOUNT,
        'value': 0,
        'gas': 200000,
        'gasPrice': w3.to_wei('30', 'gwei'),
        'nonce': w3.eth.get_transaction_count(ACCOUNT),
        'data': json.dumps(payload).encode()
    }

    signed = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)

    return tx_hash.hex(), payload