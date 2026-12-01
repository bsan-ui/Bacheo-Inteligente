import hashlib
import hmac
import os
import streamlit as st


def _obtener_config_auth() -> dict:
    cfg = {}
    try:
        if "auth" in st.secrets:
            cfg = dict(st.secrets["auth"])
    except Exception:
        cfg = {}

    usuario = str(cfg.get("admin_user") or os.getenv("BACHES_ADMIN_USER") or "admin").strip()
    salt = str(cfg.get("password_salt") or os.getenv("BACHES_ADMIN_SALT") or "").strip()
    password_hash = str(cfg.get("password_hash") or os.getenv("BACHES_ADMIN_HASH") or "").strip()

    try:
        max_intentos = max(1, int(cfg.get("max_intentos", 5)))
    except (TypeError, ValueError):
        max_intentos = 5

    try:
        bloqueo_segundos = max(5, int(cfg.get("bloqueo_segundos", 60)))
    except (TypeError, ValueError):
        bloqueo_segundos = 60

    return {
        "admin_user": usuario,
        "password_salt": salt,
        "password_hash": password_hash,
        "max_intentos": max_intentos,
        "bloqueo_segundos": bloqueo_segundos,
        "configurado": bool(salt and password_hash),
    }


def auth_esta_configurado() -> bool:
    return _obtener_config_auth()["configurado"]


def obtener_politica_intentos() -> tuple[int, int]:
    cfg = _obtener_config_auth()
    return cfg["max_intentos"], cfg["bloqueo_segundos"]


def _hashear_clave(clave: str, salt: str) -> str:
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        clave.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )
    return digest.hex()


def verificar_admin(usuario: str, clave: str) -> bool:
    cfg = _obtener_config_auth()
    if not cfg["configurado"]:
        return False

    usuario_limpio = (usuario or "").strip().encode("utf-8")
    usuario_esperado = cfg["admin_user"].encode("utf-8")
    usuario_ok = hmac.compare_digest(usuario_limpio, usuario_esperado)

    hash_ingresado = _hashear_clave(clave or "", cfg["password_salt"]).encode("utf-8")
    hash_esperado = cfg["password_hash"].encode("utf-8")
    clave_ok = hmac.compare_digest(hash_ingresado, hash_esperado)

    return usuario_ok and clave_ok
