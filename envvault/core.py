import os
import json
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

VAULT_FILE = ".envvault.json"

def get_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

def init_vault(password: str):
    if os.path.exists(VAULT_FILE):
        raise Exception("Vault already exists in this directory.")
    salt = os.urandom(16)
    vault_data = {
        "salt": base64.b64encode(salt).decode("utf-8"),
        "environments": {
            "default": {}
        },
        "current_env": "default"
    }
    _save_vault(vault_data, password)

def _load_vault_raw():
    if not os.path.exists(VAULT_FILE):
        raise Exception("No vault found. Run 'envvault init' first.")
    with open(VAULT_FILE, "r") as f:
        return json.load(f)

def _save_vault_raw(data):
    with open(VAULT_FILE, "w") as f:
        json.dump(data, f, indent=4)

def _save_vault(vault_data, password):
    salt = base64.b64decode(vault_data["salt"])
    key = get_key(password, salt)
    f = Fernet(key)
    
    envs_json = json.dumps(vault_data["environments"]).encode("utf-8")
    encrypted_envs = f.encrypt(envs_json).decode("utf-8")
    
    wrapper = {
        "salt": vault_data["salt"],
        "current_env": vault_data["current_env"],
        "data": encrypted_envs
    }
    _save_vault_raw(wrapper)

def get_vault(password: str):
    wrapper = _load_vault_raw()
    if "data" not in wrapper:
        return wrapper
        
    salt = base64.b64decode(wrapper["salt"])
    key = get_key(password, salt)
    f = Fernet(key)
    
    try:
        decrypted_envs_json = f.decrypt(wrapper["data"].encode("utf-8"))
        envs = json.loads(decrypted_envs_json)
    except Exception:
        raise Exception("Invalid password or corrupt vault.")
        
    return {
        "salt": wrapper["salt"],
        "current_env": wrapper["current_env"],
        "environments": envs
    }

def set_var(password, key, value):
    vault = get_vault(password)
    env = vault["current_env"]
    if env not in vault["environments"]:
        vault["environments"][env] = {}
    vault["environments"][env][key] = value
    _save_vault(vault, password)

def get_var(password, key):
    vault = get_vault(password)
    env = vault["current_env"]
    return vault["environments"].get(env, {}).get(key)

def delete_var(password, key):
    vault = get_vault(password)
    env = vault["current_env"]
    if key in vault["environments"].get(env, {}):
        del vault["environments"][env][key]
        _save_vault(vault, password)

def list_vars(password):
    vault = get_vault(password)
    env = vault["current_env"]
    return vault["environments"].get(env, {})

def use_env(password, env_name):
    vault = get_vault(password)
    vault["current_env"] = env_name
    if env_name not in vault["environments"]:
        vault["environments"][env_name] = {}
    _save_vault(vault, password)

def export_env(password):
    vault = get_vault(password)
    env = vault["current_env"]
    vars_dict = vault["environments"].get(env, {})
    lines = []
    for k, v in vars_dict.items():
        lines.append(f"{k}={v}")
    return "\n".join(lines)

def import_env(password, env_content):
    vault = get_vault(password)
    env = vault["current_env"]
    if env not in vault["environments"]:
        vault["environments"][env] = {}
    for line in env_content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            vault["environments"][env][k.strip()] = v.strip()
    _save_vault(vault, password)
    
def diff_envs(password, env1, env2):
    vault = get_vault(password)
    envs = vault["environments"]
    dict1 = envs.get(env1, {})
    dict2 = envs.get(env2, {})
    
    all_keys = set(dict1.keys()).union(set(dict2.keys()))
    diffs = {}
    for k in all_keys:
        v1 = dict1.get(k)
        v2 = dict2.get(k)
        if v1 != v2:
            diffs[k] = {"env1": v1, "env2": v2}
    return diffs

def share_vault(password, output_file):
    wrapper = _load_vault_raw()
    with open(output_file, "w") as f:
        json.dump(wrapper, f, indent=4)
