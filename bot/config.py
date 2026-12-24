import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(os.environ.get("DOTENV_PATH"), override=True)

BASE_DIR = Path(__file__).resolve().parent.parent

BOT_TOKEN: str = os.environ["BOT_TOKEN"]
ADMIN_ROLE_ID: int | None = (
    int(os.environ["ADMIN_ROLE_ID"]) if os.environ.get("ADMIN_ROLE_ID") else None
)
ANNOUNCEMENT_CHANNEL_ID: int | None = (
    int(os.environ["ANNOUNCEMENT_CHANNEL_ID"])
    if os.environ.get("ANNOUNCEMENT_CHANNEL_ID")
    else None
)
# Channel where chip withdraw/deposit requests are posted for admins to action.
WITHDRAW_CHANNEL_ID: int | None = (
    int(os.environ["WITHDRAW_CHANNEL_ID"])
    if os.environ.get("WITHDRAW_CHANNEL_ID")
    else None
)
# Panem Network bot's internal API, used to move Panars directly for /deposit and /withdraw.
# Leave unset to keep the manual admin-request flow.
PANEM_NETWORK_URL: str | None = os.environ.get("PANEM_NETWORK_URL") or None
PANEM_NETWORK_API_KEY: str | None = os.environ.get("PANEM_NETWORK_API_KEY") or None
# The only server where Panem Sportsbook works. The app can be added anywhere,
# but commands, components and the Activity refuse to run outside this guild.
MAIN_GUILD_ID: int = int(os.environ.get("MAIN_GUILD_ID", "706281858253717554"))
MAIN_SERVER_INVITE: str = "https://discord.gg/sunriseonthereaping"
WRONG_SERVER_MESSAGE: str = (
    f"You cannot do this here, join the main server to use Panem Sportsbook. "
    f"{MAIN_SERVER_INVITE}"
)

DEV_GUILD_ID: int | None = (
    int(os.environ["DEV_GUILD_ID"]) if os.environ.get("DEV_GUILD_ID") else None
)

# New members are seeded with Bonus Chip credit (signup_bonus_bet_amount) instead
# of real chips, so the real-chip starting balance defaults to 0. Admins can
# raise it from the settings UI / `/admin settings default_chips`.
DEFAULT_CHIPS: int = int(os.environ.get("DEFAULT_CHIPS", "0"))
CASHOUT_ALLOWED: bool = os.environ.get("CASHOUT_ALLOWED", "false").lower() == "true"
CASHOUT_RATE: float = float(os.environ.get("CASHOUT_RATE", "0.65"))
# Maximum chips a single bet / a parlay is allowed to pay out on a win, regardless
# of wager or odds. Kept separate since parlays compound odds across legs and can
# reach far larger multipliers than any one market. Both are admin-adjustable at
# runtime (GameSetting overrides these) — see bot/utils/payout_caps.py.
SINGLE_PAYOUT_CAP: int = int(os.environ.get("SINGLE_PAYOUT_CAP", "10000000"))
PARLAY_PAYOUT_CAP: int = int(os.environ.get("PARLAY_PAYOUT_CAP", "10000000"))

# Public base URL of the web app (used by /play to link the standalone Activity).
WEB_BASE_URL: str | None = (os.environ.get("WEB_BASE_URL") or "").rstrip("/") or None

# Anchors the data directory only — the actual per-guild files are named
# sportsbook_<guild_id>.db alongside this path. The filename here is never used
# directly (the bot is fully multi-guild; each server gets its own DB).
DB_PATH: str = os.environ.get("DB_PATH") or str(BASE_DIR / "data" / "sportsbook.db")
# Uploaded assets (e.g. tribute face claims) are saved here and served by the web app
# at /uploads/<filename>. Discord's CDN attachment URLs — including ones reposted to a
# "permanent" channel — all carry a signed ex/is/hm expiry and go dead after ~24h, so
# uploads must be persisted locally rather than storing any cdn.discordapp.com URL.
UPLOADS_DIR: Path = Path(
    os.environ.get("UPLOADS_DIR") or str(Path(DB_PATH).parent / "uploads")
)
FONTS_DIR: Path = Path(
    os.environ.get("FONTS_DIR") or str(BASE_DIR / "assets" / "fonts")
)
LOGO_PATH: Path = Path(os.environ.get("LOGO_PATH") or str(BASE_DIR / "panem.png"))

# Lemonade local-AI server (https://github.com/lemonade-sdk/lemonade)
LEMONADE_BASE_URL: str = os.environ.get("LEMONADE_BASE_URL", "http://localhost:13305")
LEMONADE_MODEL: str = os.environ.get("LEMONADE_MODEL", "auto")
# Context window override passed as num_ctx to llama-server; 0 = use server default.
LEMONADE_CTX_SIZE: int = int(os.environ.get("LEMONADE_CTX_SIZE", "32768"))
# HTTP timeout (seconds) for a single Lemonade inference call.
LEMONADE_TIMEOUT: float = float(os.environ.get("LEMONADE_TIMEOUT", "600"))
