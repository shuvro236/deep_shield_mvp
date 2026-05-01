import ipfshttpclient

client = ipfshttpclient.connect()

def upload_to_ipfs(file_path):
    res = client.add(file_path)
    return res['Hash']
