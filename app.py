import discord
from discord.ext import tasks, commands
import aiohttp
import json
import os
import asyncio

# ==================================================
# 1. KONFIGURASI UTAMA
# ==================================================

DISCORD_TOKEN = "FAKE_DISCORD_TOKEN_EXAMPLE"
CTFD_URL = "https://ctf.example.com"
CTFD_API_KEY = "ctfd_FAKE_API_KEY_EXAMPLE"
POLL_INTERVAL = 10  # detik

# ==================================================
# 2. MAPPING CHANNEL PER KATEGORI
# ==================================================

CHANNEL_MAP = {
    "binary-explotation": 111111111111111111,
    "crypto": 222222222222222222,
    "forensic": 333333333333333333,
    "miscellaneous": 444444444444444444,
    "reverse-engineering": 555555555555555555,
    "web-explotation": 666666666666666666,
    "announcement": 777777777777777777,
    "welcome": 888888888888888888
}

# ==================================================
# 3. BOT SETUP
# ==================================================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

headers = {
    "Authorization": f"Bearer {CTFD_API_KEY}",
    "Content-Type": "application/json"
}

# ==================================================
# 4. CACHE (ANTI DOBEL NOTIF)
# ==================================================

CACHE_FILE = "solved_cache.json"

def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r") as f:
                return json.load(f)
        except:
            pass
    return {}

def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f)

memory_cache = load_cache()

# ==================================================
# 5. FETCH HELPER
# ==================================================

async def fetch_ctfd(session, endpoint):
    try:
        async with session.get(
            f"{CTFD_URL}{endpoint}",
            headers=headers,
            timeout=10
        ) as resp:
            if resp.status == 200:
                return await resp.json()
    except Exception as e:
        print(f"[FETCH ERROR] {endpoint}: {e}")
    return None

# ==================================================
# 6. WELCOME MESSAGE
# ==================================================

@bot.event
async def on_member_join(member):
    channel = bot.get_channel(CHANNEL_MAP.get("welcome"))
    if channel:
        await channel.send(
            f"Welcome {member.mention}!\n"
            f"Selamat datang di **{member.guild.name}**.\n"
            f"Good luck & hack responsibly ⚡"
        )

# ==================================================
# 7. MONITOR CTFD (INTI BOT)
# ==================================================

@tasks.loop(seconds=POLL_INTERVAL)
async def monitor_ctfd():
    global memory_cache
    await bot.wait_until_ready()

    async with aiohttp.ClientSession() as session:
        try:
            # --- A. SCOREBOARD ---
            sb_data = await fetch_ctfd(session, "/api/v1/scoreboard")
            if not sb_data or "data" not in sb_data:
                return

            scoreboard = {
                str(team["account_id"]): team
                for team in sb_data["data"]
            }

            # --- B. CHALLENGES ---
            chall_data = await fetch_ctfd(session, "/api/v1/challenges")
            if not chall_data or "data" not in chall_data:
                return

            for chall in chall_data["data"]:
                chall_id = str(chall["id"])
                chall_name = chall["name"]
                chall_cat = chall.get("category", "").lower()

                channel_id = CHANNEL_MAP.get(chall_cat)
                if not channel_id:
                    continue

                channel = bot.get_channel(channel_id)
                if not channel:
                    continue

                # --- C. SOLVES ---
                sol_json = await fetch_ctfd(
                    session,
                    f"/api/v1/challenges/{chall_id}/solves"
                )
                if not sol_json or "data" not in sol_json:
                    continue

                solves = sorted(sol_json["data"], key=lambda x: x["date"])

                if chall_id not in memory_cache:
                    memory_cache[chall_id] = []

                for idx, solve in enumerate(solves):
                    solve_num = idx + 1
                    user_id = str(solve["account_id"])
                    cache_key = f"{user_id}_{solve_num}"

                    if cache_key in memory_cache[chall_id]:
                        continue

                    team = scoreboard.get(user_id, {})
                    rank = team.get("pos", "?")
                    score = team.get("score", 0)

                    # --- TITLE & COLOR ---
                    if solve_num == 1:
                        title, color = "🥇 FIRST BLOOD", 0xff0000
                    elif solve_num == 2:
                        title, color = "🥈 SECOND BLOOD", 0xffa500
                    elif solve_num == 3:
                        title, color = "🥉 THIRD BLOOD", 0xffff00
                    else:
                        title, color = f"✔️ Solve ke-{solve_num}", 0x00ff00

                    # --- EMBED ---
                    embed = discord.Embed(
                        title=f"{title} — {chall_name}",
                        color=color
                    )

                    embed.description = (
                        f"**{solve['name']}** menyelesaikan tantangan "
                        f"**{chall_cat.upper()}**!"
                    )

                    embed.add_field(
                        name="📊 Peringkat",
                        value=f"**#{rank}, {score} pts**",
                        inline=False
                    )

                    embed.set_footer(text=f"Total Solves: {solve_num}")

                    await channel.send(embed=embed, silent=True)

                    memory_cache[chall_id].append(cache_key)
                    save_cache(memory_cache)

                    await asyncio.sleep(1)

        except Exception as e:
            print(f"[ERROR] {e}")

# ==================================================
# 8. COMMAND ADMIN
# ==================================================

@bot.command(name="jarkom")
@commands.has_permissions(administrator=True)
async def jarkom(ctx, *, pesan: str):
    channel = bot.get_channel(CHANNEL_MAP.get("announcement"))
    if channel:
        await channel.send(pesan)
        await ctx.send("✅ Jarkom terkirim.")

# ==================================================
# 9. READY
# ==================================================

@bot.event
async def on_ready():
    print(f"[BOT AKTIF] {bot.user.name}")
    if not monitor_ctfd.is_running():
        monitor_ctfd.start()

bot.run(DISCORD_TOKEN)
