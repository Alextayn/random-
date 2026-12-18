import base64
import hmac
import json
import math
import os
import random
import sys
import tkinter as tk
import traceback
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def get_app_data_dir():
  if sys.platform == "darwin":
    base = os.path.join(os.path.expanduser("~"), "Library", "Application Support")
  elif os.name == "nt":
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
  else:
    base = os.environ.get("XDG_DATA_HOME") or os.path.join(
        os.path.expanduser("~"), ".local", "share"
    )
  return os.path.join(base, "RandGen4")


APP_DATA_DIR = get_app_data_dir()
PROFILES_DIR = os.path.join(APP_DATA_DIR, "profiles")
SETTINGS_FILE = os.path.join(APP_DATA_DIR, "settings.json")
LOG_FILE = os.path.join(APP_DATA_DIR, "error_log.txt")
LEGACY_DATA_FILE = "school_data.json"
PROFILE_MAGIC = b"RG4SEC01"
PBKDF2_ITERS = 310_000
LOW_CHANCE_NAMES = {
    "Тайнов Алексей",
    "Колесников Вячеслав",
    "Кочетков Алексей",
}

# Криптографически стойкий генератор случайных чисел (ОС-энтропия).
try:
  rng = random.SystemRandom()
except NotImplementedError:
  rng = random.Random()

# ---------------------------------------------------------------------------
# Дизайн-система: 5 ивентов × 2 темы (Светлая / Тёмная)
# ---------------------------------------------------------------------------
FONT_SCALE = 1.22

EVENT_ORDER = ("standard", "winter", "easter", "may", "sept1")
EVENT_NAMES = {
    "standard": "Стандартная",
    "winter": "Зимняя",
    "easter": "Пасхальная",
    "may": "Майская",
    "sept1": "1 сентября",
}
EVENT_BADGES = {
    "standard": "Классика",
    "winter": "Новый год",
    "easter": "Весна",
    "may": "Конец года",
    "sept1": "День знаний",
}
MODE_NAMES = {
    "light": "Светлая",
    "dark": "Тёмная",
}

PALETTES = {
    ("standard", "light"): {
        "BG": "#EAF1FA",
        "SURFACE": "#F8FAFC",
        "CARD": "#FFFFFF",
        "CARD_HOVER": "#F1F5F9",
        "SHADOW": "#D4E0EE",
        "BORDER": "#CBD5E1",
        "TEXT": "#0F172A",
        "MUTED": "#64748B",
        "PRIMARY": "#2563EB",
        "PRIMARY_HOVER": "#1D4ED8",
        "PRIMARY_SOFT": "#DBEAFE",
        "TEAL": "#0D9488",
        "TEAL_SOFT": "#CCFBF1",
        "VIOLET": "#7C3AED",
        "VIOLET_SOFT": "#EDE9FE",
        "ORANGE": "#D97706",
        "AMBER_BG": "#FFFBEB",
        "AMBER_BORDER": "#F59E0B",
        "AMBER_TEXT": "#92400E",
        "CHIP_BG": "#EFF6FF",
        "DANGER": "#DC2626",
        "DANGER_SOFT": "#FEE2E2",
        "SUCCESS": "#16A34A",
        "SUCCESS_SOFT": "#DCFCE7",
        "ENTRY_BG": "#FFFFFF",
        "CHECK_OFF": "#FFFFFF",
        "SWITCH_OFF": "#CBD5E1",
        "SCROLL_THUMB": "#94A3B8",
        "SCROLL_ACTIVE": "#64748B",
        "BIRD_BODY": "#FFFFFF",
        "BIRD_WING": "#CBD5E1",
        "BIRD_OUTLINE": "#334155",
        "CLOUD": "#F8FBFF",
        "MOON": "#FDE68A",
        "STAR": "#F1F5F9",
        "AURORA": "#DBEAFE",
    },
    ("standard", "dark"): {
        "BG": "#090E1A",
        "SURFACE": "#0F172A",
        "CARD": "#162033",
        "CARD_HOVER": "#1D2A42",
        "SHADOW": "#050811",
        "BORDER": "#26354F",
        "TEXT": "#F8FAFC",
        "MUTED": "#94A3B8",
        "PRIMARY": "#3B82F6",
        "PRIMARY_HOVER": "#2563EB",
        "PRIMARY_SOFT": "#1E3A5F",
        "TEAL": "#2DD4BF",
        "TEAL_SOFT": "#134E4A",
        "VIOLET": "#A78BFA",
        "VIOLET_SOFT": "#2E1065",
        "ORANGE": "#F59E0B",
        "AMBER_BG": "#271C0B",
        "AMBER_BORDER": "#D97706",
        "AMBER_TEXT": "#FDE68A",
        "CHIP_BG": "#1E293B",
        "DANGER": "#EF4444",
        "DANGER_SOFT": "#450A0A",
        "SUCCESS": "#22C55E",
        "SUCCESS_SOFT": "#052E16",
        "ENTRY_BG": "#0F172A",
        "CHECK_OFF": "#0F172A",
        "SWITCH_OFF": "#334155",
        "SCROLL_THUMB": "#334155",
        "SCROLL_ACTIVE": "#475569",
        "BIRD_BODY": "#E2E8F0",
        "BIRD_WING": "#94A3B8",
        "BIRD_OUTLINE": "#475569",
        "CLOUD": "#1E293B",
        "MOON": "#FDE68A",
        "STAR": "#E2E8F0",
        "AURORA": "#172554",
    },
    ("winter", "light"): {
        "BG": "#E4F1FE",
        "SURFACE": "#F4F9FF",
        "CARD": "#FFFFFF",
        "CARD_HOVER": "#F0F7FF",
        "SHADOW": "#C7DDF4",
        "BORDER": "#BFDBFE",
        "TEXT": "#0A1E36",
        "MUTED": "#4B6A88",
        "PRIMARY": "#0284C7",
        "PRIMARY_HOVER": "#0369A1",
        "PRIMARY_SOFT": "#E0F2FE",
        "TEAL": "#0D9488",
        "TEAL_SOFT": "#CCFBF1",
        "VIOLET": "#7C3AED",
        "VIOLET_SOFT": "#EDE9FE",
        "ORANGE": "#D97706",
        "AMBER_BG": "#FEFCE8",
        "AMBER_BORDER": "#EAB308",
        "AMBER_TEXT": "#854D0E",
        "CHIP_BG": "#E0F2FE",
        "DANGER": "#E11D48",
        "DANGER_SOFT": "#FFE4E6",
        "SUCCESS": "#16A34A",
        "SUCCESS_SOFT": "#DCFCE7",
        "ENTRY_BG": "#FFFFFF",
        "CHECK_OFF": "#FFFFFF",
        "SWITCH_OFF": "#BAE6FD",
        "SCROLL_THUMB": "#7DD3FC",
        "SCROLL_ACTIVE": "#38BDF8",
        "BIRD_BODY": "#FFFFFF",
        "BIRD_WING": "#BAE6FD",
        "BIRD_OUTLINE": "#334155",
        "CLOUD": "#FFFFFF",
        "MOON": "#FEF08A",
        "STAR": "#F0F9FF",
        "AURORA": "#BAE6FD",
    },
    ("winter", "dark"): {
        "BG": "#061121",
        "SURFACE": "#0B1A30",
        "CARD": "#112540",
        "CARD_HOVER": "#173154",
        "SHADOW": "#030A14",
        "BORDER": "#1E3A5F",
        "TEXT": "#F0F9FF",
        "MUTED": "#7DD3FC",
        "PRIMARY": "#38BDF8",
        "PRIMARY_HOVER": "#0EA5E9",
        "PRIMARY_SOFT": "#0C4A6E",
        "TEAL": "#2DD4BF",
        "TEAL_SOFT": "#134E4A",
        "VIOLET": "#C4B5FD",
        "VIOLET_SOFT": "#2E1065",
        "ORANGE": "#FBBF24",
        "AMBER_BG": "#291D09",
        "AMBER_BORDER": "#D97706",
        "AMBER_TEXT": "#FEF3C7",
        "CHIP_BG": "#163354",
        "DANGER": "#FB7185",
        "DANGER_SOFT": "#4C0519",
        "SUCCESS": "#34D399",
        "SUCCESS_SOFT": "#064E3B",
        "ENTRY_BG": "#0B1A30",
        "CHECK_OFF": "#0B1A30",
        "SWITCH_OFF": "#1E3A5F",
        "SCROLL_THUMB": "#1E4976",
        "SCROLL_ACTIVE": "#2D6BA8",
        "BIRD_BODY": "#E0F2FE",
        "BIRD_WING": "#7DD3FC",
        "BIRD_OUTLINE": "#334155",
        "CLOUD": "#132945",
        "MOON": "#FEF08A",
        "STAR": "#E0F2FE",
        "AURORA": "#0E7490",
    },
    ("easter", "light"): {
        "BG": "#ECF8EC",
        "SURFACE": "#F6FCF5",
        "CARD": "#FFFFFF",
        "CARD_HOVER": "#F2FBF2",
        "SHADOW": "#CBE6CD",
        "BORDER": "#BBF7D0",
        "TEXT": "#132A19",
        "MUTED": "#4B6E53",
        "PRIMARY": "#059669",
        "PRIMARY_HOVER": "#047857",
        "PRIMARY_SOFT": "#D1FAE5",
        "TEAL": "#0D9488",
        "TEAL_SOFT": "#CCFBF1",
        "VIOLET": "#9333EA",
        "VIOLET_SOFT": "#F3E8FF",
        "ORANGE": "#D97706",
        "AMBER_BG": "#FEFCE8",
        "AMBER_BORDER": "#EAB308",
        "AMBER_TEXT": "#713F12",
        "CHIP_BG": "#DCFCE7",
        "DANGER": "#E11D48",
        "DANGER_SOFT": "#FFE4E6",
        "SUCCESS": "#16A34A",
        "SUCCESS_SOFT": "#DCFCE7",
        "ENTRY_BG": "#FFFFFF",
        "CHECK_OFF": "#FFFFFF",
        "SWITCH_OFF": "#BBF7D0",
        "SCROLL_THUMB": "#86EFAC",
        "SCROLL_ACTIVE": "#4ADE80",
        "BIRD_BODY": "#FFFDF7",
        "BIRD_WING": "#E9D5FF",
        "BIRD_OUTLINE": "#3F6212",
        "CLOUD": "#FFFFFF",
        "MOON": "#FEF08A",
        "STAR": "#ECFDF5",
        "AURORA": "#D1FAE5",
    },
    ("easter", "dark"): {
        "BG": "#0C1913",
        "SURFACE": "#11231B",
        "CARD": "#172E24",
        "CARD_HOVER": "#1E3B2E",
        "SHADOW": "#060D0A",
        "BORDER": "#284D3D",
        "TEXT": "#ECFDF5",
        "MUTED": "#86EFAC",
        "PRIMARY": "#10B981",
        "PRIMARY_HOVER": "#059669",
        "PRIMARY_SOFT": "#064E3B",
        "TEAL": "#2DD4BF",
        "TEAL_SOFT": "#134E4A",
        "VIOLET": "#D8B4FE",
        "VIOLET_SOFT": "#3B0764",
        "ORANGE": "#FBBF24",
        "AMBER_BG": "#2A2108",
        "AMBER_BORDER": "#CA8A04",
        "AMBER_TEXT": "#FEF08A",
        "CHIP_BG": "#1B382B",
        "DANGER": "#FB7185",
        "DANGER_SOFT": "#4C0519",
        "SUCCESS": "#22C55E",
        "SUCCESS_SOFT": "#052E16",
        "ENTRY_BG": "#11231B",
        "CHECK_OFF": "#11231B",
        "SWITCH_OFF": "#284D3D",
        "SCROLL_THUMB": "#2F664D",
        "SCROLL_ACTIVE": "#3E8766",
        "BIRD_BODY": "#ECFDF5",
        "BIRD_WING": "#C4B5FD",
        "BIRD_OUTLINE": "#334155",
        "CLOUD": "#1A3327",
        "MOON": "#FEF08A",
        "STAR": "#D1FAE5",
        "AURORA": "#065F46",
    },
    ("sept1", "light"): {
        "BG": "#FBF0DF",
        "SURFACE": "#FFF9F0",
        "CARD": "#FFFFFF",
        "CARD_HOVER": "#FFF7ED",
        "SHADOW": "#E9D4B8",
        "BORDER": "#FDE68A",
        "TEXT": "#2A180B",
        "MUTED": "#7C5230",
        "PRIMARY": "#C2410C",
        "PRIMARY_HOVER": "#9A3412",
        "PRIMARY_SOFT": "#FFEDD5",
        "TEAL": "#0F766E",
        "TEAL_SOFT": "#CCFBF1",
        "VIOLET": "#7E22CE",
        "VIOLET_SOFT": "#F3E8FF",
        "ORANGE": "#B45309",
        "AMBER_BG": "#FEF3C7",
        "AMBER_BORDER": "#D97706",
        "AMBER_TEXT": "#78350F",
        "CHIP_BG": "#FFEDD5",
        "DANGER": "#DC2626",
        "DANGER_SOFT": "#FEE2E2",
        "SUCCESS": "#15803D",
        "SUCCESS_SOFT": "#DCFCE7",
        "ENTRY_BG": "#FFFFFF",
        "CHECK_OFF": "#FFFFFF",
        "SWITCH_OFF": "#FCD34D",
        "SCROLL_THUMB": "#D99B66",
        "SCROLL_ACTIVE": "#B4743E",
        "BIRD_BODY": "#FFFBEB",
        "BIRD_WING": "#FCD34D",
        "BIRD_OUTLINE": "#451A03",
        "CLOUD": "#FFFDF9",
        "MOON": "#FDE68A",
        "STAR": "#FEF3C7",
        "AURORA": "#FFEDD5",
    },
    ("sept1", "dark"): {
        "BG": "#17100C",
        "SURFACE": "#211712",
        "CARD": "#2B1E17",
        "CARD_HOVER": "#36261E",
        "SHADOW": "#0D0906",
        "BORDER": "#4A3427",
        "TEXT": "#FEF3C7",
        "MUTED": "#D6B89C",
        "PRIMARY": "#F59E0B",
        "PRIMARY_HOVER": "#D97706",
        "PRIMARY_SOFT": "#451A03",
        "TEAL": "#2DD4BF",
        "TEAL_SOFT": "#134E4A",
        "VIOLET": "#D8B4FE",
        "VIOLET_SOFT": "#3B0764",
        "ORANGE": "#FB923C",
        "AMBER_BG": "#38210B",
        "AMBER_BORDER": "#D97706",
        "AMBER_TEXT": "#FDE68A",
        "CHIP_BG": "#3B271A",
        "DANGER": "#F87171",
        "DANGER_SOFT": "#450A0A",
        "SUCCESS": "#4ADE80",
        "SUCCESS_SOFT": "#052E16",
        "ENTRY_BG": "#211712",
        "CHECK_OFF": "#211712",
        "SWITCH_OFF": "#4A3427",
        "SCROLL_THUMB": "#6E4B35",
        "SCROLL_ACTIVE": "#8F6347",
        "BIRD_BODY": "#FEF3C7",
        "BIRD_WING": "#D97706",
        "BIRD_OUTLINE": "#451A03",
        "CLOUD": "#2A1F18",
        "MOON": "#FDE68A",
        "STAR": "#FEF3C7",
        "AURORA": "#78350F",
    },
    ("may", "light"): {
        "BG": "#E8F3FF",
        "SURFACE": "#FAF7FF",
        "CARD": "#FFFFFF",
        "CARD_HOVER": "#FDF2F8",
        "SHADOW": "#D8E1F4",
        "BORDER": "#FBCFE8",
        "TEXT": "#1E1B4B",
        "MUTED": "#6B5B95",
        "PRIMARY": "#DB2777",
        "PRIMARY_HOVER": "#BE185D",
        "PRIMARY_SOFT": "#FCE7F3",
        "TEAL": "#0D9488",
        "TEAL_SOFT": "#CCFBF1",
        "VIOLET": "#7C3AED",
        "VIOLET_SOFT": "#EDE9FE",
        "ORANGE": "#D97706",
        "AMBER_BG": "#FFFBEB",
        "AMBER_BORDER": "#F59E0B",
        "AMBER_TEXT": "#92400E",
        "CHIP_BG": "#FDF2F8",
        "DANGER": "#DC2626",
        "DANGER_SOFT": "#FEE2E2",
        "SUCCESS": "#16A34A",
        "SUCCESS_SOFT": "#DCFCE7",
        "ENTRY_BG": "#FFFFFF",
        "CHECK_OFF": "#FFFFFF",
        "SWITCH_OFF": "#FBCFE8",
        "SCROLL_THUMB": "#F472B6",
        "SCROLL_ACTIVE": "#EC4899",
        "BIRD_BODY": "#FFFFFF",
        "BIRD_WING": "#FBCFE8",
        "BIRD_OUTLINE": "#4C1D95",
        "CLOUD": "#FFFFFF",
        "MOON": "#FDE68A",
        "STAR": "#FDF4FF",
        "AURORA": "#FCE7F3",
    },
    ("may", "dark"): {
        "BG": "#120F24",
        "SURFACE": "#191532",
        "CARD": "#221D42",
        "CARD_HOVER": "#2D2654",
        "SHADOW": "#0A0816",
        "BORDER": "#433875",
        "TEXT": "#FDF4FF",
        "MUTED": "#C4B5FD",
        "PRIMARY": "#EC4899",
        "PRIMARY_HOVER": "#DB2777",
        "PRIMARY_SOFT": "#500724",
        "TEAL": "#2DD4BF",
        "TEAL_SOFT": "#134E4A",
        "VIOLET": "#C4B5FD",
        "VIOLET_SOFT": "#3B0764",
        "ORANGE": "#FBBF24",
        "AMBER_BG": "#2F220B",
        "AMBER_BORDER": "#F59E0B",
        "AMBER_TEXT": "#FDE68A",
        "CHIP_BG": "#2E2452",
        "DANGER": "#FB7185",
        "DANGER_SOFT": "#4C0519",
        "SUCCESS": "#34D399",
        "SUCCESS_SOFT": "#064E3B",
        "ENTRY_BG": "#191532",
        "CHECK_OFF": "#191532",
        "SWITCH_OFF": "#433875",
        "SCROLL_THUMB": "#6D28D9",
        "SCROLL_ACTIVE": "#8B5CF6",
        "BIRD_BODY": "#FDF4FF",
        "BIRD_WING": "#F9A8D4",
        "BIRD_OUTLINE": "#4C1D95",
        "CLOUD": "#231C42",
        "MOON": "#FDE68A",
        "STAR": "#FDF4FF",
        "AURORA": "#701A75",
    },
}

BTN_PALETTES = {
    "light": {
        "primary": ("#2563EB", "#1D4ED8", "#1E40AF", "#FFFFFF", "#1E40AF"),
        "add": ("#0D9488", "#0F766E", "#115E59", "#FFFFFF", "#115E59"),
        "success": ("#16A34A", "#15803D", "#166534", "#FFFFFF", "#166534"),
        "minus": ("#EA580C", "#C2410C", "#9A3412", "#FFFFFF", "#9A3412"),
        "danger": ("#DC2626", "#B91C1C", "#991B1B", "#FFFFFF", "#991B1B"),
        "info": ("#0284C7", "#0369A1", "#075985", "#FFFFFF", "#075985"),
        "guest": ("#7C3AED", "#6D28D9", "#5B21B6", "#FFFFFF", "#5B21B6"),
        "neutral": ("#475569", "#334155", "#1E293B", "#FFFFFF", "#1E293B"),
        "soft": ("#EFF6FF", "#DBEAFE", "#BFDBFE", "#1D4ED8", "#BFDBFE"),
        "soft_danger": ("#FEF2F2", "#FEE2E2", "#FECACA", "#DC2626", "#FECACA"),
    },
    "dark": {
        "primary": ("#3B82F6", "#2563EB", "#1D4ED8", "#FFFFFF", "#60A5FA"),
        "add": ("#14B8A6", "#0D9488", "#0F766E", "#042F2E", "#5EEAD4"),
        "success": ("#22C55E", "#16A34A", "#15803D", "#052E16", "#4ADE80"),
        "minus": ("#F97316", "#EA580C", "#C2410C", "#FFFFFF", "#FDBA74"),
        "danger": ("#EF4444", "#DC2626", "#B91C1C", "#FFFFFF", "#FCA5A5"),
        "info": ("#0EA5E9", "#0284C7", "#0369A1", "#FFFFFF", "#38BDF8"),
        "guest": ("#8B5CF6", "#7C3AED", "#6D28D9", "#FFFFFF", "#C4B5FD"),
        "neutral": ("#334155", "#475569", "#1E293B", "#F8FAFC", "#475569"),
        "soft": ("#1E293B", "#26354F", "#334155", "#E2E8F0", "#334155"),
        "soft_danger": ("#450A0A", "#7F1D1D", "#991B1B", "#FCA5A5", "#7F1D1D"),
    },
}


def ensure_storage_dirs():
  os.makedirs(PROFILES_DIR, exist_ok=True)
  if os.name != "nt":
    try:
      os.chmod(APP_DATA_DIR, 0o700)
      os.chmod(PROFILES_DIR, 0o700)
    except OSError:
      pass


def atomic_write_bytes(path, raw_bytes, secret=False):
  ensure_storage_dirs()
  tmp_path = f"{path}.tmp.{os.getpid()}"
  with open(tmp_path, "wb") as f:
    f.write(raw_bytes)
  if secret and os.name != "nt":
    try:
      os.chmod(tmp_path, 0o600)
    except OSError:
      pass
  os.replace(tmp_path, path)


def derive_key_bytes(password, salt, length=32):
  kdf = PBKDF2HMAC(
      algorithm=hashes.SHA256(),
      length=length,
      salt=salt,
      iterations=PBKDF2_ITERS,
  )
  return kdf.derive(password.encode("utf-8"))


def verify_password(password, auth_salt_b64, pwd_hash_b64):
  try:
    salt = base64.b64decode(auth_salt_b64.encode("ascii"))
    expected = base64.b64decode(pwd_hash_b64.encode("ascii"))
  except Exception:
    return False
  actual = derive_key_bytes(password, salt, 32)
  return hmac.compare_digest(actual, expected)


def profile_path(profile_id):
  return os.path.join(PROFILES_DIR, f"{profile_id}.rg4")


def save_encrypted_profile(username, profile_id, enc_key, payload):
  raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
  nonce = os.urandom(12)
  ct = AESGCM(enc_key).encrypt(nonce, raw, username.encode("utf-8"))
  atomic_write_bytes(profile_path(profile_id), PROFILE_MAGIC + nonce + ct, secret=True)


def load_encrypted_profile(username, profile_id, enc_key):
  path = profile_path(profile_id)
  with open(path, "rb") as f:
    blob = f.read()
  if len(blob) < len(PROFILE_MAGIC) + 12 + 16 or not blob.startswith(PROFILE_MAGIC):
    raise InvalidTag("Invalid profile header")
  nonce = blob[len(PROFILE_MAGIC):len(PROFILE_MAGIC) + 12]
  ct = blob[len(PROFILE_MAGIC) + 12:]
  raw = AESGCM(enc_key).decrypt(nonce, ct, username.encode("utf-8"))
  data = json.loads(raw.decode("utf-8"))
  data.setdefault("classes", {})
  data.setdefault("round_counter", 0)
  data.setdefault("class_rounds", {})
  data.setdefault("nobody_configs", {})
  return data


def save_settings(settings):
  raw = json.dumps(settings, ensure_ascii=False, indent=2).encode("utf-8")
  atomic_write_bytes(SETTINGS_FILE, raw, secret=False)


def create_user_in_storage(settings, username, password, payload):
  auth_salt = os.urandom(16)
  enc_salt = os.urandom(16)
  pwd_hash = derive_key_bytes(password, auth_salt, 32)
  enc_key = derive_key_bytes(password, enc_salt, 32)
  profile_id = os.urandom(12).hex()

  payload.setdefault("classes", {})
  payload.setdefault("round_counter", 0)
  payload.setdefault("class_rounds", {})
  payload.setdefault("nobody_configs", {})

  save_encrypted_profile(username, profile_id, enc_key, payload)
  settings["users"][username] = {
      "auth_salt": base64.b64encode(auth_salt).decode("ascii"),
      "pwd_hash": base64.b64encode(pwd_hash).decode("ascii"),
      "enc_salt": base64.b64encode(enc_salt).decode("ascii"),
      "profile_id": profile_id,
  }
  save_settings(settings)
  return enc_key


def load_or_init_settings():
  ensure_storage_dirs()
  if os.path.exists(SETTINGS_FILE):
    try:
      with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
        s = json.load(f)
      s.setdefault("users", {})
      s.setdefault("theme", {"event": "standard", "mode": "light"})
      return s
    except (json.JSONDecodeError, OSError):
      pass

  settings = {
      "theme": {"event": "standard", "mode": "light"},
      "users": {},
  }

  legacy_path = None
  for cand in (LEGACY_DATA_FILE, os.path.join(APP_DATA_DIR, LEGACY_DATA_FILE)):
    if os.path.exists(cand):
      legacy_path = cand
      break

  if legacy_path is not None:
    try:
      with open(legacy_path, "r", encoding="utf-8") as f:
        old = json.load(f)
      if isinstance(old.get("theme"), dict):
        settings["theme"] = old["theme"]
      global_nobody = old.get("nobody_configs", {})
      old_users = old.get("users", {})
      for uname, uval in old_users.items():
        if isinstance(uval, str):
          pwd = uval
          u_classes = {}
          u_rc = 0
          u_cr = {}
        else:
          pwd = str(uval.get("password", ""))
          u_classes = uval.get("classes", {})
          u_rc = uval.get("round_counter", 0)
          u_cr = uval.get("class_rounds", {})
        if not pwd:
          continue
        u_nobody = dict(uval.get("nobody_configs", {})) if isinstance(uval, dict) else {}
        for cname in u_classes:
          if cname in global_nobody and cname not in u_nobody:
            u_nobody[cname] = global_nobody[cname]
        create_user_in_storage(
            settings, uname, pwd,
            {
                "classes": u_classes,
                "round_counter": u_rc,
                "class_rounds": u_cr,
                "nobody_configs": u_nobody,
            },
        )  # fmt: skip
      if settings["users"]:
        try:
          os.remove(legacy_path)
        except OSError:
          pass
        return settings
    except (json.JSONDecodeError, OSError):
      pass

  # Первый запуск без старой базы: создаём зашифрованный профиль admin
  create_user_in_storage(
      settings,
      "admin",
      "1234",
      {
          "classes": {
              "10А": [{
                  "name": "Тайнов Алексей",
                  "grades": 0,
                  "selected": False,
                  "last_round": 0,
              }]
          },
          "round_counter": 0,
          "class_rounds": {},
          "nobody_configs": {},
      },
  )
  return settings


app_settings = load_or_init_settings()
theme_cfg = app_settings.setdefault("theme", {"event": "standard", "mode": "light"})
if theme_cfg.get("event") not in EVENT_NAMES:
  theme_cfg["event"] = "standard"
if theme_cfg.get("mode") not in MODE_NAMES:
  theme_cfg["mode"] = "light"

active_session = {
    "name": None,
    "profile_id": None,
    "enc_key": None,
    "data": None,
}


def save_active_profile():
  if active_session["name"] and active_session["enc_key"] is not None:
    save_encrypted_profile(
        active_session["name"],
        active_session["profile_id"],
        active_session["enc_key"],
        active_session["data"],
    )


def current_event():
  return app_settings["theme"]["event"]


def current_mode():
  return app_settings["theme"]["mode"]


def T():
  return PALETTES[(current_event(), current_mode())]


def B_THEME(key):
  mode = current_mode()
  pal = T()
  if key == "primary":
    fg = "#FFFFFF" if mode == "light" or current_event() != "winter" else "#082F49"
    return (
        pal["PRIMARY"],
        pal["PRIMARY_HOVER"],
        pal["PRIMARY_HOVER"],
        fg,
        pal["PRIMARY"],
    )
  if key == "soft":
    return (
        pal["CHIP_BG"],
        pal["PRIMARY_SOFT"],
        pal["PRIMARY_SOFT"],
        pal["TEXT"],
        pal["BORDER"],
    )
  return BTN_PALETTES[mode][key]


# ---------------------------------------------------------------------------
# Главное окно и обработка ошибок
# ---------------------------------------------------------------------------
def resource_path(rel_path):
  base = getattr(
      sys,
      "_MEIPASS",
      os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd(),
  )
  cand = os.path.join(base, rel_path)
  return cand if os.path.exists(cand) else rel_path


root = tk.Tk()
root.withdraw()
root.title("RandGen4")
root.configure(bg=T()["BG"])

try:
  icon = tk.PhotoImage(file=resource_path("icon.png"))
  root.iconphoto(True, icon)
except Exception:
  pass

_reporting = {"busy": False}


def report_exception(exc, val, tb):
  text = "".join(traceback.format_exception(exc, val, tb))
  try:
    with open(LOG_FILE, "a", encoding="utf-8") as f:
      f.write(text + "\n")
  except OSError:
    pass
  try:
    print(text)
  except Exception:
    pass
  if _reporting["busy"]:
    return
  _reporting["busy"] = True
  try:
    messagebox.showerror(
        "Ошибка",
        f"Что-то пошло не так:\n\n{val}\n\nПодробности записаны в файл"
        f" {LOG_FILE}",
    )
  except Exception:
    pass
  finally:
    _reporting["busy"] = False


root.report_callback_exception = report_exception


# ---------------------------------------------------------------------------
# Шрифты и ttk-стили
# ---------------------------------------------------------------------------
def pick_font():
  available = set(tkfont.families(root))
  for name in (
      "SF Pro Display",
      "SF Pro Text",
      "Segoe UI Variable",
      "Segoe UI",
      "Helvetica Neue",
      "Ubuntu",
      "Noto Sans",
      "DejaVu Sans",
      "Arial",
  ):
    if name in available:
      return name
  return "Helvetica"


FONT = pick_font()


def F(size, weight="normal"):
  return (FONT, max(8, round(size * FONT_SCALE)), weight)


def FM(size):
  return ("Courier", max(8, round(size * FONT_SCALE)), "bold")


style = ttk.Style(root)
try:
  style.theme_use("clam")
except tk.TclError:
  pass
style.layout(
    "Modern.Vertical.TScrollbar",
    [(
        "Vertical.Scrollbar.trough",
        {
            "children": [(
                "Vertical.Scrollbar.thumb",
                {"expand": "1", "sticky": "nswe"},
            )],
            "sticky": "ns",
        },
    )],
)


def apply_ttk_theme():
  pal = T()
  style.configure(
      "Modern.Vertical.TScrollbar",
      background=pal["SCROLL_THUMB"],
      troughcolor=pal["BG"],
      bordercolor=pal["BG"],
      lightcolor=pal["SCROLL_THUMB"],
      darkcolor=pal["SCROLL_THUMB"],
      relief="flat",
      gripcount=0,
      width=12,
  )
  style.map(
      "Modern.Vertical.TScrollbar",
      background=[("active", pal["SCROLL_ACTIVE"])],
  )


apply_ttk_theme()

# ---------------------------------------------------------------------------
# Реестр тем и управление модалками
# ---------------------------------------------------------------------------
_theme_listeners = []
_active_modals = []


def register_theme_listener(widget, callback):
  _theme_listeners.append((widget, callback))

  def _cleanup(event):
    if event.widget is widget:
      _theme_listeners[:] = [
          item for item in _theme_listeners if item[0] is not widget
      ]

  widget.bind("<Destroy>", _cleanup, add="+")


def set_theme(event_id=None, mode=None):
  if event_id in EVENT_NAMES:
    app_settings["theme"]["event"] = event_id
  if mode in MODE_NAMES:
    app_settings["theme"]["mode"] = mode
  save_settings(app_settings)
  apply_ttk_theme()
  alive = []
  for w, cb in list(_theme_listeners):
    try:
      if w.winfo_exists():
        cb()
        alive.append((w, cb))
    except tk.TclError:
      pass
  _theme_listeners[:] = alive


def center_win(win, w, h):
  win.update_idletasks()
  sw = win.winfo_screenwidth()
  sh = win.winfo_screenheight()
  w = min(w, sw - 40)
  h = min(h, sh - 80)
  x = (sw // 2) - (w // 2)
  y = max(0, (sh // 2) - (h // 2) - 18)
  win.geometry(f"{w}x{h}+{x}+{y}")


# ---------------------------------------------------------------------------
# Примитивы и современные виджеты на Canvas
# ---------------------------------------------------------------------------
def round_rect(cv, x1, y1, x2, y2, r=10, **kw):
  r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
  pts = [
      x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
      x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
      x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
  ]  # fmt: skip
  return cv.create_polygon(pts, smooth=True, **kw)


class RoundedBtn(tk.Canvas):
  """Современная кнопка со скруглёнными углами, hover/press и без багов macOS."""

  def __init__(
      self, master, text, command=None, variant="primary", size=11,
      padx=18, pady=9, radius=10, bg_key="CARD", min_width=0,
      expand_x=False,
  ):  # fmt: skip
    self._text = text
    self._cmd = command
    self._variant = variant
    self._size = size
    self._padx = padx
    self._pady = pady
    self._radius = radius
    self._bg_key = bg_key
    self._min_width = min_width
    self._expand_x = expand_x
    self._hover = False
    self._down = False

    self._font = F(size, "bold")
    self._fm = tkfont.Font(root=root, font=self._font)
    tw = self._fm.measure(text)
    th = self._fm.metrics("linespace")
    w = max(min_width, tw + padx * 2)
    h = th + pady * 2

    super().__init__(
        master, width=w, height=h, bg=T()[bg_key],
        highlightthickness=0, bd=0, cursor="hand2",
    )  # fmt: skip
    self._btn_w = w
    self._btn_h = h

    self.bind("<Configure>", self._on_cfg)
    self.bind("<Enter>", self._on_enter)
    self.bind("<Leave>", self._on_leave)
    self.bind("<ButtonPress-1>", self._on_press)
    self.bind("<ButtonRelease-1>", self._on_release)
    self._redraw()

  def set_text(self, text):
    self._text = text
    tw = self._fm.measure(text)
    th = self._fm.metrics("linespace")
    w = max(self._min_width, tw + self._padx * 2)
    h = th + self._pady * 2
    if not self._expand_x:
      self.config(width=w, height=h)
      self._btn_w, self._btn_h = w, h
    self._redraw()

  def set_variant(self, variant):
    self._variant = variant
    self._redraw()

  def refresh_theme(self):
    try:
      self.config(bg=T()[self._bg_key])
      self._redraw()
    except tk.TclError:
      pass

  def _on_cfg(self, e):
    if e.width > 4 and e.height > 4:
      self._btn_w = e.width
      self._btn_h = e.height
      self._redraw()

  def _redraw(self):
    try:
      self.delete("all")
      w, h = max(self._btn_w, 10), max(self._btn_h, 10)
      bg, hv, pr, fg, border = B_THEME(self._variant)
      fill = pr if self._down else (hv if self._hover else bg)
      r = min(self._radius, (h - 4) / 2)
      round_rect(
          self, 1.5, 1.5, w - 1.5, h - 1.5, r,
          fill=fill, outline=border, width=1.5,
      )  # fmt: skip
      self.create_text(
          w / 2, h / 2, text=self._text, fill=fg, font=self._font
      )
    except tk.TclError:
      pass

  def _on_enter(self, e=None):
    self._hover = True
    if not self._down:
      self._redraw()

  def _on_leave(self, e=None):
    self._hover = False
    if not self._down:
      self._redraw()

  def _on_press(self, e=None):
    self._down = True
    self._redraw()

  def _on_release(self, e=None):
    was_down = self._down
    self._down = False
    self._redraw()
    if was_down and self._hover and self._cmd:
      root.after(15, self._cmd)


class PillToggle(tk.Canvas):
  """Современный iOS/macOS переключатель с подписью."""

  def __init__(self, master, variable, text="", command=None, bg_key="CARD", size=11):
    self.var = variable
    self.text = text
    self.command = command
    self.bg_key = bg_key
    self._font = F(size, "bold")
    self._fm = tkfont.Font(root=root, font=self._font)
    tw = self._fm.measure(text) + 12 if text else 0
    th = max(28, self._fm.metrics("linespace") + 6)
    self._sw_w = 46
    self._sw_h = 24
    w = self._sw_w + tw + 4
    super().__init__(
        master, width=w, height=th, bg=T()[bg_key],
        highlightthickness=0, bd=0, cursor="hand2",
    )  # fmt: skip
    self._tog_w, self._tog_h = w, th
    self.bind("<ButtonPress-1>", self._toggle)
    self._draw()

  def _toggle(self, e=None):
    self.var.set(not self.var.get())
    self._draw()
    if self.command:
      self.command()

  def refresh_theme(self):
    try:
      self.config(bg=T()[self.bg_key])
      self._draw()
    except tk.TclError:
      pass

  def _draw(self):
    try:
      self.delete("all")
      pal = T()
      on = self.var.get()
      cy = self._tog_h / 2
      y1, y2 = cy - self._sw_h / 2, cy + self._sw_h / 2
      track = pal["PRIMARY"] if on else pal["SWITCH_OFF"]
      round_rect(
          self, 2, y1, 2 + self._sw_w, y2, self._sw_h / 2,
          fill=track, outline="",
      )  # fmt: skip
      kx = (2 + self._sw_w - self._sw_h / 2) if on else (2 + self._sw_h / 2)
      r = (self._sw_h - 6) / 2
      self.create_oval(kx - r, cy - r, kx + r, cy + r, fill="#FFFFFF", outline="")
      if self.text:
        self.create_text(
            self._sw_w + 12, cy, text=self.text, anchor="w",
            fill=pal["TEXT"], font=self._font,
        )  # fmt: skip
    except tk.TclError:
      pass


class ModernEntry(tk.Frame):
  """Поле ввода со скруглённым контуром, подсветкой фокуса и кнопкой глаза."""

  def __init__(
      self, parent, size=12, show=None, justify="left",
      bg_key="CARD", is_password=False, placeholder="", initial_value="",
  ):  # fmt: skip
    pal = T()
    super().__init__(parent, bg=pal[bg_key])
    self._bg_key = bg_key
    self._focused = False
    self._is_pwd = is_password
    self._hidden = is_password
    self._placeholder = placeholder
    self._has_ph = False

    self.box = tk.Frame(
        self, bg=pal["ENTRY_BG"],
        highlightbackground=pal["BORDER"],
        highlightcolor=pal["PRIMARY"],
        highlightthickness=2,
    )  # fmt: skip
    self.box.pack(fill="x", expand=True)

    self.entry = tk.Entry(
        self.box,
        font=F(size),
        relief="flat",
        bd=0,
        bg=pal["ENTRY_BG"],
        fg=pal["TEXT"],
        insertbackground=pal["TEXT"],
        highlightthickness=0,
        justify=justify,
        show="*" if is_password else (show or ""),
    )
    self.entry.pack(side="left", fill="x", expand=True, padx=12, pady=9)

    self._eye = None
    if is_password:
      self._eye = tk.Label(
          self.box, text="Показать", bg=pal["ENTRY_BG"], fg=pal["MUTED"],
          font=F(9, "bold"), cursor="hand2", padx=10,
      )  # fmt: skip
      self._eye.pack(side="right", fill="y")
      self._eye.bind("<ButtonPress-1>", self._toggle_pwd)

    self.entry.bind("<FocusIn>", self._on_focus_in)
    self.entry.bind("<FocusOut>", self._on_focus_out)

    if initial_value:
      self.entry.insert(0, initial_value)
    elif placeholder:
      self._show_placeholder()

  def _show_placeholder(self):
    if not self.entry.get():
      self._has_ph = True
      self.entry.config(fg=T()["MUTED"], show="")
      self.entry.insert(0, self._placeholder)

  def _clear_placeholder(self):
    if self._has_ph:
      self._has_ph = False
      self.entry.delete(0, tk.END)
      self.entry.config(
          fg=T()["TEXT"], show="*" if (self._is_pwd and self._hidden) else ""
      )  # fmt: skip

  def _on_focus_in(self, e=None):
    self._focused = True
    self._clear_placeholder()
    self.box.config(highlightbackground=T()["PRIMARY"])

  def _on_focus_out(self, e=None):
    self._focused = False
    self.box.config(highlightbackground=T()["BORDER"])
    if self._placeholder and not self.entry.get():
      self._show_placeholder()

  def _toggle_pwd(self, e=None):
    self._hidden = not self._hidden
    if not self._has_ph:
      self.entry.config(show="*" if self._hidden else "")
    if self._eye is not None:
      self._eye.config(text="Показать" if self._hidden else "Скрыть")

  def get(self):
    if self._has_ph:
      return ""
    return self.entry.get()

  def delete(self, a, b):
    self._has_ph = False
    self.entry.delete(a, b)

  def focus_set(self):
    self.entry.focus_set()

  def bind(self, seq, func, add=None):
    return self.entry.bind(seq, func, add=add)

  def refresh_theme(self):
    pal = T()
    self.config(bg=pal[self._bg_key])
    self.box.config(
        bg=pal["ENTRY_BG"],
        highlightbackground=pal["PRIMARY"] if self._focused else pal["BORDER"],
        highlightcolor=pal["PRIMARY"],
    )
    self.entry.config(
        bg=pal["ENTRY_BG"],
        fg=pal["MUTED"] if self._has_ph else pal["TEXT"],
        insertbackground=pal["TEXT"],
    )
    if self._eye is not None:
      self._eye.config(bg=pal["ENTRY_BG"], fg=pal["MUTED"])


# ---------------------------------------------------------------------------
# Элементы холста списка: кнопки, галочка, переключатель
# ---------------------------------------------------------------------------
class CBtn:
  """Кнопка на холсте списка учеников."""

  def __init__(self, cv, hits, x1, y1, x2, y2, text, command, variant, font, r=10):
    self.cv = cv
    self.cmd = command
    self.variant = variant
    self.box = (x1, y1, x2, y2)
    self.hover = False
    bg, hv, pr, fg, border = B_THEME(variant)
    rad = min(r, (y2 - y1) / 2)
    self.rect = round_rect(
        cv, x1, y1, x2, y2, rad, fill=bg, outline=border, width=1.5, tags="ui"
    )  # fmt: skip
    self.txt = cv.create_text(
        (x1 + x2) / 2, (y1 + y2) / 2, text=text, fill=fg, font=font,
        tags="ui",
    )  # fmt: skip
    hits.append(self)

  def _paint(self, idx):
    try:
      cols = B_THEME(self.variant)
      self.cv.itemconfig(
          self.rect, fill=cols[idx], outline=cols[4]
      )  # fmt: skip
    except tk.TclError:
      pass

  def set_hover(self, on):
    self.hover = on
    self._paint(1 if on else 0)

  def press(self):
    self._paint(2)
    if self.cmd:
      root.after(15, self.cmd)

  def release(self):
    self._paint(1 if self.hover else 0)

  def restyle(self, text, variant):
    self.variant = variant
    cols = B_THEME(variant)
    try:
      self.cv.itemconfig(self.txt, text=text, fill=cols[3])
    except tk.TclError:
      pass
    self._paint(1 if self.hover else 0)


class CCheck:
  """Современный чекбокс на холсте."""

  def __init__(self, cv, hits, x, y, size, value, on_toggle):
    self.cv = cv
    self.x, self.y, self.s = x, y, size
    self.value = value
    self.on_toggle = on_toggle
    self.hover = False
    pad = 12
    self.box = (x - pad, y - pad, x + size + pad, y + size + pad)
    self.dtag = f"chk{id(self)}"
    self._draw()
    hits.append(self)

  def _draw(self):
    cv, x, y, s = self.cv, self.x, self.y, self.s
    pal = T()
    cv.delete(self.dtag)
    on = self.value
    tags = ("ui", self.dtag)
    outline = pal["PRIMARY"] if (on or self.hover) else pal["BORDER"]
    round_rect(
        cv, x + 1, y + 1, x + s - 1, y + s - 1, 8,
        fill=pal["PRIMARY"] if on else pal["CHECK_OFF"],
        outline=outline,
        width=2.5, tags=tags,
    )  # fmt: skip
    if on:
      cv.create_line(
          x + s * 0.25, y + s * 0.52, x + s * 0.43, y + s * 0.70,
          x + s * 0.76, y + s * 0.30,
          fill="#FFFFFF", width=3.2, capstyle="round", joinstyle="round",
          tags=tags,
      )  # fmt: skip

  def set_hover(self, on):
    self.hover = on
    self._draw()

  def press(self):
    self.value = not self.value
    self._draw()
    self.on_toggle(self.value)

  def release(self):
    pass


class CSwitch:
  """Пилл-переключатель на холсте (для блока «Никто»)."""

  def __init__(self, cv, hits, x, cy, value, on_toggle):
    self.cv = cv
    self.x = x
    self.cy = cy
    self.w = 50
    self.h = 26
    self.value = value
    self.on_toggle = on_toggle
    self.dtag = f"sw{id(self)}"
    self.box = (x - 8, cy - 18, x + self.w + 8, cy + 18)
    self._draw()
    hits.append(self)

  def _draw(self):
    cv, x, cy, w, h = self.cv, self.x, self.cy, self.w, self.h
    pal = T()
    cv.delete(self.dtag)
    tags = ("ui", self.dtag)
    on = self.value
    track = pal["SUCCESS"] if on else pal["SWITCH_OFF"]
    round_rect(cv, x, cy - h / 2, x + w, cy + h / 2, h / 2, fill=track, outline="", tags=tags)
    kx = (x + w - h / 2) if on else (x + h / 2)
    r = (h - 6) / 2
    cv.create_oval(kx - r, cy - r, kx + r, cy + r, fill="#FFFFFF", outline="", tags=tags)

  def set_hover(self, on):
    pass

  def press(self):
    self.value = not self.value
    self._draw()
    self.on_toggle(self.value)

  def release(self):
    pass


# ---------------------------------------------------------------------------
# Панель переключения ивента и светлой/тёмной темы
# ---------------------------------------------------------------------------
def make_theme_bar(parent, bg_key="SURFACE", size=10):
  wrap = tk.Frame(parent, bg=T()[bg_key])

  def open_event_menu():
    pal_now = T()
    menu = tk.Menu(
        wrap,
        tearoff=0,
        bg=pal_now["CARD"],
        fg=pal_now["TEXT"],
        activebackground=pal_now["PRIMARY"],
        activeforeground="#FFFFFF",
        font=F(max(10, size)),
    )
    for ev in EVENT_ORDER:
      mark = "✓ " if ev == current_event() else "   "
      menu.add_command(
          label=f"{mark}{EVENT_NAMES[ev]} ({EVENT_BADGES[ev]})",
          command=lambda e=ev: set_theme(event_id=e),
      )
    x = ev_btn.winfo_rootx()
    y = ev_btn.winfo_rooty() + ev_btn.winfo_height() + 4
    try:
      menu.tk_popup(x, y)
    finally:
      menu.grab_release()

  def toggle_mode():
    nxt = "dark" if current_mode() == "light" else "light"
    set_theme(mode=nxt)

  ev_icons = {
      "standard": "✦",
      "winter": "❄",
      "easter": "✿",
      "may": "❀",
      "sept1": "❦",
  }

  def ev_label():
    ev = current_event()
    return f"{ev_icons[ev]} {EVENT_NAMES[ev]} ▾"

  def mode_label():
    return "☀ Светлая" if current_mode() == "light" else "☾ Тёмная"

  ev_btn = RoundedBtn(
      wrap, ev_label(), open_event_menu, variant="soft", size=size,
      padx=14, pady=7, radius=16, bg_key=bg_key,
  )  # fmt: skip
  ev_btn.pack(side="left", padx=(0, 8))

  mode_btn = RoundedBtn(
      wrap, mode_label(), toggle_mode, variant="soft", size=size,
      padx=14, pady=7, radius=16, bg_key=bg_key,
  )  # fmt: skip
  mode_btn.pack(side="left")

  def refresh():
    wrap.config(bg=T()[bg_key])
    ev_btn.set_text(ev_label())
    mode_btn.set_text(mode_label())
    ev_btn.refresh_theme()
    mode_btn.refresh_theme()

  return wrap, refresh


# ---------------------------------------------------------------------------
# Чайки, ивентовые костюмы, небо и сезонная погода
# ---------------------------------------------------------------------------
def oval_pts(cx, cy, rx, ry, steps=12):
  out = []
  for i in range(steps):
    ang = (2 * math.pi * i) / steps
    out.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
  return out


def draw_bird(cv, x, y, d, s, a, event="standard", tilt=0.0):
  pal = T()
  cos_t = math.cos(tilt)
  sin_t = math.sin(tilt)

  def pts(*pairs):
    out = []
    for px, py in pairs:
      rx = d * px * s
      ry = py * s
      if tilt:
        rx, ry = rx * cos_t - ry * sin_t, rx * sin_t + ry * cos_t
      out += [x + rx, y + ry]
    return out

  kw = {"tags": "bird", "state": "disabled"}
  outline = pal["BIRD_OUTLINE"]
  body_col = pal["BIRD_BODY"]
  wing_col = pal["BIRD_WING"]
  dark = "#111827"
  ty = -34 * a

  # Хвост
  cv.create_polygon(
      pts((-11, -1), (-30, -6), (-30, 5)),
      fill=body_col, outline=outline, width=1.5, **kw,
  )  # fmt: skip
  # Тело
  cv.create_polygon(
      pts(*oval_pts(-1.5, 0.5, 13.5, 5.5, 14)),
      smooth=True, fill=body_col, outline=outline, width=1.5, **kw,
  )  # fmt: skip
  # Голова
  cv.create_polygon(
      pts(*oval_pts(12.0, -6.5, 6.0, 5.5, 12)),
      smooth=True, fill=body_col, outline=outline, width=1.5, **kw,
  )  # fmt: skip
  # Клюв и пятнышко
  cv.create_polygon(
      pts((17, -8), (27, -6), (17, -3)),
      fill="#F59E0B", outline=outline, width=1, **kw,
  )  # fmt: skip
  cv.create_polygon(
      pts(*oval_pts(23.1, -5.4, 1.1, 1.0, 8)),
      smooth=True, fill="#DC2626", outline="", **kw,
  )  # fmt: skip
  # Глаз
  if tilt:
    cv.create_line(pts((11.5, -8.5), (14.5, -5.5)), fill=dark, width=1.6, **kw)
    cv.create_line(pts((14.5, -8.5), (11.5, -5.5)), fill=dark, width=1.6, **kw)
  else:
    cv.create_polygon(
        pts(*oval_pts(13.0, -7.0, 1.5, 1.5, 8)),
        smooth=True, fill=dark, outline="", **kw,
    )  # fmt: skip

  # Тематические аксессуары
  if event == "winter":
    # Пышный красный шарфик с бахромой
    cv.create_polygon(
        pts((4, -3), (12, -2), (10, 3), (2, 2)),
        fill="#E11D48", outline="#881337", width=1, **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts((4, -1), (-6, 6), (-4, 10), (7, 2)),
        fill="#E11D48", outline="#881337", width=1, **kw,
    )  # fmt: skip
    # Крупная новогодняя шапка Санты с белым отворотом и помпоном
    cv.create_polygon(
        pts((5, -11), (18, -10), (-1, -26)),
        fill="#E11D48", outline="#881337", width=1.2, **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts((4, -12), (19, -10.5), (18, -8), (3.5, -9.8)),
        fill="#FFFFFF", outline=outline, width=1, **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts(*oval_pts(-1.5, -26.0, 3.2, 3.2, 8)),
        smooth=True, fill="#FFFFFF", outline=outline, width=1, **kw,
    )  # fmt: skip

  elif event == "easter":
    # Длинные кроличьи ушки
    cv.create_polygon(
        pts((6, -11), (2, -30), (8, -30), (11, -12)),
        smooth=True, fill="#FFFFFF", outline=outline, width=1.2, **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts((6.8, -14), (4.2, -26), (7.5, -26), (9.5, -14)),
        smooth=True, fill="#F9A8D4", outline="", **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts((11, -11.5), (11, -29), (17, -28), (15.5, -11)),
        smooth=True, fill="#FFFFFF", outline=outline, width=1.2, **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts((12, -14), (12, -25.5), (15, -25), (14.2, -14)),
        smooth=True, fill="#F9A8D4", outline="", **kw,
    )  # fmt: skip
    # Яркий бантик и пасхальное яичко под лапкой
    cv.create_polygon(pts((8, 0), (4.5, -3), (4.5, 3)), fill="#EC4899", outline="", **kw)
    cv.create_polygon(pts((8, 0), (11.5, -3), (11.5, 3)), fill="#EC4899", outline="", **kw)
    cv.create_polygon(
        pts(*oval_pts(1.0, 9.0, 3.8, 4.8, 10)),
        smooth=True, fill="#FDE047", outline="#A855F7", width=1.2, **kw,
    )  # fmt: skip

  elif event == "may":
    # Лента выпускника через грудь + золотой «Последний звонок» + белый бант
    cv.create_polygon(
        pts((10, -2), (14, 1), (0, 6), (-4, 3)),
        fill="#DB2777", outline="#831843", width=1, **kw,
    )  # fmt: skip
    # Золотой колокольчик на груди
    cv.create_polygon(
        pts((9, 1.5), (12.5, 1.5), (14.5, 7), (7, 7)),
        fill="#FBBF24", outline="#B45309", width=1, **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts(*oval_pts(10.8, 7.6, 1.5, 1.5, 8)),
        smooth=True, fill="#F59E0B", outline="", **kw,
    )  # fmt: skip
    # Белый праздничный бантик с розовой серединкой на голове
    cv.create_polygon(pts((10, -13), (5, -18), (6, -11)), fill="#FFFFFF", outline=outline, width=1, **kw)
    cv.create_polygon(pts((10, -13), (15, -18), (14, -11)), fill="#FFFFFF", outline=outline, width=1, **kw)
    cv.create_polygon(
        pts(*oval_pts(10.0, -13.5, 2.0, 2.0, 8)),
        smooth=True, fill="#EC4899", outline="", **kw,
    )  # fmt: skip

  elif event == "sept1":
    # Академическая шапочка-конфедератка + золотая кисточка + очки + бабочка
    cv.create_polygon(
        pts((5, -11), (17.5, -11), (16.5, -16), (6.5, -16)),
        fill="#1E293B", outline="#0F172A", width=1, **kw,
    )  # fmt: skip
    cv.create_polygon(
        pts((-1, -16), (11.5, -20.5), (24, -16), (11.5, -13.5)),
        fill="#334155", outline="#0F172A", width=1.2, **kw,
    )  # fmt: skip
    cv.create_line(pts((11.5, -17), (1.5, -14.5), (0.5, -7)), fill="#FBBF24", width=2.2, **kw)
    cv.create_polygon(
        pts(*oval_pts(0.5, -6.5, 2.2, 2.6, 8)),
        smooth=True, fill="#F59E0B", outline="", **kw,
    )  # fmt: skip
    # Круглые золотые очки
    cv.create_polygon(
        pts(*oval_pts(13.2, -7.0, 3.2, 3.2, 12)),
        smooth=True, fill="", outline="#D97706", width=1.5, **kw,
    )  # fmt: skip
    # Красный галстук-бабочка
    cv.create_polygon(pts((9, 0.5), (5, -2.5), (5, 3.5)), fill="#DC2626", outline="", **kw)
    cv.create_polygon(pts((9, 0.5), (13, -2.5), (13, 3.5)), fill="#DC2626", outline="", **kw)

  # Крыло и кончик
  cv.create_polygon(
      pts((7, -3), (-3, ty * 0.5 - 3), (-20, ty), (-12, -3)),
      smooth=True, fill=wing_col, outline=outline, width=1.5, **kw,
  )  # fmt: skip
  cv.create_polygon(
      pts((-20, ty), (-13, 0.8 * ty - 1), (-15.5, 0.55 * ty - 1)),
      fill=dark, outline="", **kw,
  )  # fmt: skip


class SkyScene:
  """Общий движок неба, погоды, птичек и взрывов для любого Canvas."""

  def __init__(self, canvas, on_hit_count=None):
    self.cv = canvas
    self.on_hit_count = on_hit_count
    self.hits_count = 0
    self.birds = []
    self.explosions = []
    self.job = None
    self.spawn_job = None
    self.weather_event = None
    self.particles = []
    self.tick = 0
    self.stars = [
        (
            rng.uniform(0.03, 0.97),
            rng.uniform(0.04, 0.90),
            rng.uniform(1.1, 2.5),
            rng.uniform(0.0, 6.28),
        )
        for _ in range(32)
    ]
    self.clouds = [
        (0.14, 0.16, 1.0, 0.00022),
        (0.52, 0.11, 0.8, 0.00016),
        (0.84, 0.24, 1.1, 0.00019),
    ]
    self.frame_ms = 40

  def start(self, initial_bird_delay=True):
    if self.spawn_job is None:
      delay = rng.randint(2500, 6500) if initial_bird_delay else rng.randint(
          14000, 28000
      )
      self.spawn_job = root.after(delay, self._launch_flock)
    self.ensure_loop()

  def stop(self):
    for attr in ("job", "spawn_job"):
      j = getattr(self, attr)
      if j is not None:
        try:
          root.after_cancel(j)
        except tk.TclError:
          pass
        setattr(self, attr, None)
    self.birds.clear()
    self.explosions.clear()

  def ensure_loop(self):
    if self.job is None:
      self._animate()

  def _init_weather(self):
    ev = current_event()
    if self.weather_event == ev:
      return
    self.weather_event = ev
    self.particles.clear()
    if ev == "winter":
      for _ in range(42):
        self.particles.append({
            "nx": rng.random(),
            "ny": rng.random(),
            "vy": rng.uniform(0.0024, 0.0062),
            "vx": rng.uniform(-0.0008, 0.0008),
            "size": rng.uniform(3.5, 8.0),
            "phase": rng.uniform(0, 6.28),
            "kind": "star" if rng.random() < 0.55 else "dot",
        })
    elif ev == "easter":
      cols = ("#F472B6", "#FDE047", "#A78BFA", "#34D399", "#FB923C")
      for _ in range(30):
        self.particles.append({
            "nx": rng.random(),
            "ny": rng.random(),
            "vy": rng.uniform(0.0018, 0.0044),
            "vx": rng.uniform(-0.0010, 0.0014),
            "size": rng.uniform(5.0, 8.5),
            "phase": rng.uniform(0, 6.28),
            "color": rng.choice(cols),
            "kind": "egg" if rng.random() < 0.38 else "flower",
        })
    elif ev == "may":
      cols = ("#F9A8D4", "#FBCFE8", "#FFFFFF", "#F472B6")
      for _ in range(34):
        self.particles.append({
            "nx": rng.random(),
            "ny": rng.random(),
            "vy": rng.uniform(0.0018, 0.0046),
            "vx": rng.uniform(-0.0012, 0.0016),
            "size": rng.uniform(5.0, 8.5),
            "phase": rng.uniform(0, 6.28),
            "rot": rng.uniform(0, 6.28),
            "vrot": rng.uniform(-0.05, 0.05),
            "color": rng.choice(cols),
            "kind": "gold" if rng.random() < 0.25 else "blossom",
        })
    elif ev == "sept1":
      cols = ("#EA580C", "#D97706", "#DC2626", "#EAB308", "#B45309")
      for _ in range(28):
        self.particles.append({
            "nx": rng.random(),
            "ny": rng.random(),
            "vy": rng.uniform(0.0022, 0.0052),
            "vx": rng.uniform(-0.0014, 0.0018),
            "size": rng.uniform(7.0, 11.5),
            "phase": rng.uniform(0, 6.28),
            "rot": rng.uniform(0, 6.28),
            "vrot": rng.uniform(-0.08, 0.08),
            "color": rng.choice(cols),
        })

  def _draw_bell(self, cx, cy, s, ribbon_col="#E11D48"):
    kw = {"tags": "bg_deco", "state": "disabled"}
    # Золотой колокольчик с бантом
    self.cv.create_polygon(
        cx - 10 * s, cy - 10 * s, cx + 10 * s, cy - 10 * s,
        cx + 16 * s, cy + 12 * s, cx - 16 * s, cy + 12 * s,
        fill="#FBBF24", outline="#B45309", width=1.6, **kw,
    )  # fmt: skip
    self.cv.create_oval(
        cx - 10 * s, cy - 15 * s, cx + 10 * s, cy - 3 * s,
        fill="#FCD34D", outline="#B45309", width=1.4, **kw,
    )  # fmt: skip
    self.cv.create_oval(
        cx - 4 * s, cy + 10 * s, cx + 4 * s, cy + 17 * s,
        fill="#D97706", outline="", **kw,
    )  # fmt: skip
    # Бантик сверху
    self.cv.create_polygon(
        cx, cy - 14 * s, cx - 14 * s, cy - 22 * s, cx - 12 * s, cy - 10 * s,
        fill=ribbon_col, outline="", **kw,
    )  # fmt: skip
    self.cv.create_polygon(
        cx, cy - 14 * s, cx + 14 * s, cy - 22 * s, cx + 12 * s, cy - 10 * s,
        fill=ribbon_col, outline="", **kw,
    )  # fmt: skip
    self.cv.create_oval(
        cx - 3.5 * s, cy - 17 * s, cx + 3.5 * s, cy - 11 * s,
        fill=ribbon_col, outline="", **kw,
    )  # fmt: skip

  def _draw_bg_deco(self, w, h, top):
    self.cv.delete("bg_deco")
    pal = T()
    ev = current_event()
    dark = current_mode() == "dark"
    kw = {"tags": "bg_deco", "state": "disabled"}

    if dark:
      for nx, ny, rad, ph in self.stars:
        tw = 0.55 + 0.45 * math.sin(self.tick * 0.08 + ph)
        r = rad * tw
        sx, sy = nx * w, top + ny * h
        self.cv.create_oval(sx - r, sy - r, sx + r, sy + r, fill=pal["STAR"], outline="", **kw)
      mx, my = w - 68, top + 58
      self.cv.create_oval(mx - 30, my - 30, mx + 30, my + 30, fill=pal["AURORA"], outline="", **kw)
      self.cv.create_oval(mx - 22, my - 22, mx + 22, my + 22, fill=pal["MOON"], outline="", **kw)
      self.cv.create_oval(mx - 11, my - 26, mx + 29, my + 14, fill=pal["BG"], outline="", **kw)
    else:
      # Тёплое солнце для стандартной светлой и майской/пасхальной дневной темы
      if ev in ("standard", "may", "easter"):
        sx, sy = w - 66, top + 56
        self.cv.create_oval(sx - 34, sy - 34, sx + 34, sy + 34, fill="#FEF3C7", outline="", **kw)
        self.cv.create_oval(sx - 22, sy - 22, sx + 22, sy + 22, fill="#FDE047", outline="", **kw)
      new_clouds = []
      for cx, cy, cs, sp in self.clouds:
        cx = (cx + sp) % 1.15
        new_clouds.append((cx, cy, cs, sp))
        px = (cx - 0.07) * w
        py = top + cy * h
        for dx, dy, rx, ry in (
            (0, 0, 48, 20), (-30, 7, 30, 14), (32, 7, 32, 14), (6, -10, 32, 16)
        ):
          self.cv.create_oval(
              px + dx - rx * cs, py + dy - ry * cs,
              px + dx + rx * cs, py + dy + ry * cs,
              fill=pal["CLOUD"], outline="", **kw,
          )  # fmt: skip
      self.clouds = new_clouds

    # Выраженная сезонная атрибутика по периметру
    if ev == "winter":
      # Сугробы внизу окна + ёлочка в левом углу + яркая гирлянда с ореолами
      bot = top + h
      snow_fill = "#132945" if dark else "#FFFFFF"
      snow_fill2 = "#193558" if dark else "#F0F9FF"
      self.cv.create_oval(-60, bot - 42, w * 0.45, bot + 50, fill=snow_fill2, outline="", **kw)
      self.cv.create_oval(w * 0.35, bot - 36, w * 0.82, bot + 50, fill=snow_fill, outline="", **kw)
      self.cv.create_oval(w * 0.65, bot - 46, w + 70, bot + 50, fill=snow_fill2, outline="", **kw)
      # Новогодняя ёлочка в нижнем левом углу
      tx, ty = 46, bot - 16
      for dy, tw in ((0, 26), (-22, 21), (-42, 15)):
        self.cv.create_polygon(
            tx - tw, ty + dy, tx + tw, ty + dy, tx, ty + dy - 28,
            fill="#15803D" if not dark else "#059669", outline="", **kw,
        )  # fmt: skip
      self.cv.create_polygon(
          tx, ty - 76, tx - 5, ty - 66, tx + 5, ty - 66, fill="#FBBF24", outline="", **kw
      )
      bulb_cols = ("#EF4444", "#FBBF24", "#22C55E", "#38BDF8", "#EC4899")
      step = 46
      pts = []
      for gx in range(0, int(w) + step, step):
        gy = top + 6 + (6 if (gx // step) % 2 else 0)
        pts += [gx, gy]
      if len(pts) >= 4:
        self.cv.create_line(pts, smooth=True, fill=pal["BORDER"], width=2, **kw)
      for idx, gx in enumerate(range(23, int(w), step)):
        gy = top + 11 + (4 if idx % 2 else 0)
        glow = 4.8 + 1.0 * math.sin(self.tick * 0.14 + idx)
        col = bulb_cols[idx % len(bulb_cols)]
        self.cv.create_oval(gx - glow * 1.8, gy - glow * 1.8, gx + glow * 1.8, gy + glow * 1.8, fill=pal["AURORA"], outline="", **kw)
        self.cv.create_oval(gx - glow, gy - glow, gx + glow, gy + glow, fill=col, outline="", **kw)

    elif ev == "easter":
      # Гирлянда из пасхальных яиц сверху + весенняя лужайка с яйцами внизу
      egg_cols = ("#F472B6", "#FBBF24", "#A78BFA", "#34D399", "#38BDF8")
      step = 60
      pts = []
      for gx in range(0, int(w) + step, step):
        pts += [gx, top + 6 + (6 if (gx // step) % 2 else 0)]
      if len(pts) >= 4:
        self.cv.create_line(pts, smooth=True, fill=pal["BORDER"], width=1.8, **kw)
      for idx, gx in enumerate(range(30, int(w), step)):
        gy = top + 14 + (4 if idx % 2 else 0)
        ec = egg_cols[idx % len(egg_cols)]
        self.cv.create_oval(gx - 6, gy - 8, gx + 6, gy + 8, fill=ec, outline="#FFFFFF", width=1, **kw)
        self.cv.create_line(gx - 5, gy, gx + 5, gy, fill="#FFFFFF", width=1.5, **kw)
      bot = top + h
      meadow = "#143524" if dark else "#BBF7D0"
      self.cv.create_oval(-60, bot - 36, w + 60, bot + 55, fill=meadow, outline="", **kw)
      for ex, ec1, ec2 in ((44, "#F472B6", "#FDE047"), (66, "#A78BFA", "#FFFFFF"), (w - 48, "#38BDF8", "#FDE047")):
        self.cv.create_oval(ex - 11, bot - 30, ex + 11, bot - 4, fill=ec1, outline="#FFFFFF", width=1.2, **kw)
        self.cv.create_line(ex - 9, bot - 17, ex + 9, bot - 17, fill=ec2, width=2.2, **kw)

    elif ev == "may":
      # Праздничные треугольные флажки сверху + цветущая ветка + Последний звонок
      flag_cols = ("#EC4899", "#FBBF24", "#38BDF8", "#A78BFA", "#34D399")
      step = 44
      self.cv.create_line(0, top + 5, w, top + 5, fill=pal["BORDER"], width=1.8, **kw)
      for idx, fx in enumerate(range(14, int(w), step)):
        self.cv.create_polygon(
            fx, top + 5, fx + 24, top + 5, fx + 12, top + 24,
            fill=flag_cols[idx % len(flag_cols)], outline="", **kw,
        )  # fmt: skip
      # Цветущая ветка сакуры/яблони в нижнем левом углу
      bot = top + h
      self.cv.create_line(0, bot - 18, 95, bot - 64, 155, bot - 78, fill="#78350F", width=4, smooth=True, **kw)
      for bx, by in ((42, bot - 40), (78, bot - 56), (116, bot - 68), (146, bot - 78)):
        self.cv.create_oval(bx - 8, by - 8, bx + 8, by + 8, fill="#F9A8D4", outline="", **kw)
        self.cv.create_oval(bx - 3, by - 3, bx + 3, by + 3, fill="#FDE047", outline="", **kw)
      # Золотой «Последний звонок» в правом верхнем углу
      self._draw_bell(w - 44, top + 54, 1.15, ribbon_col="#DB2777")

    elif ev == "sept1":
      # Школьный звонок + осенняя гирлянда из листьев + осенний ковёр внизу
      step = 64
      leaf_cols = ("#EA580C", "#D97706", "#DC2626", "#EAB308")
      self.cv.create_line(0, top + 6, w, top + 6, fill=pal["BORDER"], width=1.5, **kw)
      for idx, lx in enumerate(range(28, int(w) - 70, step)):
        col = leaf_cols[idx % len(leaf_cols)]
        ly = top + 15
        self.cv.create_polygon(lx, ly - 8, lx + 8, ly, lx, ly + 9, lx - 8, ly, fill=col, outline="", **kw)
      self._draw_bell(w - 46, top + 54, 1.2, ribbon_col="#DC2626")
      bot = top + h
      ground = "#362216" if dark else "#FDE68A"
      self.cv.create_oval(-60, bot - 30, w + 60, bot + 55, fill=ground, outline="", **kw)
      # Осенний карандаш-декор в левом нижнем углу
      self.cv.create_polygon(18, bot - 18, 96, bot - 42, 100, bot - 30, 22, bot - 6, fill="#F59E0B", outline="#92400E", width=1, **kw)
      self.cv.create_polygon(96, bot - 42, 114, bot - 41, 100, bot - 30, fill="#FDE68A", outline="#92400E", width=1, **kw)

  def _draw_weather(self, w, h, top):
    self.cv.delete("fx_back")
    ev = current_event()
    if ev == "standard":
      return
    dark = current_mode() == "dark"
    kw = {"tags": "fx_back", "state": "disabled"}
    for p in self.particles:
      p["ny"] += p["vy"]
      p["nx"] = (p["nx"] + p["vx"] + math.sin(self.tick * 0.04 + p["phase"]) * 0.0007) % 1.0
      if p["ny"] > 1.04:
        p["ny"] = -0.04
        p["nx"] = rng.random()
      px = p["nx"] * w
      py = top + p["ny"] * h
      s = p["size"]

      if ev == "winter":
        col = "#E0F2FE" if dark else "#FFFFFF"
        if p["kind"] == "star":
          for ang_deg in (0, 60, 120):
            rad = math.radians(ang_deg + self.tick * 0.6)
            dx, dy = math.cos(rad) * s, math.sin(rad) * s
            self.cv.create_line(px - dx, py - dy, px + dx, py + dy, fill=col, width=1.6, **kw)
            # Веточки на лучах снежинки
            for sign in (-1, 1):
              bx, by = px + sign * dx * 0.55, py + sign * dy * 0.55
              for side in (-0.5, 0.5):
                ar = rad + side
                self.cv.create_line(
                    bx, by, bx - sign * math.cos(ar) * s * 0.32,
                    by - sign * math.sin(ar) * s * 0.32,
                    fill=col, width=1.2, **kw,
                )  # fmt: skip
        else:
          self.cv.create_oval(px - s * 0.45, py - s * 0.45, px + s * 0.45, py + s * 0.45, fill=col, outline="", **kw)

      elif ev == "easter":
        if p["kind"] == "egg":
          self.cv.create_oval(px - s * 0.65, py - s * 0.85, px + s * 0.65, py + s * 0.85, fill=p["color"], outline="#FFFFFF", width=1, **kw)
          self.cv.create_line(px - s * 0.55, py, px + s * 0.55, py, fill="#FFFFFF", width=1.5, **kw)
        else:
          # 5-лепестковый цветок
          for k in range(5):
            ang = p["phase"] + self.tick * 0.03 + k * (2 * math.pi / 5)
            fx, fy = px + math.cos(ang) * s * 0.55, py + math.sin(ang) * s * 0.55
            self.cv.create_oval(fx - s * 0.38, fy - s * 0.38, fx + s * 0.38, fy + s * 0.38, fill=p["color"], outline="", **kw)
          self.cv.create_oval(px - s * 0.25, py - s * 0.25, px + s * 0.25, py + s * 0.25, fill="#FDE047", outline="", **kw)

      elif ev == "may":
        p["rot"] += p["vrot"]
        if p["kind"] == "gold":
          # Золотая звёздочка-конфетти
          r1, r2 = s * 0.9, s * 0.35
          pts = []
          for k in range(8):
            ang = p["rot"] + k * (math.pi / 4)
            rr = r1 if k % 2 == 0 else r2
            pts += [px + math.cos(ang) * rr, py + math.sin(ang) * rr]
          self.cv.create_polygon(pts, fill="#FBBF24", outline="", **kw)
        else:
          # Цветок сакуры / яблони
          for k in range(5):
            ang = p["rot"] + k * (2 * math.pi / 5)
            fx, fy = px + math.cos(ang) * s * 0.55, py + math.sin(ang) * s * 0.55
            self.cv.create_oval(fx - s * 0.4, fy - s * 0.4, fx + s * 0.4, fy + s * 0.4, fill=p["color"], outline="", **kw)
          self.cv.create_oval(px - s * 0.26, py - s * 0.26, px + s * 0.26, py + s * 0.26, fill="#FDE047", outline="", **kw)

      elif ev == "sept1":
        p["rot"] += p["vrot"]
        c, sn = math.cos(p["rot"]), math.sin(p["rot"])
        pts = []
        for lx, ly in (
            (0, -s), (s * 0.25, -s * 0.45), (s * 0.85, -s * 0.35),
            (s * 0.45, s * 0.1), (s * 0.65, s * 0.6), (s * 0.12, s * 0.4),
            (0, s * 0.85), (-s * 0.12, s * 0.4), (-s * 0.65, s * 0.6),
            (-s * 0.45, s * 0.1), (-s * 0.85, -s * 0.35), (-s * 0.25, -s * 0.45),
        ):
          pts += [px + lx * c - ly * sn, py + lx * sn + ly * c]
        self.cv.create_polygon(pts, fill=p["color"], outline="", **kw)

  def _spawn_explosion(self, x, y, scale):
    pal = T()
    ev = current_event()
    extra = {
        "standard": ("#F59E0B", "#DC2626", "#60A5FA"),
        "winter": ("#38BDF8", "#E11D48", "#FFFFFF"),
        "easter": ("#F9A8D4", "#FDE047", "#C4B5FD"),
        "may": ("#EC4899", "#FBBF24", "#F9A8D4"),
        "sept1": ("#F59E0B", "#DC2626", "#FBBF24"),
    }[ev]
    cols = (pal["BIRD_BODY"], pal["BIRD_WING"], *extra)
    for _ in range(22):
      ang = rng.uniform(0, 2 * math.pi)
      spd = rng.uniform(2.5, 8.8) * scale
      self.explosions.append({
          "kind": "part",
          "x": x,
          "y": y,
          "vx": math.cos(ang) * spd,
          "vy": math.sin(ang) * spd - 1.5,
          "r": rng.uniform(3.0, 6.5) * scale,
          "color": rng.choice(cols),
          "life": rng.randint(16, 26),
      })
    self.explosions.append({
        "kind": "text",
        "x": x,
        "y": y - 8,
        "vy": -1.6,
        "text": rng.choice(("ДВА!", "ПОЛУЧАЙ!", "БАХ!", "ПУФ!", "БДЫЩ!", "НА!")),
        "color": pal["ORANGE"],
        "life": 22,
    })

  def _spawn_feathers(self, x, y, count=3):
    pal = T()
    for _ in range(count):
      self.explosions.append({
          "kind": "part",
          "x": x + rng.uniform(-10, 10),
          "y": y + rng.uniform(-6, 6),
          "vx": rng.uniform(-1.5, 1.5),
          "vy": rng.uniform(-0.8, 0.5),
          "r": rng.uniform(2.5, 4.5),
          "color": pal["BIRD_BODY"],
          "life": rng.randint(18, 28),
      })

  def _draw_explosions(self):
    self.cv.delete("fx_front")
    alive = []
    for fx in self.explosions:
      fx["life"] -= 1
      if fx["life"] <= 0:
        continue
      fx["x"] += fx.get("vx", 0.0)
      fx["y"] += fx["vy"]
      if fx["kind"] == "part":
        fx["vy"] += 0.25
        fx["vx"] *= 0.96
        r = max(1.0, fx["r"] * (fx["life"] / 24.0))
        self.cv.create_oval(
            fx["x"] - r, fx["y"] - r, fx["x"] + r, fx["y"] + r,
            fill=fx["color"], outline="", tags="fx_front", state="disabled",
        )  # fmt: skip
      else:
        self.cv.create_text(
            fx["x"], fx["y"], text=fx["text"], fill=fx["color"],
            font=F(13, "bold"), tags="fx_front", state="disabled",
        )  # fmt: skip
      alive.append(fx)
    self.explosions[:] = alive

  def find_bird_hit(self, x, y):
    for b in reversed(self.birds):
      bx, by = b["x"], b.get("y_cur")
      if by is None:
        continue
      rad = 38 * b["scale"]
      if abs(x - bx) <= rad and abs(y - by) <= rad:
        return b
    return None

  def hit_bird(self, b):
    bx, by = b["x"], b.get("y_cur", b["base"])
    if b["state"] == "flying":
      self.hits_count += 1
      if self.on_hit_count:
        self.on_hit_count(self.hits_count)
    if b["state"] == "flying" and rng.random() < 0.5:
      b["state"] = "falling"
      b["vy"] = rng.uniform(1.6, 2.3)
      b["vx"] = b["d"] * b["speed"] * 0.35
      b["tilt"] = 0.25 * b["d"]
      b["rot_speed"] = rng.uniform(0.06, 0.11) * b["d"]
      self._spawn_feathers(bx, by, count=4)
    else:
      if b in self.birds:
        self.birds.remove(b)
      self._spawn_explosion(bx, by, b["scale"])
    self.ensure_loop()

  def _launch_flock(self):
    self.spawn_job = None
    try:
      if not self.cv.winfo_exists():
        return
      w = max(self.cv.winfo_width(), 400)
      h = max(self.cv.winfo_height(), 300)
    except tk.TclError:
      return
    n = rng.choices((1, 2, 3, 4), weights=(55, 22, 15, 8))[0]
    d = rng.choice((1, -1))
    speed0 = rng.uniform(4.5, 7.0)
    base0 = rng.uniform(0.12, 0.68) * h
    lead = 0.0
    for i in range(n):
      if i:
        lead += rng.uniform(60, 140)
      self.birds.append({
          "state": "flying",
          "d": d,
          "x": (-60.0 - lead) if d == 1 else (w + 60.0 + lead),
          "base": max(30.0, min(h - 30.0, base0 + rng.uniform(-50, 50))),
          "y_cur": None,
          "speed": speed0 + rng.uniform(-0.6, 0.6),
          "scale": rng.uniform(0.75, 1.0),
          "phase": rng.uniform(0, 6.28),
          "t": rng.randint(0, 100),
          "vy": 0.0,
          "vx": 0.0,
          "tilt": 0.0,
          "rot_speed": 0.0,
      })
    self.ensure_loop()

  def _animate(self):
    try:
      if not self.cv.winfo_exists():
        return
      self.job = None
      self.tick += 1
      self._init_weather()
      w = max(self.cv.winfo_width(), 1)
      h = max(self.cv.winfo_height(), 300)
      top = self.cv.canvasy(0)

      self._draw_bg_deco(w, h, top)
      self._draw_weather(w, h, top)

      self.cv.delete("bird")
      ev = current_event()
      alive = []
      for b in self.birds:
        b["t"] += 1
        if b["state"] == "flying":
          b["x"] += b["d"] * b["speed"]
          b["phase"] += 0.4
          if (b["d"] == 1 and b["x"] > w + 130) or (
              b["d"] == -1 and b["x"] < -130
          ):
            continue
          y = top + b["base"] + math.sin(b["t"] * 0.06) * 14
          wing_a = math.sin(b["phase"])
        else:
          b["base"] += b["vy"]
          b["vy"] = min(3.2, b["vy"] + 0.02)
          b["vx"] *= 0.97
          b["x"] += b["vx"] + math.sin(b["t"] * 0.16) * 1.4
          b["tilt"] += b["rot_speed"]
          b["phase"] += 0.15
          if b["base"] > h + 70:
            continue
          if rng.random() < 0.08:
            self._spawn_feathers(b["x"], top + b["base"], count=1)
          y = top + b["base"]
          wing_a = 0.25 * math.sin(b["phase"])

        b["y_cur"] = y
        draw_bird(
            self.cv, b["x"], y, b["d"], b["scale"], wing_a, event=ev,
            tilt=b["tilt"],
        )  # fmt: skip
        alive.append(b)
      self.birds = alive
      if not alive and self.spawn_job is None:
        delay = rng.randint(14000, 28000)
        self.spawn_job = root.after(delay, self._launch_flock)

      self._draw_explosions()
      self.cv.tag_lower("fx_back")
      self.cv.tag_lower("bg_deco")
      self.cv.tag_raise("bird")
      self.cv.tag_raise("fx_front")

      self.job = root.after(self.frame_ms, self._animate)
    except tk.TclError:
      return


# ---------------------------------------------------------------------------
# Внутриоконные модальные окна (единый современный стиль)
# ---------------------------------------------------------------------------
def close_top_modal():
  if _active_modals:
    m = _active_modals.pop()
    try:
      m["destroy"]()
    except tk.TclError:
      pass


def open_modal_card(title, subtitle="", accent_key="PRIMARY", width=520):
  """Создаёт элегантную плавающую карточку по центру главного окна."""
  pal = T()
  outer = tk.Frame(
      root, bg=pal["SHADOW"], highlightbackground=pal["BORDER"],
      highlightthickness=2,
  )  # fmt: skip
  card = tk.Frame(outer, bg=pal["CARD"])
  card.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 4))

  top_accent = tk.Frame(card, height=6, bg=pal[accent_key])
  top_accent.pack(fill="x")

  head = tk.Frame(card, bg=pal["CARD"])
  head.pack(fill="x", padx=28, pady=(20, 8))
  lbl_title = tk.Label(
      head, text=title, bg=pal["CARD"], fg=pal["TEXT"], font=F(18, "bold"),
      anchor="w",
  )  # fmt: skip
  lbl_title.pack(fill="x")
  lbl_sub = None
  if subtitle:
    lbl_sub = tk.Label(
        head, text=subtitle, bg=pal["CARD"], fg=pal["MUTED"], font=F(11),
        anchor="w",
    )  # fmt: skip
    lbl_sub.pack(fill="x", pady=(2, 0))

  body = tk.Frame(card, bg=pal["CARD"], width=width)
  body.pack(fill="both", expand=True, padx=28, pady=(6, 24))

  entry_obj = {"outer": outer, "destroy": None, "refreshers": []}

  def destroy():
    if entry_obj in _active_modals:
      _active_modals.remove(entry_obj)
    try:
      outer.destroy()
    except tk.TclError:
      pass

  entry_obj["destroy"] = destroy
  _active_modals.append(entry_obj)

  def refresh_modal():
    pn = T()
    outer.config(bg=pn["SHADOW"], highlightbackground=pn["BORDER"])
    card.config(bg=pn["CARD"])
    top_accent.config(bg=pn[accent_key])
    head.config(bg=pn["CARD"])
    lbl_title.config(bg=pn["CARD"], fg=pn["TEXT"])
    if lbl_sub is not None:
      lbl_sub.config(bg=pn["CARD"], fg=pn["MUTED"])
    body.config(bg=pn["CARD"])
    for fn in entry_obj["refreshers"]:
      fn()

  register_theme_listener(outer, refresh_modal)
  outer.place(relx=0.5, rely=0.5, anchor="center")
  outer.lift()
  return entry_obj, body, destroy


def show_alert(title, message, variant="info"):
  accent = "DANGER" if variant == "error" else (
      "ORANGE" if variant == "warning" else "PRIMARY"
  )
  modal, body, close = open_modal_card(title, accent_key=accent, width=440)
  lbl = tk.Label(
      body, text=message, bg=T()["CARD"], fg=T()["TEXT"], font=F(12),
      justify="left", wraplength=420, anchor="w",
  )  # fmt: skip
  lbl.pack(fill="x", pady=(4, 20))
  btn = RoundedBtn(body, "Понятно", close, variant="primary", size=11, padx=22)
  btn.pack(side="right")

  def ref():
    lbl.config(bg=T()["CARD"], fg=T()["TEXT"])
    btn.refresh_theme()

  modal["refreshers"].append(ref)


def show_confirm(title, message, on_yes, yes_text="Подтвердить", danger=False):
  modal, body, close = open_modal_card(
      title, accent_key="DANGER" if danger else "PRIMARY", width=460
  )
  lbl = tk.Label(
      body, text=message, bg=T()["CARD"], fg=T()["TEXT"], font=F(12),
      justify="left", wraplength=440, anchor="w",
  )  # fmt: skip
  lbl.pack(fill="x", pady=(4, 22))
  row = tk.Frame(body, bg=T()["CARD"])
  row.pack(fill="x")

  def confirm():
    close()
    on_yes()

  b_yes = RoundedBtn(
      row, yes_text, confirm, variant="danger" if danger else "primary",
      size=11, padx=20,
  )  # fmt: skip
  b_yes.pack(side="right", padx=(10, 0))
  b_no = RoundedBtn(row, "Отмена", close, variant="soft", size=11, padx=18)
  b_no.pack(side="right")

  def ref():
    lbl.config(bg=T()["CARD"], fg=T()["TEXT"])
    row.config(bg=T()["CARD"])
    b_yes.refresh_theme()
    b_no.refresh_theme()

  modal["refreshers"].append(ref)


def show_guest_modal():
  modal, body, close = open_modal_card(
      "Случайное число",
      "Быстрый генератор в заданном диапазоне",
      accent_key="VIOLET",
      width=440,
  )
  pal = T()
  grid = tk.Frame(body, bg=pal["CARD"])
  grid.pack(fill="x", pady=(6, 16))

  col1 = tk.Frame(grid, bg=pal["CARD"])
  col1.pack(side="left", fill="x", expand=True, padx=(0, 8))
  l1 = tk.Label(col1, text="ОТ", bg=pal["CARD"], fg=pal["MUTED"], font=F(10, "bold"), anchor="w")
  l1.pack(fill="x", pady=(0, 4))
  ent_from = ModernEntry(col1, size=15, justify="center")
  ent_from.pack(fill="x")

  col2 = tk.Frame(grid, bg=pal["CARD"])
  col2.pack(side="left", fill="x", expand=True, padx=(8, 0))
  l2 = tk.Label(col2, text="ДО", bg=pal["CARD"], fg=pal["MUTED"], font=F(10, "bold"), anchor="w")
  l2.pack(fill="x", pady=(0, 4))
  ent_to = ModernEntry(col2, size=15, justify="center")
  ent_to.pack(fill="x")

  res_box = tk.Frame(
      body, bg=pal["CHIP_BG"], highlightbackground=pal["BORDER"],
      highlightthickness=1,
  )  # fmt: skip
  res_box.pack(fill="x", pady=(4, 18))
  res_cap = tk.Label(
      res_box, text="Результат появится здесь", bg=pal["CHIP_BG"],
      fg=pal["MUTED"], font=F(11, "bold"),
  )  # fmt: skip
  res_cap.pack(pady=(12, 2))
  res_num = tk.Label(
      res_box, text="—", bg=pal["CHIP_BG"], fg=pal["PRIMARY"],
      font=F(44, "bold"),
  )  # fmt: skip
  res_num.pack(pady=(0, 12))

  def generate():
    try:
      a = int(ent_from.get())
      b = int(ent_to.get())
      if a > b:
        res_cap.config(text="'ОТ' не может быть больше 'ДО'", fg=T()["DANGER"])
        res_num.config(text="!")
        return
    except ValueError:
      res_cap.config(text="Введите целые числа", fg=T()["DANGER"])
      res_num.config(text="!")
      return
    chosen = rng.randint(a, b)
    res_cap.config(text=f"Выпало число ({a}–{b}):", fg=T()["MUTED"])
    res_num.config(text=str(chosen), fg=T()["PRIMARY"])

  btns = tk.Frame(body, bg=pal["CARD"])
  btns.pack(fill="x")
  b_gen = RoundedBtn(
      btns, "Сгенерировать", generate, variant="primary", size=11, padx=22
  )
  b_gen.pack(side="right", padx=(10, 0))
  b_cls = RoundedBtn(btns, "Закрыть", close, variant="soft", size=11, padx=18)
  b_cls.pack(side="right")

  def ref():
    pn = T()
    grid.config(bg=pn["CARD"])
    col1.config(bg=pn["CARD"])
    col2.config(bg=pn["CARD"])
    l1.config(bg=pn["CARD"], fg=pn["MUTED"])
    l2.config(bg=pn["CARD"], fg=pn["MUTED"])
    ent_from.refresh_theme()
    ent_to.refresh_theme()
    res_box.config(bg=pn["CHIP_BG"], highlightbackground=pn["BORDER"])
    res_cap.config(bg=pn["CHIP_BG"], fg=pn["MUTED"])
    res_num.config(bg=pn["CHIP_BG"], fg=pn["PRIMARY"])
    btns.config(bg=pn["CARD"])
    b_gen.refresh_theme()
    b_cls.refresh_theme()

  modal["refreshers"].append(ref)
  ent_from.bind("<Return>", lambda e: ent_to.focus_set())
  ent_to.bind("<Return>", lambda e: generate())
  ent_from.focus_set()


# ---------------------------------------------------------------------------
# Единый контейнер приложения: Авторизация <-> Рабочий кабинет
# ---------------------------------------------------------------------------
app_container = tk.Frame(root, bg=T()["BG"])
app_container.pack(fill="both", expand=True)

center_win(root, 1240, 790)
root.minsize(min(960, root.winfo_screenwidth() - 40), 600)
root.resizable(True, True)
root.deiconify()


def clear_container():
  _active_modals.clear()
  for child in app_container.winfo_children():
    child.destroy()


# ---------------------------------------------------------------------------
# Экран 1: Современная авторизация на фоне живого неба
# ---------------------------------------------------------------------------
def show_login_screen():
  clear_container()
  pal = T()

  sky_cv = tk.Canvas(app_container, bg=pal["BG"], highlightthickness=0, bd=0)
  sky_cv.pack(fill="both", expand=True)
  scene = SkyScene(sky_cv)
  scene.start(initial_bird_delay=True)

  def on_sky_press(e):
    if _active_modals:
      return
    b = scene.find_bird_hit(sky_cv.canvasx(e.x), sky_cv.canvasy(e.y))
    if b is not None:
      scene.hit_bird(b)

  sky_cv.bind("<ButtonPress-1>", on_sky_press)

  # Верхняя плавающая панель тем
  top_bar = tk.Frame(sky_cv, bg=pal["BG"])
  top_bar.place(relx=1.0, rely=0.0, x=-24, y=20, anchor="ne")
  t_bar, refresh_t_bar = make_theme_bar(top_bar, bg_key="BG", size=10)
  t_bar.pack()

  # Центральная карточка авторизации с мягкой тенью
  outer = tk.Frame(
      sky_cv, bg=pal["SHADOW"], highlightbackground=pal["BORDER"],
      highlightthickness=2,
  )  # fmt: skip
  outer.place(relx=0.5, rely=0.5, anchor="center")
  card = tk.Frame(outer, bg=pal["CARD"], width=440)
  card.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 4))

  accent = tk.Frame(card, height=6, bg=pal["PRIMARY"])
  accent.pack(fill="x")

  inner = tk.Frame(card, bg=pal["CARD"])
  inner.pack(fill="both", expand=True, padx=38, pady=(28, 32))

  # Значок-логотип
  badge = tk.Frame(inner, bg=pal["PRIMARY_SOFT"])
  badge.pack(anchor="w", pady=(0, 12))
  badge_lbl = tk.Label(
      badge, text="  RandGen4  ",
      bg=pal["PRIMARY_SOFT"], fg=pal["PRIMARY"], font=F(10, "bold"), pady=4,
  )  # fmt: skip
  badge_lbl.pack()

  lbl_hello = tk.Label(
      inner, text="Добро пожаловать", bg=pal["CARD"], fg=pal["TEXT"],
      font=F(23, "bold"), anchor="w",
  )  # fmt: skip
  lbl_hello.pack(fill="x")
  lbl_sub = tk.Label(
      inner, text="Войдите или создайте новый профиль класса",
      bg=pal["CARD"], fg=pal["MUTED"], font=F(11), anchor="w",
  )  # fmt: skip
  lbl_sub.pack(fill="x", pady=(2, 22))

  lbl_n = tk.Label(
      inner, text="Имя пользователя", bg=pal["CARD"], fg=pal["MUTED"],
      font=F(10, "bold"), anchor="w",
  )  # fmt: skip
  lbl_n.pack(fill="x", pady=(0, 4))
  ent_name = ModernEntry(inner, size=12, placeholder="Например, admin")
  ent_name.pack(fill="x", pady=(0, 14))

  lbl_p = tk.Label(
      inner, text="Пароль", bg=pal["CARD"], fg=pal["MUTED"],
      font=F(10, "bold"), anchor="w",
  )  # fmt: skip
  lbl_p.pack(fill="x", pady=(0, 4))
  ent_pass = ModernEntry(inner, size=12, is_password=True, placeholder="Введите пароль")
  ent_pass.pack(fill="x", pady=(0, 22))

  def try_login():
    if _active_modals:
      return
    name = ent_name.get().strip()
    pwd = ent_pass.get().strip()
    if not name or not pwd:
      show_alert("Внимание", "Заполните имя и пароль.", variant="warning")
      return
    if name in app_settings["users"]:
      urec = app_settings["users"][name]
      if not verify_password(pwd, urec["auth_salt"], urec["pwd_hash"]):
        show_alert("Ошибка входа", "Неверный пароль.", variant="error")
        return
      enc_salt = base64.b64decode(urec["enc_salt"].encode("ascii"))
      enc_key = derive_key_bytes(pwd, enc_salt, 32)
      try:
        profile_data = load_encrypted_profile(name, urec["profile_id"], enc_key)
      except (InvalidTag, OSError, json.JSONDecodeError, ValueError):
        show_alert(
            "Ошибка безопасности",
            "Файл профиля повреждён или был изменён извне. Расшифровка невозможна.",
            variant="error",
        )
        return
      active_session["name"] = name
      active_session["profile_id"] = urec["profile_id"]
      active_session["enc_key"] = enc_key
      active_session["data"] = profile_data
      scene.stop()
      show_workspace(name)
    else:
      def do_register():
        payload = {
            "classes": {},
            "round_counter": 0,
            "class_rounds": {},
            "nobody_configs": {},
        }
        enc_key = create_user_in_storage(app_settings, name, pwd, payload)
        active_session["name"] = name
        active_session["profile_id"] = app_settings["users"][name]["profile_id"]
        active_session["enc_key"] = enc_key
        active_session["data"] = payload
        scene.stop()
        show_workspace(name)

      show_confirm(
          "Новый пользователь",
          f"Профиль «{name}» не найден.\nСоздать новый профиль с указанным паролем?",
          do_register,
          yes_text="Зарегистрироваться",
      )

  btn_login = RoundedBtn(
      inner, "Войти в кабинет", try_login, variant="primary", size=12,
      pady=11, min_width=360, expand_x=True,
  )  # fmt: skip
  btn_login.pack(fill="x", pady=(0, 10))

  btn_guest = RoundedBtn(
      inner, "Случайное число (гостевой режим)",
      lambda: None if _active_modals else show_guest_modal(),
      variant="soft", size=11, pady=10, min_width=360, expand_x=True,
  )  # fmt: skip
  btn_guest.pack(fill="x")

  def refresh_login():
    pn = T()
    root.config(bg=pn["BG"])
    app_container.config(bg=pn["BG"])
    sky_cv.config(bg=pn["BG"])
    top_bar.config(bg=pn["BG"])
    refresh_t_bar()
    outer.config(bg=pn["SHADOW"], highlightbackground=pn["BORDER"])
    card.config(bg=pn["CARD"])
    accent.config(bg=pn["PRIMARY"])
    inner.config(bg=pn["CARD"])
    badge.config(bg=pn["PRIMARY_SOFT"])
    badge_lbl.config(bg=pn["PRIMARY_SOFT"], fg=pn["PRIMARY"])
    lbl_hello.config(bg=pn["CARD"], fg=pn["TEXT"])
    lbl_sub.config(bg=pn["CARD"], fg=pn["MUTED"])
    lbl_n.config(bg=pn["CARD"], fg=pn["MUTED"])
    lbl_p.config(bg=pn["CARD"], fg=pn["MUTED"])
    ent_name.refresh_theme()
    ent_pass.refresh_theme()
    btn_login.refresh_theme()
    btn_guest.refresh_theme()

  register_theme_listener(sky_cv, refresh_login)
  sky_cv.bind("<Destroy>", lambda e: scene.stop() if e.widget is sky_cv else None)

  ent_name.bind("<Return>", lambda e: ent_pass.focus_set())
  ent_pass.bind("<Return>", lambda e: try_login())
  ent_name.focus_set()


# ---------------------------------------------------------------------------
# Экран 2: Рабочий кабинет (Сайдбар классов + Живой список учеников)
# ---------------------------------------------------------------------------
def show_workspace(user_name):
  clear_container()
  pal = T()
  user_data = active_session["data"]
  user_classes = user_data["classes"]
  user_nobody = user_data.setdefault("nobody_configs", {})

  state = {
      "class": sorted(user_classes.keys())[0] if user_classes else None,
      "search": "",
      "equal_chances": tk.BooleanVar(value=False),
  }

  # Каркас: слева сайдбар (268px), справа рабочая область
  shell = tk.Frame(app_container, bg=pal["BG"])
  shell.pack(fill="both", expand=True)

  sidebar = tk.Frame(shell, bg=pal["SURFACE"], width=270)
  sidebar.pack(side="left", fill="y")
  sidebar.pack_propagate(False)

  sb_div = tk.Frame(shell, bg=pal["BORDER"], width=1)
  sb_div.pack(side="left", fill="y")

  main_area = tk.Frame(shell, bg=pal["BG"])
  main_area.pack(side="left", fill="both", expand=True)

  # --- Сайдбар ------------------------------------------------------------
  sb_brand = tk.Frame(sidebar, bg=pal["SURFACE"])
  sb_brand.pack(fill="x", padx=18, pady=(22, 14))
  brand_title = tk.Label(
      sb_brand, text="RandGen4", bg=pal["SURFACE"], fg=pal["TEXT"],
      font=F(18, "bold"), anchor="w",
  )  # fmt: skip
  brand_title.pack(fill="x")

  sb_cls_head = tk.Frame(sidebar, bg=pal["SURFACE"])
  sb_cls_head.pack(fill="x", padx=18, pady=(8, 8))
  lbl_cls_hdr = tk.Label(
      sb_cls_head, text="КЛАССЫ", bg=pal["SURFACE"], fg=pal["MUTED"],
      font=F(9, "bold"), anchor="w",
  )  # fmt: skip
  lbl_cls_hdr.pack(side="left")

  def open_add_class_modal():
    if _active_modals:
      return
    modal, body, close = open_modal_card(
        "Новый класс", "Укажите название, например 10А", accent_key="TEAL",
        width=420,
    )
    ent = ModernEntry(body, size=13, placeholder="Название класса")
    ent.pack(fill="x", pady=(6, 18))
    btns = tk.Frame(body, bg=T()["CARD"])
    btns.pack(fill="x")

    def create_cls():
      cname = ent.get().strip()
      if not cname:
        return
      if cname in user_classes:
        show_alert("Внимание", f"Класс «{cname}» уже существует.", variant="warning")
        return
      user_classes[cname] = []
      save_active_profile()
      state["class"] = cname
      close()
      render_sidebar_classes()
      render_class_workspace()

    b_ok = RoundedBtn(btns, "Создать класс", create_cls, variant="add", size=11)
    b_ok.pack(side="right", padx=(10, 0))
    b_no = RoundedBtn(btns, "Отмена", close, variant="soft", size=11)
    b_no.pack(side="right")

    def ref():
      ent.refresh_theme()
      btns.config(bg=T()["CARD"])
      b_ok.refresh_theme()
      b_no.refresh_theme()

    modal["refreshers"].append(ref)
    ent.bind("<Return>", lambda e: create_cls())
    ent.focus_set()

  btn_new_cls = RoundedBtn(
      sb_cls_head, "+ Класс", open_add_class_modal, variant="add", size=9,
      padx=10, pady=4, radius=8, bg_key="SURFACE",
  )  # fmt: skip
  btn_new_cls.pack(side="right")

  sb_list_wrap = tk.Frame(sidebar, bg=pal["SURFACE"])
  sb_list_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 8))
  sb_canvas = tk.Canvas(
      sb_list_wrap, bg=pal["SURFACE"], highlightthickness=0, bd=0
  )
  sb_canvas.pack(fill="both", expand=True)

  sb_hits = []
  sb_hover = {"item": None}

  def select_class(cname):
    if _active_modals:
      return
    state["class"] = cname
    state["search"] = ""
    search_entry.delete(0, tk.END)
    search_entry._show_placeholder()
    render_sidebar_classes()
    render_class_workspace()

  def delete_class(cname):
    if _active_modals:
      return

    def do_del():
      if cname in user_classes:
        del user_classes[cname]
        user_nobody.pop(cname, None)
        user_data.get("class_rounds", {}).pop(cname, None)
        save_active_profile()
      if state["class"] == cname:
        keys = sorted(user_classes.keys())
        state["class"] = keys[0] if keys else None
      render_sidebar_classes()
      render_class_workspace()

    show_confirm(
        "Удалить класс",
        f"Удалить класс «{cname}» и всех его учеников без возможности восстановления?",
        do_del,
        yes_text="Удалить",
        danger=True,
    )

  def rename_class(old_name):
    if _active_modals or old_name not in user_classes:
      return
    modal, body, close = open_modal_card(
        "Переименовать класс", f"Текущее название: «{old_name}»",
        accent_key="PRIMARY", width=440,
    )  # fmt: skip
    ent = ModernEntry(
        body, size=13, placeholder="Новое название класса",
        initial_value=old_name,
    )  # fmt: skip
    ent.pack(fill="x", pady=(6, 8))
    err_lbl = tk.Label(
        body, text="", bg=T()["CARD"], fg=T()["DANGER"],
        font=F(10, "bold"), anchor="w",
    )  # fmt: skip
    err_lbl.pack(fill="x", pady=(0, 10))
    btns = tk.Frame(body, bg=T()["CARD"])
    btns.pack(fill="x")

    def do_rename():
      new_name = ent.get().strip()
      if not new_name:
        err_lbl.config(text="Введите новое название класса.")
        return
      if new_name == old_name:
        close()
        return
      if new_name in user_classes:
        err_lbl.config(text=f"Класс «{new_name}» уже существует.")
        return
      user_classes[new_name] = user_classes.pop(old_name)
      if old_name in user_nobody:
        user_nobody[new_name] = user_nobody.pop(old_name)
      cr = user_data.get("class_rounds", {})
      if old_name in cr:
        cr[new_name] = cr.pop(old_name)
      if state["class"] == old_name:
        state["class"] = new_name
      save_active_profile()
      close()
      render_sidebar_classes()
      render_class_workspace()

    b_ok = RoundedBtn(btns, "Сохранить", do_rename, variant="primary", size=11)
    b_ok.pack(side="right", padx=(10, 0))
    b_no = RoundedBtn(btns, "Отмена", close, variant="soft", size=11)
    b_no.pack(side="right")

    def ref():
      pn = T()
      ent.refresh_theme()
      err_lbl.config(bg=pn["CARD"], fg=pn["DANGER"])
      btns.config(bg=pn["CARD"])
      b_ok.refresh_theme()
      b_no.refresh_theme()

    modal["refreshers"].append(ref)
    ent.bind("<Return>", lambda e: do_rename())
    ent.entry.select_range(0, tk.END)
    ent.focus_set()

  def render_sidebar_classes():
    pn = T()
    sb_canvas.config(bg=pn["SURFACE"])
    sb_canvas.delete("all")
    sb_hits.clear()
    sb_hover["item"] = None
    w = max(sb_canvas.winfo_width(), 240)
    y = 4
    classes = sorted(user_classes.keys())
    if not classes:
      sb_canvas.create_text(
          w / 2, 46, text="Нет классов.\nНажмите «+ Класс»",
          fill=pn["MUTED"], font=F(10), justify="center",
      )  # fmt: skip
      return

    item_h = 44
    sb_font = F(12, "bold")
    sb_fm = tkfont.Font(root=root, font=sb_font)
    for cname in classes:
      active = cname == state["class"]
      fill = pn["PRIMARY_SOFT"] if active else pn["SURFACE"]
      round_rect(sb_canvas, 2, y, w - 4, y + item_h, 10, fill=fill, outline="")
      if active:
        round_rect(
            sb_canvas, 4, y + 8, 9, y + item_h - 8, 3, fill=pn["PRIMARY"],
            outline="",
        )  # fmt: skip
      cnt = len(user_classes[cname])
      disp_name = cname
      max_name_w = max(40, w - 112)
      if sb_fm.measure(disp_name) > max_name_w:
        while disp_name and sb_fm.measure(disp_name + "…") > max_name_w:
          disp_name = disp_name[:-1]
        disp_name += "…"
      sb_canvas.create_text(
          16, y + item_h / 2, text=disp_name, anchor="w",
          fill=pn["PRIMARY"] if active else pn["TEXT"],
          font=F(12, "bold" if active else "normal"),
      )  # fmt: skip
      # Счётчик учеников
      badge_bg = pn["CARD"] if active else pn["CHIP_BG"]
      round_rect(
          sb_canvas, w - 88, y + 11, w - 56, y + item_h - 11, 8,
          fill=badge_bg, outline="",
      )  # fmt: skip
      sb_canvas.create_text(
          w - 72, y + item_h / 2, text=str(cnt), fill=pn["MUTED"],
          font=F(9, "bold"),
      )  # fmt: skip
      # Кнопка переименования класса (✎)
      ren_box = (w - 52, y + 8, w - 28, y + item_h - 8)
      sb_canvas.create_text(
          w - 40, y + item_h / 2, text="✎", fill=pn["MUTED"], font=F(11, "bold")
      )
      sb_hits.append({"box": ren_box, "act": lambda c=cname: rename_class(c)})
      # Кнопка удаления класса (✕)
      del_box = (w - 28, y + 8, w - 4, y + item_h - 8)
      sb_canvas.create_text(
          w - 16, y + item_h / 2, text="✕", fill=pn["MUTED"], font=F(10, "bold")
      )
      sb_hits.append({"box": del_box, "act": lambda c=cname: delete_class(c)})
      sb_hits.append({
          "box": (2, y, w - 54, y + item_h),
          "act": lambda c=cname: select_class(c),
      })
      y += item_h + 4
    sb_canvas.configure(scrollregion=(0, 0, w, y + 10))

  def sb_find(e):
    x, y = sb_canvas.canvasx(e.x), sb_canvas.canvasy(e.y)
    for item in sb_hits:
      x1, y1, x2, y2 = item["box"]
      if x1 <= x <= x2 and y1 <= y <= y2:
        return item
    return None

  sb_canvas.bind(
      "<Motion>",
      lambda e: sb_canvas.config(cursor="hand2" if sb_find(e) else ""),
  )
  sb_canvas.bind(
      "<ButtonPress-1>",
      lambda e: (lambda it: it["act"]() if it else None)(sb_find(e)),
  )
  sb_canvas.bind("<Configure>", lambda e: render_sidebar_classes())

  # Низ сайдбара: гостевой режим + профиль
  sb_sep = tk.Frame(sidebar, bg=pal["BORDER"], height=1)
  sb_sep.pack(fill="x", padx=16, pady=(4, 10))
  sb_foot = tk.Frame(sidebar, bg=pal["SURFACE"])
  sb_foot.pack(fill="x", padx=14, pady=(0, 16))

  btn_sb_guest = RoundedBtn(
      sb_foot, "🎲 Случайное число",
      lambda: None if _active_modals else show_guest_modal(),
      variant="soft", size=10, pady=8, min_width=230, expand_x=True,
      bg_key="SURFACE",
  )  # fmt: skip
  btn_sb_guest.pack(fill="x", pady=(0, 10))

  user_card = tk.Frame(
      sb_foot, bg=pal["CARD"], highlightbackground=pal["BORDER"],
      highlightthickness=1,
  )  # fmt: skip
  user_card.pack(fill="x")
  lbl_user = tk.Label(
      user_card, text=f"👤 {user_name}", bg=pal["CARD"], fg=pal["TEXT"],
      font=F(11, "bold"), anchor="w", padx=10, pady=8,
  )  # fmt: skip
  lbl_user.pack(side="left", fill="x", expand=True)
  def do_logout():
    if _active_modals:
      return
    active_session["name"] = None
    active_session["profile_id"] = None
    active_session["enc_key"] = None
    active_session["data"] = None
    show_login_screen()

  btn_logout = RoundedBtn(
      user_card, "Выйти", do_logout,
      variant="soft_danger", size=9, padx=10, pady=5, radius=8, bg_key="CARD",
  )  # fmt: skip
  btn_logout.pack(side="right", padx=6, pady=6)

  # --- Верхняя панель (Header) --------------------------------------------
  top_header = tk.Frame(main_area, bg=pal["SURFACE"], height=70)
  top_header.pack(fill="x")
  top_header.pack_propagate(False)
  top_sep = tk.Frame(main_area, bg=pal["BORDER"], height=1)
  top_sep.pack(fill="x")

  th_left = tk.Frame(top_header, bg=pal["SURFACE"])
  th_left.pack(side="left", padx=24, fill="y")
  lbl_active_cls = tk.Label(
      th_left, text="", bg=pal["SURFACE"], fg=pal["TEXT"], font=F(19, "bold")
  )
  lbl_active_cls.pack(side="left", pady=14)

  btn_rename_cls = RoundedBtn(
      th_left, "✎",
      lambda: rename_class(state["class"]) if state["class"] else None,
      variant="soft", size=10, padx=10, pady=4, radius=9, bg_key="SURFACE",
  )  # fmt: skip

  count_pill = tk.Frame(
      th_left, bg=pal["CHIP_BG"], highlightbackground=pal["BORDER"],
      highlightthickness=1,
  )  # fmt: skip
  count_pill.pack(side="left", padx=(12, 0), pady=18)
  lbl_counts = tk.Label(
      count_pill, text="", bg=pal["CHIP_BG"], fg=pal["PRIMARY"],
      font=F(10, "bold"), padx=12, pady=3,
  )  # fmt: skip
  lbl_counts.pack()

  th_right = tk.Frame(top_header, bg=pal["SURFACE"])
  th_right.pack(side="right", padx=20, pady=12)

  search_wrap = tk.Frame(th_right, bg=pal["SURFACE"], width=210)
  search_wrap.pack(side="left", padx=(0, 12))
  search_wrap.pack_propagate(False)
  search_entry = ModernEntry(
      search_wrap, size=10, bg_key="SURFACE", placeholder="Поиск ученика..."
  )
  search_entry.pack(fill="x")

  ws_theme_bar, refresh_ws_theme_bar = make_theme_bar(
      th_right, bg_key="SURFACE", size=10
  )
  ws_theme_bar.pack(side="left")

  # --- Нижний док управления ---------------------------------------------
  bottom_dock = tk.Frame(main_area, bg=pal["SURFACE"])
  bottom_dock.pack(side="bottom", fill="x")
  bottom_sep = tk.Frame(main_area, bg=pal["BORDER"], height=1)
  bottom_sep.pack(side="bottom", fill="x")

  dock_inner = tk.Frame(bottom_dock, bg=pal["SURFACE"])
  dock_inner.pack(fill="x", padx=20, pady=12)

  # --- Холст списка учеников + небо + птицы ------------------------------
  cv_wrap = tk.Frame(main_area, bg=pal["BG"])
  cv_wrap.pack(fill="both", expand=True)

  canvas = tk.Canvas(cv_wrap, bg=pal["BG"], highlightthickness=0, bd=0, yscrollincrement=32)
  scrollbar = ttk.Scrollbar(
      cv_wrap, orient="vertical", style="Modern.Vertical.TScrollbar",
      command=canvas.yview,
  )  # fmt: skip
  canvas.configure(yscrollcommand=scrollbar.set)
  scrollbar.pack(side="right", fill="y")
  canvas.pack(side="left", fill="both", expand=True)

  hit_badge = tk.Label(
      cv_wrap, text="", bg=pal["CARD"], fg=pal["MUTED"],
      font=F(10, "bold"), padx=10, pady=4,
      highlightbackground=pal["BORDER"], highlightthickness=1,
  )  # fmt: skip

  def on_bird_hits(cnt):
    if cnt > 0:
      hit_badge.config(text=f"🕊 ×{cnt}")
      hit_badge.place(relx=1.0, rely=1.0, x=-24, y=-12, anchor="se")
      hit_badge.lift()

  scene = SkyScene(canvas, on_hit_count=on_bird_hits)
  scene.start(initial_bird_delay=True)

  # Метрики строк списка
  f_name = F(13, "bold")
  f_num = F(11, "bold")
  f_chip = F(10, "bold")
  f_pm = F(14, "bold")
  f_x = F(11, "bold")
  m_name = tkfont.Font(root=root, font=f_name)
  m_chip = tkfont.Font(root=root, font=f_chip)
  lh = m_name.metrics("linespace")
  row_h = max(62, lh + 32)
  bh = 34
  bw = 38
  PAD = 28

  grade_items = []
  layout = {"w": 0, "h": 0}
  hits = []
  mouse = {"hover": None, "down": None}

  def update_counts():
    cname = state["class"]
    if not cname or cname not in user_classes:
      lbl_active_cls.config(text="Выберите или создайте класс")
      lbl_counts.config(text="Нет класса")
      btn_rename_cls.pack_forget()
      return
    stus = user_classes[cname]
    sel = sum(1 for s in stus if s["selected"])
    lbl_active_cls.config(text=f"Класс {cname}")
    if not btn_rename_cls.winfo_manager():
      btn_rename_cls.pack(side="left", padx=(10, 0), pady=18, before=count_pill)
    lbl_counts.config(text=f"Учеников: {len(stus)}  ·  выбрано: {sel}")
    btn_go.set_text(f"▶ Выбрать ({sel})" if sel else "▶ Выбрать")

  def update_region():
    w = max(canvas.winfo_width(), 1)
    h = max(layout["h"], canvas.winfo_height())
    canvas.configure(scrollregion=(0, 0, w, h))

  def fit_text(text, font, max_w):
    if max_w <= 20:
      return "…"
    if font.measure(text) <= max_w:
      return text
    while text and font.measure(text + "…") > max_w:
      text = text[:-1]
    return text + "…"

  def render_class_workspace():
    pn = T()
    canvas.delete("ui")
    canvas.config(cursor="")
    grade_items.clear()
    hits.clear()
    mouse["hover"] = None
    mouse["down"] = None
    update_counts()

    W = canvas.winfo_width()
    if W < 320:
      W = 900
    x1, x2 = PAD, min(W - PAD, PAD + 1120)
    if W - 2 * PAD > 1120:
      x1 = (W - 1120) / 2
      x2 = x1 + 1120
    y = 18

    cname = state["class"]
    if not cname or cname not in user_classes:
      round_rect(
          canvas, W / 2 - 220, 80, W / 2 + 220, 220, 16,
          fill=pn["CARD"], outline=pn["BORDER"], width=1.5, tags="ui",
      )  # fmt: skip
      canvas.create_text(
          W / 2, 134, text="Создайте первый класс", fill=pn["TEXT"],
          font=F(15, "bold"), tags="ui",
      )  # fmt: skip
      canvas.create_text(
          W / 2, 168, text="Нажмите «+ Класс» в левом меню",
          fill=pn["MUTED"], font=F(11), tags="ui",
      )  # fmt: skip
      layout["h"] = 300
      update_region()
      return

    students = user_classes[cname]
    nobody_cfg = user_nobody.setdefault(
        cname, {"prob": 10, "enabled": True}
    )

    # ---- Карточка «Никто» (шанс учителя) ----
    nh = row_h + 14
    cy = y + nh / 2
    round_rect(
        canvas, x1 + 2, y + 3, x2 + 2, y + nh + 4, 14,
        fill=pn["SHADOW"], outline="", tags="ui",
    )  # fmt: skip
    round_rect(
        canvas, x1, y, x2, y + nh, 14, fill=pn["AMBER_BG"],
        outline=pn["AMBER_BORDER"], width=1.5, tags="ui",
    )  # fmt: skip
    round_rect(
        canvas, x1 + 6, y + 12, x1 + 11, y + nh - 12, 3,
        fill=pn["AMBER_BORDER"], outline="", tags="ui",
    )  # fmt: skip

    canvas.create_text(
        x1 + 24, cy - lh * 0.44, text="Никто (выходит учитель)",
        anchor="w", fill=pn["TEXT"], font=F(13, "bold"), tags="ui",
    )  # fmt: skip
    canvas.create_text(
        x1 + 24, cy + lh * 0.50, text="вероятность, что учеников не вызовут",
        anchor="w", fill=pn["AMBER_TEXT"], font=F(10), tags="ui",
    )  # fmt: skip

    rx = x2 - 20
    sw_x = rx - 50

    def on_tog_nobody(val):
      nobody_cfg["enabled"] = val
      canvas.itemconfig(
          stat_tid, text="ВКЛ" if val else "ВЫКЛ",
          fill=pn["SUCCESS"] if val else pn["MUTED"],
      )  # fmt: skip
      save_active_profile()

    CSwitch(canvas, hits, sw_x, cy, nobody_cfg["enabled"], on_tog_nobody)
    rx = sw_x - 14
    stat_tid = canvas.create_text(
        rx, cy, text="ВКЛ" if nobody_cfg["enabled"] else "ВЫКЛ",
        anchor="e", fill=pn["SUCCESS"] if nobody_cfg["enabled"] else pn["MUTED"],
        font=F(10, "bold"), tags="ui",
    )  # fmt: skip
    rx -= 48

    CBtn(
        canvas, hits, rx - bw, cy - bh / 2, rx, cy + bh / 2, "+",
        lambda: adjust_prob(5), "success", f_pm, r=9,
    )  # fmt: skip
    rx -= bw + 6
    CBtn(
        canvas, hits, rx - bw, cy - bh / 2, rx, cy + bh / 2, "−",
        lambda: adjust_prob(-5), "minus", f_pm, r=9,
    )  # fmt: skip
    rx -= bw + 14
    prob_id = canvas.create_text(
        rx, cy, text=f"{nobody_cfg['prob']}%", anchor="e",
        fill=pn["AMBER_TEXT"], font=F(15, "bold"), tags="ui",
    )  # fmt: skip

    def adjust_prob(delta):
      nobody_cfg["prob"] = max(0, min(100, nobody_cfg["prob"] + delta))
      canvas.itemconfig(prob_id, text=f"{nobody_cfg['prob']}%")
      save_active_profile()

    y += nh + 14

    # ---- Список учеников ----
    students.sort(key=lambda s: s["name"])
    q = state["search"].strip().lower()
    visible = [s for s in students if q in s["name"].lower()] if q else students

    if not students:
      round_rect(
          canvas, x1, y + 10, x2, y + 150, 14, fill=pn["CARD"],
          outline=pn["BORDER"], width=1.5, tags="ui",
      )  # fmt: skip
      canvas.create_text(
          (x1 + x2) / 2, y + 66, text="В этом классе пока нет учеников",
          fill=pn["TEXT"], font=F(14, "bold"), tags="ui",
      )  # fmt: skip
      canvas.create_text(
          (x1 + x2) / 2, y + 98, text="Нажмите «+ Добавить ученика» внизу экрана",
          fill=pn["MUTED"], font=F(11), tags="ui",
      )  # fmt: skip
      y += 160
    elif not visible:
      canvas.create_text(
          (x1 + x2) / 2, y + 54,
          text=f"Ничего не найдено по запросу «{state['search']}»",
          fill=pn["MUTED"], font=F(12), tags="ui",
      )  # fmt: skip
      y += 110

    chip_w = m_chip.measure("оценок: 000") + 28
    chip_h = 34

    for i, stu in enumerate(visible, 1):
      cy = y + row_h / 2
      sel = stu["selected"]

      # Мягкая тень + карточка ученика
      round_rect(
          canvas, x1 + 2, y + 3, x2 + 2, y + row_h + 3, 13,
          fill=pn["SHADOW"], outline="", tags="ui",
      )  # fmt: skip
      rid = round_rect(
          canvas, x1, y, x2, y + row_h, 13, fill=pn["CARD"],
          outline=pn["PRIMARY"] if sel else pn["BORDER"],
          width=2 if sel else 1.2, tags="ui",
      )  # fmt: skip
      bar_id = round_rect(
          canvas, x1 + 6, y + 12, x1 + 11, y + row_h - 12, 3,
          fill=pn["PRIMARY"] if sel else pn["CARD"], outline="", tags="ui",
      )  # fmt: skip

      canvas.create_text(
          x1 + 44, cy, text=f"{i}.", anchor="e", fill=pn["MUTED"],
          font=f_num, tags="ui",
      )  # fmt: skip

      def toggle_sel(val, s=stu, r=rid, b=bar_id):
        s["selected"] = val
        pnow = T()
        canvas.itemconfig(
            r, outline=pnow["PRIMARY"] if val else pnow["BORDER"],
            width=2 if val else 1.2,
        )  # fmt: skip
        canvas.itemconfig(b, fill=pnow["PRIMARY"] if val else pnow["CARD"])
        save_active_profile()
        update_counts()

      CCheck(canvas, hits, x1 + 60, cy - 15, 30, sel, toggle_sel)

      # Правая группа элементов: ✕, [+], [-], [оценок: N]
      rx = x2 - 16
      xb = (rx - bw, rx)
      rx -= bw + 12
      pb = (rx - bw, rx)
      rx -= bw + 6
      mb = (rx - bw, rx)
      rx -= bw + 10
      chip = (rx - chip_w, rx)

      round_rect(
          canvas, chip[0], cy - chip_h / 2, chip[1], cy + chip_h / 2, 9,
          fill=pn["VIOLET_SOFT"], outline=pn["VIOLET"], width=1.2, tags="ui",
      )  # fmt: skip
      grade_tid = canvas.create_text(
          (chip[0] + chip[1]) / 2, cy, text=f"оценок: {stu['grades']}",
          fill=pn["VIOLET"], font=f_chip, tags="ui",
      )  # fmt: skip
      grade_items.append((stu, grade_tid))

      canvas.create_text(
          x1 + 108, cy,
          text=fit_text(stu["name"], m_name, chip[0] - 16 - (x1 + 108)),
          anchor="w", fill=pn["TEXT"], font=f_name, tags="ui",
      )  # fmt: skip

      def minus_grade(s=stu, tid=grade_tid):
        if s["grades"] > 0:
          s["grades"] -= 1
          canvas.itemconfig(tid, text=f"оценок: {s['grades']}")
          save_active_profile()

      def add_grade(s=stu, tid=grade_tid):
        s["grades"] += 1
        canvas.itemconfig(tid, text=f"оценок: {s['grades']}")
        save_active_profile()

      def del_stu(s=stu):
        show_confirm(
            "Удалить ученика",
            f"Удалить ученика «{s['name']}» из класса {cname}?",
            lambda: (
                students.remove(s),
                save_active_profile(),
                render_sidebar_classes(),
                render_class_workspace(),
            ),
            yes_text="Удалить",
            danger=True,
        )

      CBtn(
          canvas, hits, mb[0], cy - bh / 2, mb[1], cy + bh / 2, "−",
          minus_grade, "minus", f_pm, r=9,
      )  # fmt: skip
      CBtn(
          canvas, hits, pb[0], cy - bh / 2, pb[1], cy + bh / 2, "+",
          add_grade, "success", f_pm, r=9,
      )  # fmt: skip
      CBtn(
          canvas, hits, xb[0], cy - bh / 2, xb[1], cy + bh / 2, "✕",
          del_stu, "soft_danger", f_x, r=9,
      )  # fmt: skip

      y += row_h + 10

    layout["h"] = y + 26
    update_region()
    canvas.tag_lower("fx_back")
    canvas.tag_lower("bg_deco")
    canvas.tag_raise("bird")
    canvas.tag_raise("fx_front")

  # --- События мыши и скролла --------------------------------------------
  def find_hit(e):
    x, y = canvas.canvasx(e.x), canvas.canvasy(e.y)
    for h in reversed(hits):
      x1, y1, x2, y2 = h.box
      if x1 - 3 <= x <= x2 + 3 and y1 - 3 <= y <= y2 + 3:
        return h
    return None

  def set_hover(h, over_bird=False):
    if h is not mouse["hover"]:
      if mouse["hover"] is not None:
        mouse["hover"].set_hover(False)
      mouse["hover"] = h
      if h is not None:
        h.set_hover(True)
    canvas.config(cursor="hand2" if (h is not None or over_bird) else "")

  def on_motion(e):
    if _active_modals:
      set_hover(None, False)
      return
    h = find_hit(e)
    over_bird = False
    if h is None:
      over_bird = (
          scene.find_bird_hit(canvas.canvasx(e.x), canvas.canvasy(e.y))
          is not None
      )
    set_hover(h, over_bird)

  def on_press(e):
    if _active_modals:
      return
    h = find_hit(e)
    if h is not None:
      set_hover(h)
      mouse["down"] = h
      h.press()
      return
    b = scene.find_bird_hit(canvas.canvasx(e.x), canvas.canvasy(e.y))
    if b is not None:
      scene.hit_bird(b)

  def on_release(e):
    h = mouse["down"]
    mouse["down"] = None
    if h is not None:
      h.release()

  canvas.bind("<Motion>", on_motion)
  canvas.bind("<Leave>", lambda e: set_hover(None, False))
  canvas.bind("<ButtonPress-1>", on_press)
  canvas.bind("<ButtonRelease-1>", on_release)

  def on_canvas_cfg(e):
    if e.width != layout["w"]:
      layout["w"] = e.width
      render_class_workspace()
    else:
      update_region()

  canvas.bind("<Configure>", on_canvas_cfg)

  def _on_wheel(event):
    if _active_modals:
      return
    if getattr(event, "num", None) == 4:
      canvas.yview_scroll(-1, "units")
    elif getattr(event, "num", None) == 5:
      canvas.yview_scroll(1, "units")
    else:
      canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

  canvas.bind("<MouseWheel>", _on_wheel)
  canvas.bind("<Button-4>", _on_wheel)
  canvas.bind("<Button-5>", _on_wheel)

  # Поиск учеников в реальном времени
  def on_search_key(e=None):
    val = search_entry.get()
    if val != state["search"]:
      state["search"] = val
      render_class_workspace()

  search_entry.entry.bind("<KeyRelease>", on_search_key)

  # --- Действия нижней панели ---------------------------------------------
  def do_select_all():
    if _active_modals or not state["class"]:
      return
    stus = user_classes[state["class"]]
    if not stus:
      return
    new_val = not all(s["selected"] for s in stus)
    for s in stus:
      s["selected"] = new_val
    save_active_profile()
    render_class_workspace()

  def do_reset_grades():
    if _active_modals or not state["class"]:
      return
    stus = user_classes[state["class"]]
    if not stus:
      return

    def confirm_reset():
      for s in stus:
        s["grades"] = 0
      save_active_profile()
      for s, tid in grade_items:
        canvas.itemconfig(tid, text=f"оценок: {s['grades']}")

    show_confirm(
        "Обнулить оценки",
        f"Сбросить количество оценок до 0 у всех учеников класса {state['class']}?",
        confirm_reset,
        yes_text="Обнулить",
        danger=True,
    )

  def open_add_student_modal():
    if _active_modals or not state["class"]:
      return
    cname = state["class"]
    stus = user_classes[cname]
    modal, body, close = open_modal_card(
        "Новый ученик", f"Добавление в класс {cname}", accent_key="TEAL",
        width=440,
    )
    pal_now = T()
    l1 = tk.Label(body, text="Фамилия", bg=pal_now["CARD"], fg=pal_now["MUTED"], font=F(10, "bold"), anchor="w")
    l1.pack(fill="x", pady=(0, 4))
    ent_last = ModernEntry(body, size=12, placeholder="Например, Иванов")
    ent_last.pack(fill="x", pady=(0, 12))

    l2 = tk.Label(body, text="Имя", bg=pal_now["CARD"], fg=pal_now["MUTED"], font=F(10, "bold"), anchor="w")
    l2.pack(fill="x", pady=(0, 4))
    ent_first = ModernEntry(body, size=12, placeholder="Например, Иван")
    ent_first.pack(fill="x", pady=(0, 18))

    err_lbl = tk.Label(body, text="", bg=pal_now["CARD"], fg=pal_now["DANGER"], font=F(10, "bold"), anchor="w")
    err_lbl.pack(fill="x", pady=(0, 8))

    btns = tk.Frame(body, bg=pal_now["CARD"])
    btns.pack(fill="x")

    def do_add():
      last = ent_last.get().strip()
      first = ent_first.get().strip()
      if not last or not first:
        err_lbl.config(text="Заполните фамилию и имя.")
        return
      full = f"{last} {first}"
      if any(s["name"] == full for s in stus):
        err_lbl.config(text="Такой ученик уже есть в классе.")
        return
      stus.append({"name": full, "grades": 0, "selected": False, "last_round": 0})
      save_active_profile()
      close()
      render_sidebar_classes()
      render_class_workspace()

    b_ok = RoundedBtn(btns, "Добавить", do_add, variant="add", size=11)
    b_ok.pack(side="right", padx=(10, 0))
    b_no = RoundedBtn(btns, "Отмена", close, variant="soft", size=11)
    b_no.pack(side="right")

    def ref():
      pn = T()
      l1.config(bg=pn["CARD"], fg=pn["MUTED"])
      l2.config(bg=pn["CARD"], fg=pn["MUTED"])
      err_lbl.config(bg=pn["CARD"], fg=pn["DANGER"])
      ent_last.refresh_theme()
      ent_first.refresh_theme()
      btns.config(bg=pn["CARD"])
      b_ok.refresh_theme()
      b_no.refresh_theme()

    modal["refreshers"].append(ref)
    ent_last.bind("<Return>", lambda e: ent_first.focus_set())
    ent_first.bind("<Return>", lambda e: do_add())
    ent_last.focus_set()

  def run_selection():
    if _active_modals or not state["class"]:
      return
    cname = state["class"]
    stus = user_classes[cname]
    nobody_cfg = user_nobody.setdefault(
        cname, {"prob": 10, "enabled": True}
    )
    selected = [s for s in stus if s["selected"]]
    if not selected and not nobody_cfg["enabled"]:
      show_alert(
          "Выберите учеников",
          "Отметьте галочками хотя бы одного ученика или включите вариант «Никто».",
          variant="warning",
      )
      return

    # Предподсчёт результата криптографическим генератором
    class_rounds = user_data.setdefault("class_rounds", {})
    if cname not in class_rounds:
      max_last = max((s.get("last_round", 0) for s in stus), default=0)
      class_rounds[cname] = max_last
    current_round = class_rounds[cname] + 1

    if not selected or (
        nobody_cfg["enabled"] and rng.randint(1, 100) <= nobody_cfg["prob"]
    ):
      class_rounds[cname] = current_round
      user_data["round_counter"] = user_data.get("round_counter", 0) + 1
      save_active_profile()
      show_result_modal(None, selected, 0, 0, 0, 0, False)
      return

    intervals = []
    current_bound = 0
    is_eq = state["equal_chances"].get()
    BASE_SCALE = 100_000

    for s in selected:
      eff_grades = 0 if is_eq else s["grades"]
      grade_factor = 0.5 ** eff_grades
      rounds_since = max(1, current_round - s.get("last_round", 0))
      history_coef = 0.2 if rounds_since <= 1 else (min(rounds_since, 25) ** 2)
      custom_coef = 0.01 if s["name"].strip() in LOW_CHANCE_NAMES else 1.0
      final_weight = max(
          1, round(BASE_SCALE * grade_factor * history_coef * custom_coef)
      )
      start = current_bound + 1
      end = current_bound + final_weight
      intervals.append((start, end, s, final_weight))
      current_bound = end

    total_range = current_bound
    roll = rng.randint(1, total_range)
    chosen = None
    c_start = c_end = c_weight = 0
    for start, end, student, weight in intervals:
      if start <= roll <= end:
        chosen = student
        c_start, c_end, c_weight = start, end, weight
        break

    chosen["last_round"] = current_round
    class_rounds[cname] = current_round
    user_data["round_counter"] = user_data.get("round_counter", 0) + 1
    save_active_profile()

    show_result_modal(chosen, selected, c_weight, c_start, c_end, total_range, is_eq, roll)

  def show_result_modal(
      chosen, candidates, c_weight, c_start, c_end, total_range, is_eq, roll=0
  ):
    is_teacher = chosen is None
    modal, body, close = open_modal_card(
        "Результат" if is_teacher else "Выбор ученика",
        "",
        accent_key="ORANGE" if is_teacher else "PRIMARY",
        width=680,
    )
    pn = T()
    ev = current_event()

    # Большое окно-матрица из светящихся символов (46×16)
    COLS, ROWS = 46, 16
    CELL_W, CELL_H = 14, 16
    PAD_X, PAD_Y = 10, 10
    stage_w = COLS * CELL_W + PAD_X * 2
    stage_h = ROWS * CELL_H + PAD_Y * 2
    MATRIX_BG = "#060B16"
    DIM_DOT = "#132038"

    stage = tk.Canvas(
        body, width=stage_w, height=stage_h, bg=MATRIX_BG,
        highlightbackground=pn["BORDER"], highlightthickness=2, bd=0,
    )  # fmt: skip
    stage.pack(pady=(2, 10))

    # Предсоздаём ячейки матрицы один раз и обновляем только изменившиеся
    m_font = ("Courier", 12, "bold")
    cells = []
    prev_buf = []
    for r in range(ROWS):
      row_ids = []
      row_prev = []
      cy = PAD_Y + r * CELL_H + CELL_H / 2
      for c in range(COLS):
        cx = PAD_X + c * CELL_W + CELL_W / 2
        tid = stage.create_text(cx, cy, text=" ", fill=DIM_DOT, font=m_font)
        row_ids.append(tid)
        row_prev.append((" ", DIM_DOT))
      cells.append(row_ids)
      prev_buf.append(row_prev)

    l_cap = tk.Label(
        body,
        text="Сегодня объясняет:" if is_teacher else "Сегодня отвечает:",
        bg=pn["CARD"], fg=pn["MUTED"], font=F(12, "bold"),
    )  # fmt: skip
    l_cap.pack(pady=(0, 2))

    l_name = tk.Label(
        body,
        text="...",
        bg=pn["CARD"],
        fg=pn["MUTED"],
        font=F(28, "bold"),
        wraplength=640,
    )
    l_name.pack(pady=(2, 6))

    l_sub = tk.Label(
        body, text="Запуск матрицы...", bg=pn["CARD"], fg=pn["MUTED"],
        font=F(11, "bold"),
    )  # fmt: skip
    l_sub.pack(pady=(0, 8))

    chip = tk.Frame(
        body, bg=pn["CHIP_BG"], highlightbackground=pn["BORDER"],
        highlightthickness=1,
    )  # fmt: skip
    l_c1 = tk.Label(chip, text="", bg=pn["CHIP_BG"], fg=pn["TEAL"], font=FM(10))
    l_c2 = tk.Label(chip, text="", bg=pn["CHIP_BG"], fg=pn["MUTED"], font=FM(10))
    l_c1.pack(padx=14, pady=(6, 1))
    l_c2.pack(padx=14, pady=(0, 6))

    btns = tk.Frame(body, bg=pn["CARD"])
    btns.pack(fill="x", pady=(8, 0))

    def again():
      close()
      run_selection()

    b_again = RoundedBtn(btns, "Выбрать ещё раз", again, variant="soft", size=11)
    b_again.pack(side="left")
    b_cls = RoundedBtn(btns, "Закрыть", close, variant="primary", size=11, padx=24)
    b_cls.pack(side="right")

    anim_state = {
        "frame": 0,
        "revealed": False,
        "parts": [],
        "job": None,
        "rain": [rng.randint(0, ROWS - 1) for _ in range(COLS)],
    }

    def reveal_final():
      if anim_state["revealed"]:
        return
      anim_state["revealed"] = True
      try:
        if not modal["outer"].winfo_exists():
          return
      except tk.TclError:
        return
      if is_teacher:
        l_name.config(text="УЧИТЕЛЬ", fg=T()["ORANGE"], font=F(34, "bold"))
        l_sub.config(text="Никто из учеников не вызван.", fg=T()["MUTED"])
      else:
        nm = chosen["name"]
        fs = 34 if len(nm) <= 14 else (28 if len(nm) <= 22 else 22)
        l_name.config(text=nm, font=F(fs, "bold"), fg=T()["PRIMARY"])
        g_txt = f"Оценок: {chosen['grades']}" + (
            " (приравнено к 0)" if is_eq else ""
        )
        l_sub.config(text=g_txt, fg=T()["VIOLET"])
        l_c1.config(text=f"Вес: {c_weight:,}  |  Диапазон: [{c_start:,} – {c_end:,}]")
        l_c2.config(text=f"Всего: 1 – {total_range:,}  |  Выпало: {roll:,}")
        chip.pack(pady=(0, 4), before=btns)

    def make_grid(bg_char="·", bg_col=DIM_DOT):
      return [[(bg_char, bg_col) for _ in range(COLS)] for _ in range(ROWS)]

    def put(grid, r, c, ch, col):
      if 0 <= r < ROWS and 0 <= c < COLS:
        grid[r][c] = (ch, col)

    def put_text(grid, r, c_center, text, col):
      start_c = int(round(c_center - len(text) / 2))
      for idx, ch in enumerate(text):
        put(grid, r, start_c + idx, ch, col)

    def spawn_matrix_burst(cx, cy, cols, chars, count=58, spd_max=1.35):
      for _ in range(count):
        ang = rng.uniform(0, 2 * math.pi)
        spd = rng.uniform(0.35, spd_max)
        anim_state["parts"].append({
            "x": cx, "y": cy,
            "vx": math.cos(ang) * spd * 1.35,
            "vy": math.sin(ang) * spd * 0.75 - 0.15,
            "ch": rng.choice(chars),
            "color": rng.choice(cols),
            "life": rng.randint(18, 34),
            "max_life": 34,
        })

    def flush(grid):
      for r in range(ROWS):
        for c in range(COLS):
          val = grid[r][c]
          if val != prev_buf[r][c]:
            stage.itemconfig(cells[r][c], text=val[0], fill=val[1])
            prev_buf[r][c] = val

    def draw_pullback_frame(grid, f, accent_cols, border_chars):
      # Отдаление: мерцающая рамка из символов по краям + центральный баннер
      for r in range(ROWS):
        for c in range(COLS):
          if r in (0, ROWS - 1) or c in (0, 1, COLS - 2, COLS - 1):
            if (r + c + f // 2) % 3 == 0:
              put(grid, r, c, border_chars[(r + c) % len(border_chars)], accent_cols[(r + c + f // 3) % len(accent_cols)])
            else:
              put(grid, r, c, "·", "#1E293B")
      banner = "★  У Ч И Т Е Л Ь  ★" if is_teacher else "★  В Ы Б Р А Н !  ★"
      sub_b = "✦ ✦ ✦ ✦ ✦ ✦ ✦ ✦ ✦"
      box_c = accent_cols[0]
      put_text(grid, 6, COLS / 2, "╔" + "═" * (len(banner) + 4) + "╗", box_c)
      put_text(grid, 7, COLS / 2, "║  " + banner + "  ║", "#FFFFFF")
      put_text(grid, 8, COLS / 2, "║  " + sub_b.center(len(banner)) + "  ║", accent_cols[1 % len(accent_cols)])
      put_text(grid, 9, COLS / 2, "╚" + "═" * (len(banner) + 4) + "╝", box_c)

    def tick_stage():
      try:
        if not modal["outer"].winfo_exists() or not stage.winfo_exists():
          return
      except tk.TclError:
        return
      f = anim_state["frame"]
      anim_state["frame"] += 1
      pnow = T()
      cx, cy = COLS / 2.0, ROWS / 2.0

      if ev == "winter":
        grid = make_grid(".", "#101B30")
        # Фоновый мягкий снегопад в матрице
        for k in range(18):
          sc = (k * 7 + f // 3) % COLS
          sr = (k * 5 + f // 2) % ROWS
          put(grid, sr, sc, "*" if k % 2 else "❄", "#1E3A5F" if f < 45 else "#38BDF8")

        if f < 16:
          # Акт 1: Крупный план — большая петарда на снегу с горящим фитилём
          l_sub.config(text="Поджигаем фитиль...")
          for c in range(COLS):
            put(grid, ROWS - 1, c, "▓", "#CBD5E1")
          rocket_art = (
              (5, "   /\\   ", "#EF4444"),
              (6, "  /██\\  ", "#EF4444"),
              (7, " |████| ", "#F8FAFC"),
              (8, " |▓▓▓▓| ", "#EF4444"),
              (9, " |████| ", "#F8FAFC"),
              (10, " |▓▓▓▓| ", "#FBBF24"),
              (11, "/|████|\\", "#38BDF8"),
              (12, "  \\||/  ", "#94A3B8"),
          )
          for rr, line, col in rocket_art:
            put_text(grid, rr, cx, line, col)
          # Искрящий фитиль внизу
          fuse_len = max(1, 3 - f // 5)
          for k in range(fuse_len):
            put(grid, 13 + k, int(cx), "|", "#94A3B8")
          sy = 13 + fuse_len
          for dx, dy in ((-1, 0), (1, 0), (0, 1), (-2, -1), (2, -1)):
            if rng.random() < 0.75:
              put(grid, sy + dy, int(cx) + dx, rng.choice(("*", "+", "✦", "~")), rng.choice(("#FBBF24", "#FB7185", "#FEF08A")))

        elif f < 31:
          # Акт 2: Взлёт петарды вверх с мощным шлейфом огня
          l_sub.config(text="Взлёт!..")
          t = (f - 16) / 14.0
          ry = int(round(12 - t * 9))
          put_text(grid, ry - 1, cx, "/\\", "#EF4444")
          put_text(grid, ry, cx, "|█|", "#FFFFFF")
          put_text(grid, ry + 1, cx, "|▓|", "#FBBF24")
          for k in range(1, 7):
            pr = ry + 1 + k
            spread = 1 if k < 3 else 2
            for dc in range(-spread, spread + 1):
              if rng.random() < 0.8:
                ch = rng.choice(("█", "▓", "*", ":", ".")) if k < 4 else rng.choice(("*", "+", ".", ":"))
                col = "#FEF08A" if k < 2 else ("#F97316" if k < 4 else "#EF4444")
                put(grid, pr, int(cx) + dc, ch, col)

        elif f < 46:
          # Акт 3: Большой взрыв салютом на всю матрицу!
          l_sub.config(text="БУМ!")
          if f == 31:
            spawn_matrix_burst(cx, 5.5, ("#EF4444", "#FBBF24", "#38BDF8", "#22C55E", "#EC4899", "#FFFFFF"), ("@", "#", "✦", "*", "+", ":"), count=68, spd_max=1.55)
          elif f == 36:
            spawn_matrix_burst(cx - 10, 6.5, ("#38BDF8", "#FBBF24", "#FFFFFF"), ("✦", "*", "+", "❄"), count=36, spd_max=1.2)
            spawn_matrix_burst(cx + 10, 6.5, ("#EC4899", "#22C55E", "#FBBF24"), ("✦", "*", "+", "❄"), count=36, spd_max=1.2)
          # Ударная волна
          rad = (f - 31) * 1.45
          for r in range(ROWS):
            for c in range(COLS):
              dist = math.hypot((c - cx) * 0.65, r - 5.5)
              if abs(dist - rad) < 0.9:
                put(grid, r, c, rng.choice(("✦", "*", "#")), "#FDE047")

        else:
          # Акт 4: Отдаляемся — огни к краям, человек появляется
          if f == 46:
            reveal_final()
          draw_pullback_frame(grid, f, ("#38BDF8", "#FBBF24", "#EF4444", "#22C55E"), ("❄", "✦", "*"))

      elif ev == "easter":
        grid = make_grid(".", "#0C1E15")
        if f < 17:
          l_sub.config(text="Кролик несёт яйцо...")
          for c in range(COLS):
            put(grid, ROWS - 1, c, rng.choice(("w", "v", ",")), "#16A34A")
          hop = 1 if (f % 4) in (1, 2) else 0
          bx = min(14, 3 + f)
          bunny = (("(\\_/)", "#FFFFFF"), ("( •_•)", "#F9A8D4"), ("/ >██\\", "#FFFFFF"))
          for i, (ln, col) in enumerate(bunny):
            put_text(grid, 11 + i - hop, bx, ln, col)
          # Крупное узорчатое пасхальное яйцо
          egg = (
              (5, "  .---.  ", "#FDE047"),
              (6, " /░░░░░\\ ", "#F472B6"),
              (7, "|▒▒███▒▒|", "#A78BFA"),
              (8, "|▓▓▓▓▓▓▓|", "#34D399"),
              (9, "|▒▒███▒▒|", "#FDE047"),
              (10, " \\░░░░░/ ", "#38BDF8"),
              (11, "  '---'  ", "#FDE047"),
          )
          for rr, ln, col in egg:
            put_text(grid, rr, cx + 4, ln, col)
        elif f < 30:
          l_sub.config(text="Яйцо трескается!..")
          wob = -1 if f % 2 else 1
          egg = (
              (5, "  .---.  ", "#FDE047"),
              (6, " /░⚡░░░\\ ", "#F472B6"),
              (7, "|▒▒⚡██▒▒|", "#FFFFFF"),
              (8, "|▓▓⚡▓▓▓▓|", "#34D399"),
              (9, "|▒▒⚡██▒▒|", "#FDE047"),
              (10, " \\░░░░░/ ", "#38BDF8"),
          )
          for rr, ln, col in egg:
            put_text(grid, rr, cx + wob, ln, col)
        elif f < 46:
          l_sub.config(text="Сюрприз!")
          if f == 30:
            spawn_matrix_burst(cx, cy, ("#F472B6", "#FDE047", "#A78BFA", "#34D399", "#38BDF8", "#FFFFFF"), ("✿", "❀", "✦", "*", "+", "♦"), count=64, spd_max=1.45)
        else:
          if f == 46:
            reveal_final()
          draw_pullback_frame(grid, f, ("#34D399", "#F472B6", "#FDE047", "#A78BFA"), ("✿", "✦", "*"))

      elif ev == "may":
        grid = make_grid(".", "#17112B")
        if f < 30:
          l_sub.config(text="Последний звонок...")
          sw = int(round(math.sin(f * 0.55) * 3))
          bell = (
              (3, "   /\\   ", "#EC4899"),
              (4, "  >██<  ", "#DB2777"),
              (5, "  .──.  ", "#FDE047"),
              (6, " /████\\ ", "#FBBF24"),
              (7, "|██████|", "#FBBF24"),
              (8, "|▓▓▓▓▓▓|", "#F59E0B"),
              (9, "|██████|", "#FBBF24"),
              (10, "/══════\\", "#FDE047"),
              (11, "   ()   ", "#D97706"),
          )
          for rr, ln, col in bell:
            put_text(grid, rr, cx + sw, ln, col)
          if f >= 12:
            wave = (f - 12) % 6
            for dr in (-2, 0, 2):
              put(grid, 7 + dr, int(cx - 8 - wave * 2), "(", "#F9A8D4")
              put(grid, 7 + dr, int(cx + 8 + wave * 2), ")", "#F9A8D4")
        elif f < 46:
          l_sub.config(text="Цветущий салют!")
          if f == 30:
            spawn_matrix_burst(cx, cy, ("#F9A8D4", "#EC4899", "#FBBF24", "#FFFFFF", "#FDE047"), ("❀", "✿", "✦", "*", "+"), count=66, spd_max=1.5)
        else:
          if f == 46:
            reveal_final()
          draw_pullback_frame(grid, f, ("#EC4899", "#FBBF24", "#F9A8D4", "#A78BFA"), ("❀", "✦", "*"))

      elif ev == "sept1":
        grid = make_grid(".", "#1C130C")
        if f < 30:
          l_sub.config(text="Осенний вихрь...")
          rad = max(2.0, (1.0 - f / 30.0) * 18.0)
          cols = ("#EA580C", "#D97706", "#DC2626", "#EAB308")
          for k in range(16):
            ang = f * 0.34 + k * (2 * math.pi / 16)
            lc = int(round(cx + math.cos(ang) * rad * 1.15))
            lr = int(round(cy + math.sin(ang) * rad * 0.42))
            put(grid, lr, lc, rng.choice(("❦", "*", "#", "+")), cols[k % len(cols)])
          put_text(grid, int(cy) - 1, cx, " /██\\ ", "#FBBF24")
          put_text(grid, int(cy), cx, "|████|", "#F59E0B")
          put_text(grid, int(cy) + 1, cx, " \\══/ ", "#DC2626")
        elif f < 46:
          l_sub.config(text="Вспышка знаний!")
          if f == 30:
            spawn_matrix_burst(cx, cy, ("#EA580C", "#D97706", "#DC2626", "#FBBF24", "#FDE047"), ("❦", "✦", "#", "*", "+"), count=66, spd_max=1.5)
        else:
          if f == 46:
            reveal_final()
          draw_pullback_frame(grid, f, ("#F59E0B", "#EA580C", "#DC2626", "#FDE047"), ("❦", "✦", "*"))

      else:
        # Стандартная тема: цифровой дождь матрицы -> схождение импульса -> взрыв -> отдаление
        grid = make_grid(" ", MATRIX_BG)
        glyphs = ("0", "1", "✦", "◆", ":", "·")
        for c in range(COLS):
          if c % 2 == 0:
            hr = (anim_state["rain"][c] + f) % ROWS
            for d in range(4):
              rr = (hr - d) % ROWS
              col = "#60A5FA" if d == 0 else ("#2563EB" if d == 1 else "#1E3A8A")
              put(grid, rr, c, glyphs[(c + rr + f) % len(glyphs)], col)
        if f < 22:
          l_sub.config(text="Сканируем матрицу...")
          # Крупный сходящийся символ/конверт в центре
          span = max(2, 16 - int(f * 0.7))
          put(grid, int(cy), int(cx - span), ">", "#38BDF8")
          put(grid, int(cy), int(cx + span), "<", "#38BDF8")
          put_text(grid, int(cy) - 1, cx, "┌───────┐", "#60A5FA")
          put_text(grid, int(cy), cx, "│ ✦ ◆ ✦ │" if f % 4 < 2 else "│ ◆ ✦ ◆ │", "#FBBF24")
          put_text(grid, int(cy) + 1, cx, "└───────┘", "#60A5FA")
        elif f < 31:
          l_sub.config(text="Импульс заряжен!")
          put_text(grid, int(cy) - 1, cx, "╔═══════╗", "#FFFFFF")
          put_text(grid, int(cy), cx, "║███████║", "#38BDF8")
          put_text(grid, int(cy) + 1, cx, "╚═══════╝", "#FFFFFF")
        elif f < 46:
          l_sub.config(text="Запуск!")
          if f == 31:
            spawn_matrix_burst(cx, cy, ("#38BDF8", "#60A5FA", "#FBBF24", "#A78BFA", "#FFFFFF"), ("@", "#", "✦", "*", "+", "◆"), count=66, spd_max=1.55)
        else:
          if f == 46:
            reveal_final()
          draw_pullback_frame(grid, f, ("#38BDF8", "#FBBF24", "#60A5FA", "#A78BFA"), ("✦", "◆", "*"))

      # Отрисовка частиц матрицы (взрыв и отдаление)
      alive_p = []
      for pt in anim_state["parts"]:
        pt["life"] -= 1
        if pt["life"] <= 0:
          continue
        pt["x"] += pt["vx"]
        pt["y"] += pt["vy"]
        pt["vy"] += 0.03
        pt["vx"] *= 0.985
        # При отдалении после 46 кадра частицы слегка ускоряются к краям
        if f >= 46:
          pt["vx"] += (pt["x"] - cx) * 0.015
          pt["vy"] += (pt["y"] - cy) * 0.015
        put(grid, int(round(pt["y"])), int(round(pt["x"])), pt["ch"], pt["color"])
        alive_p.append(pt)
      anim_state["parts"] = alive_p

      flush(grid)
      if f < 85 or alive_p:
        anim_state["job"] = root.after(40, tick_stage)

    def stop_stage(e=None):
      if anim_state["job"] is not None:
        try:
          root.after_cancel(anim_state["job"])
        except tk.TclError:
          pass
        anim_state["job"] = None

    modal["outer"].bind("<Destroy>", lambda e: stop_stage() if e.widget is modal["outer"] else None, add="+")
    tick_stage()

    def ref():
      pnow = T()
      stage.config(highlightbackground=pnow["BORDER"])
      l_cap.config(bg=pnow["CARD"], fg=pnow["MUTED"])
      if anim_state["revealed"]:
        l_name.config(bg=pnow["CARD"], fg=pnow["ORANGE"] if is_teacher else pnow["PRIMARY"])
        l_sub.config(bg=pnow["CARD"], fg=pnow["MUTED"] if is_teacher else pnow["VIOLET"])
      else:
        l_name.config(bg=pnow["CARD"], fg=pnow["MUTED"])
        l_sub.config(bg=pnow["CARD"], fg=pnow["MUTED"])
      chip.config(bg=pnow["CHIP_BG"], highlightbackground=pnow["BORDER"])
      l_c1.config(bg=pnow["CHIP_BG"], fg=pnow["TEAL"])
      l_c2.config(bg=pnow["CHIP_BG"], fg=pnow["MUTED"])
      btns.config(bg=pnow["CARD"])
      b_again.refresh_theme()
      b_cls.refresh_theme()

    modal["refreshers"].append(ref)

  btn_sel_all = RoundedBtn(
      dock_inner, "Выбрать всех", do_select_all, variant="soft", size=10,
      padx=14, pady=9, bg_key="SURFACE",
  )  # fmt: skip
  btn_sel_all.pack(side="left", padx=(0, 8))

  btn_add_stu = RoundedBtn(
      dock_inner, "+ Ученик", open_add_student_modal, variant="add", size=10,
      padx=14, pady=9, bg_key="SURFACE",
  )  # fmt: skip
  btn_add_stu.pack(side="left", padx=(0, 8))

  btn_reset = RoundedBtn(
      dock_inner, "Обнулить оценки", do_reset_grades, variant="soft_danger",
      size=10, padx=14, pady=9, bg_key="SURFACE",
  )  # fmt: skip
  btn_reset.pack(side="left")

  btn_go = RoundedBtn(
      dock_inner, "▶ Выбрать", run_selection, variant="primary", size=12,
      padx=24, pady=10, radius=12, bg_key="SURFACE",
  )  # fmt: skip
  btn_go.pack(side="right")

  tog_eq = PillToggle(
      dock_inner, state["equal_chances"], text="Уравнять шансы",
      bg_key="SURFACE", size=10,
  )  # fmt: skip
  tog_eq.pack(side="right", padx=(0, 18))

  def refresh_workspace():
    pn = T()
    root.config(bg=pn["BG"])
    app_container.config(bg=pn["BG"])
    shell.config(bg=pn["BG"])
    sidebar.config(bg=pn["SURFACE"])
    sb_div.config(bg=pn["BORDER"])
    main_area.config(bg=pn["BG"])
    sb_brand.config(bg=pn["SURFACE"])
    brand_title.config(bg=pn["SURFACE"], fg=pn["TEXT"])
    sb_cls_head.config(bg=pn["SURFACE"])
    lbl_cls_hdr.config(bg=pn["SURFACE"], fg=pn["MUTED"])
    btn_new_cls.refresh_theme()
    sb_list_wrap.config(bg=pn["SURFACE"])
    sb_sep.config(bg=pn["BORDER"])
    sb_foot.config(bg=pn["SURFACE"])
    btn_sb_guest.refresh_theme()
    user_card.config(bg=pn["CARD"], highlightbackground=pn["BORDER"])
    lbl_user.config(bg=pn["CARD"], fg=pn["TEXT"])
    btn_logout.refresh_theme()
    top_header.config(bg=pn["SURFACE"])
    top_sep.config(bg=pn["BORDER"])
    th_left.config(bg=pn["SURFACE"])
    lbl_active_cls.config(bg=pn["SURFACE"], fg=pn["TEXT"])
    btn_rename_cls.refresh_theme()
    count_pill.config(bg=pn["CHIP_BG"], highlightbackground=pn["BORDER"])
    lbl_counts.config(bg=pn["CHIP_BG"], fg=pn["PRIMARY"])
    th_right.config(bg=pn["SURFACE"])
    search_wrap.config(bg=pn["SURFACE"])
    search_entry.refresh_theme()
    refresh_ws_theme_bar()
    bottom_dock.config(bg=pn["SURFACE"])
    bottom_sep.config(bg=pn["BORDER"])
    dock_inner.config(bg=pn["SURFACE"])
    btn_sel_all.refresh_theme()
    btn_add_stu.refresh_theme()
    btn_reset.refresh_theme()
    btn_go.refresh_theme()
    tog_eq.refresh_theme()
    cv_wrap.config(bg=pn["BG"])
    canvas.config(bg=pn["BG"])
    hit_badge.config(bg=pn["CARD"], fg=pn["MUTED"], highlightbackground=pn["BORDER"])
    render_sidebar_classes()
    render_class_workspace()
    scene.ensure_loop()

  register_theme_listener(shell, refresh_workspace)
  shell.bind("<Destroy>", lambda e: scene.stop() if e.widget is shell else None)

  root.update_idletasks()
  render_sidebar_classes()
  render_class_workspace()


root.bind("<Escape>", lambda e: close_top_modal())
show_login_screen()
root.mainloop()
