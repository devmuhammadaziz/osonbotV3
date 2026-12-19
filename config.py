from environs import Env

env = Env()
env.read_env()

BOT_TOKEN = env.str('BOT_TOKEN')
ADMINS = [int(admin) for admin in env.list('ADMINS')]

assert BOT_TOKEN is not None, "BOT_TOKEN is not set in environment variables."
assert ADMINS is not None

DB_USER = env.str("DB_USER")
DB_PASS = env.str("DB_PASS")
DB_NAME = env.str("DB_NAME")
DB_HOST = env.str("DB_HOST")
BOT_USERNAME = env.str("BOT_USERNAME", "osonkuBot")

# Channel and Admin Group Configuration
ADMIN_GROUP_ID = env.int("ADMIN_GROUP_ID", -1002234398619)
DEFAULT_CHANNEL_ID = env.int("CHANNEL_ID", -1001916481063)

# If TEST_CHANNEL_ID is set, every region posts there instead of its own channel.
_TEST_CHANNEL_RAW = env.str("TEST_CHANNEL_ID", "").strip()
TEST_CHANNEL_ID = int(_TEST_CHANNEL_RAW) if _TEST_CHANNEL_RAW else None


def _channel_id(env_key: str, default: int) -> int:
    if TEST_CHANNEL_ID is not None:
        return TEST_CHANNEL_ID
    return env.int(env_key, default)


ANDIJON_CHANNEL_ID = _channel_id("ANDIJON_CHANNEL_ID", -1001354536408)
BUXORO_CHANNEL_ID = _channel_id("BUXORO_CHANNEL_ID", -1001931707915)
FARGONA_CHANNEL_ID = _channel_id("FARGONA_CHANNEL_ID", -1001936259107)
JIZZAX_CHANNEL_ID = _channel_id("JIZZAX_CHANNEL_ID", -1001907168333)
NAMANGAN_CHANNEL_ID = _channel_id("NAMANGAN_CHANNEL_ID", -1001979059129)
NAVOIY_CHANNEL_ID = _channel_id("NAVOIY_CHANNEL_ID", -1001861296377)
QASHQA_CHANNEL_ID = _channel_id("QASHQA_CHANNEL_ID", -1001964423395)
QORAQALPOQ_CHANNEL_ID = _channel_id("QORAQALPOQ_CHANNEL_ID", -1001933742457)
SAMARQAND_CHANNEL_ID = _channel_id("SAMARQAND_CHANNEL_ID", -1001525881310)
SIRDARYO_CHANNEL_ID = _channel_id("SIRDARYO_CHANNEL_ID", -1001397117335)
SURXON_CHANNEL_ID = _channel_id("SURXON_CHANNEL_ID", -1001705636608)
TOSHSH_CHANNEL_ID = _channel_id("TOSHSH_CHANNEL_ID", -1001916481063)
TOSHVIL_CHANNEL_ID = _channel_id("TOSHVIL_CHANNEL_ID", -1001916481063)
XORAZM_CHANNEL_ID = _channel_id("XORAZM_CHANNEL_ID", -1001766589776)

# Unique list of all channel IDs for broadcast messaging
ALL_CHANNEL_IDS = list(dict.fromkeys([
    ANDIJON_CHANNEL_ID,
    BUXORO_CHANNEL_ID,
    FARGONA_CHANNEL_ID,
    JIZZAX_CHANNEL_ID,
    NAMANGAN_CHANNEL_ID,
    NAVOIY_CHANNEL_ID,
    QASHQA_CHANNEL_ID,
    QORAQALPOQ_CHANNEL_ID,
    SAMARQAND_CHANNEL_ID,
    SIRDARYO_CHANNEL_ID,
    SURXON_CHANNEL_ID,
    TOSHSH_CHANNEL_ID,
    TOSHVIL_CHANNEL_ID,
    XORAZM_CHANNEL_ID,
]))