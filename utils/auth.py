import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import os

CONFIG_FILE = "config.yaml" 

def load_config():
    with open(CONFIG_FILE, "r") as f:
        return yaml.load(f, Loader=SafeLoader)

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        yaml.dump(config, f, default_flow_style=False)

def get_authenticator():
    config = load_config()
    authenticator = stauth.Authenticate(
        config["credentials"],
        config["cookie"]["name"],
        config["cookie"]["key"],
        config["cookie"]["expiry_days"]
    )
    return authenticator, config

def register_user(username, name, email, password):
    config = load_config()

    if username in config["credentials"]["usernames"]:
        return False, "Username already exsists."
    
    hashed_pw = stauth.Hasher.hash(password)

    config["credentials"]["usernames"][username] = {
        "name": name,
        "email": email,
        "password": hashed_pw
    }

    save_config(config)
    return True, "Account created! Please Log in."
