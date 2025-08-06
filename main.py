import discord
import requests
import aiohttp
import asyncio
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timezone
from urllib.parse import quote  # for safe URL encoding

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="$", help_command=None, intents=intents)

def format_number(number):
    if not isinstance(number, (int, float)):
        return 'N/A'
    if number >= 1_000_000_000:
        return f"{number / 1_000_000_000:.2f}".rstrip('0').rstrip('.') + "B"
    elif number >= 1_000_000:
        return f"{number / 1_000_000:.2f}".rstrip('0').rstrip('.') + "M"
    else:
        return f"{int(number):,}"

async def fetch_with_retries(session, url, max_retries=3, backoff_factor=2):
    for attempt in range(max_retries):
        async with session.get(url) as response:
            if response.status == 200:
                return await response.json()
            elif response.status == 429:
                retry_after = int(response.headers.get("Retry-After", 1))
                print(f"Rate limited! Retrying in {retry_after} seconds...")
                await asyncio.sleep(retry_after * backoff_factor)
            else:
                print(f"API request failed: {response.status}")
                return None
    return None

# ✅ URL Shortener using is.gd
async def shorten_url(url):
    api_url = f"https://is.gd/create.php?format=simple&url={quote(url)}"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(api_url) as response:
                if response.status == 200:
                    return await response.text()
                else:
                    print(f"URL shortening failed with status code {response.status}")
                    return None
        except Exception as e:
            print(f"An error occurred while shortening URL: {e}")
            return None

@bot.command()
async def stats(ctx, user: discord.Member = None):
    target_id = user.id if user else ctx.author.id
    url = f"https://api.injuries.lu/v1/public/user?userId={target_id}"

    async with aiohttp.ClientSession() as session:
        data = await fetch_with_retries(session, url)

    if data is None:
        print(f"Failed to fetch data for user {target_id}, sending default stats.")
        data = {}


    for key, header in [
        ("Normal", "Normal Stats")
    ]:
        section = data.get(key, {})
        if section:
            totals = section.get("Totals", {})
            highest = section.get("Highest", {})
            embed.add_field(name=header, value="\u200b", inline=False)

            embed.add_field(
                name="Total Stats",
                value=(
                    f"Hits: **{format_number(totals.get('Accounts', 0))}**\n"
                    f"Visits: **{format_number(totals.get('Visits', 0))}**\n"
                    f"Clicks: **{format_number(totals.get('Clicks', 0))}**"
                ),
                inline=False,
            )

            embed.add_field(
                name="Biggest Hits",
                value=(
                    f"Summary: **{format_number(highest.get('Summary', 0))}**\n"
                    f"RAP: **{format_number(highest.get('Rap', 0))}**\n"
                    f"Robux: **{format_number(highest.get('Balance', 0))}**"
                ),
                inline=False,
            )

            embed.add_field(
                name="Total Hits",
                value=(
                    f"Summary: **{format_number(totals.get('Summary', 0))}**\n"
                    f"RAP: **{format_number(totals.get('Rap', 0))}**\n"
                    f"Robux: **{format_number(totals.get('Balance', 0))}**"
                ),
                inline=False,
            )

    embed.set_footer(text=f"Requested by {ctx.author}", icon_url=ctx.author.display_avatar.url)
    embed.timestamp = datetime.now(timezone.utc)

    await ctx.send(embed=embed)

@bot.tree.command(name="hidelink", description="Hides your fake link")
@app_commands.describe(url="The URL you want to hide")
async def hidelink(interaction: discord.Interaction, url: str):
    await interaction.response.defer(ephemeral=True)
    if not any(keyword in url for keyword in ["/games", "/user", "/communities"]):
        await interaction.followup.send("**ERROR: That is not a fake Roblox link.**", ephemeral=True)
        return

    short_url = await shorten_url(url)
    if not short_url:
        await interaction.followup.send("**<a:insanityhearts:1360820649844805732> Failed to shorten the URL.**", ephemeral=True)
        return

    if "/user" in url:
        hyperlink = f"`[https*:*//www.roblox.com/users/3095250/profile]({short_url})`"
    elif "/games" in url:
        hyperlink = f"`[https_:_//www.roblox.com/share?code=80177c63cdc8614aa84be3cbd84b051a&type=Server]({short_url})`"
    elif "/communities" in url:
        hyperlink = f"`[www.roblox.com/groups/2194003353]({short_url})`"

    try:
        await interaction.user.send(hyperlink)
        embed = discord.Embed(
            title="**Your link has been hidden. Check your DMs!**",
            description="**Don't forget to remove ` at the start and end of the text on your hidden link, or else it won't work!**",
            color=discord.Color.orange()
        )
        embed.timestamp = datetime.now(timezone.utc)
        embed.set_footer(text=f"Requested by {interaction.user}", icon_url=interaction.user.display_avatar.url)
        await interaction.channel.send(embed=embed)
    except discord.Forbidden:
        await interaction.followup.send("I couldn't send you a DM. Please enable DMs and try again.", ephemeral=True)

@bot.event
async def on_ready():
    print(f'✅ Bot is ready! Logged in as {bot.user}')
    try:
        await bot.tree.sync()
        print("✅ Synced all slash commands!")
    except Exception as e:
        print(f"❌ Failed to sync commands: {e}")

    try:
        await bot.change_presence(activity=discord.Game(name="JEEZ"))
        print("✅ About Me updated!")
    except Exception as e:
        print(f"❌ Failed to update About Me: {e}")

bot.run("YOUR_BOT_TOKEN"))ver]({short_url})`"
    elif "/communities" in url:
        hyperlink = f"`[www.roblox.com/groups/2194003353]({short_url})`"

    try:
        await interaction.user.send(hyperlink)
        embed = discord.Embed(
            title="**Your link has been hidden. Check your DMs!**",
            description="**Don't forget to remove ` at the start and end of the text on your hidden link, or else it won't work!**",
            color=discord.Color.orange()
        )
        embed.timestamp = datetime.now(timezone.utc)
        embed.set_footer(text=f"Requested by {interaction.user}", icon_url=interaction.user.display_avatar.url)
        await interaction.channel.send(embed=embed)
    except discord.Forbidden:
        await interaction.followup.send("I couldn't send you a DM. Please enable DMs and try again.", ephemeral=True)

@bot.command(name='avatar')
async def avatar(ctx, member: discord.Member = None):
    """
    Sends an embed with the avatar of the target user.
    Usage: $avatar @user or $avatar
    If no user is specified, it defaults to the command invoker's avatar.
    """
    # If no member is provided, default to the command invoker
    if member is None:
        member = ctx.author

    # Create the embed
    embed = discord.Embed(
        title=f"{member.display_name}'s Avatar",
        color=discord.Color.white() # Set embed color to white
    )

    # Set the image to the user's avatar URL
    # use .url for the default avatar if they don't have a custom one
    # use .with_size(1024) to get a higher resolution avatar
    embed.set_image(url=member.avatar.url if member.avatar else member.default_avatar.url)

    # Set the footer with the requester's name
    embed.set_footer(text=f"Requested by {ctx.author.display_name}")

    # Send the embed to the channel where the command was invoked
    await ctx.send(embed=embed)

@bot.command(name='userinfo')
async def userinfo(ctx, member: discord.Member = None):
    """
    Displays detailed information about a target user (or the command invoker).
    Usage: $userinfo @user or $userinfo
    """
    if member is None:
        member = ctx.author

    # Determine embed color based on the member's top role, or a default white
    embed_color = member.top_role.color if member.top_role else discord.Color.white()

    embed = discord.Embed(
        title=f"User Info: {member.display_name}",
        color=embed_color
    )

    # Add fields to the embed
    embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d %H:%M:%S UTC"), inline=True)
    embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d %H:%M:%S UTC"), inline=True)
    
    # Get roles, excluding @everyone
    roles = [role.mention for role in member.roles if role.name != "@everyone"]
    if roles:
        embed.add_field(name="Roles", value=", ".join(roles), inline=False)
    else:
        embed.add_field(name="Roles", value="No roles", inline=False)

    embed.add_field(name="Status", value=str(member.status).capitalize(), inline=True)
    embed.add_field(name="Bot?", value="Yes" if member.bot else "No", inline=True)

    embed.set_footer(text=f"Requested by {ctx.author.display_name}")

    await ctx.send(embed=embed)

# --- Discord Command: $serverinfo ---
@bot.command(name='serverinfo')
async def serverinfo(ctx):
    """
    Displays general information about the Discord server.
    Usage: $serverinfo
    """
    guild = ctx.guild # Get the guild (server) object

    embed = discord.Embed(
        title=f"Server Info: {guild.name}",
        color=discord.Color.blue() # A nice default color for server info
    )

    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)

    embed.add_field(name="ID", value=guild.id, inline=True)
    embed.add_field(name="Owner", value=guild.owner.mention, inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Text Channels", value=len(guild.text_channels), inline=True)
    embed.add_field(name="Voice Channels", value=len(guild.voice_channels), inline=True)
    embed.add_field(name="Categories", value=len(guild.categories), inline=True)
    embed.add_field(name="Created On", value=guild.created_at.strftime("%Y-%m-%d %H:%M:%S UTC"), inline=True)
    embed.add_field(name="Verification Level", value=str(guild.verification_level).capitalize(), inline=True)
    embed.add_field(name="Boost Level", value=f"Level {guild.premium_tier} ({guild.premium_subscription_count} boosts)", inline=True)

    embed.set_footer(text=f"Requested by {ctx.author.display_name}")

    await ctx.send(embed=embed)

@bot.command(name='help')
async def help_command(ctx):
    """
    Displays a list of available bot commands.
    Usage: $help
    """
    embed = discord.Embed(
        title="Bot Commands",
        color=discord.Color.white(), # A common color for help embeds
        description=(
            "**$stats [@user or user\_id]**\n"
            "Fetch user stats (supports mentions, IDs, and replies)\n\n"
            "**$avatar [@user]**\n"
            "Get a user's avatar\n\n"
            "**$serverinfo**\n"
            "Shows the server's information\n\n"
            "**$userinfo [@user]**\n"
            "Shows the user's information\n\n"
            "**/hyperlink**\n"
            "Hides the link, removing the \"dangerous link ahead\" pop up\n\n"
            "**$help**\n"
            "Shows this message"
        )
    )
    embed.set_footer(text=f"Requested by {ctx.author.display_name}")
    await ctx.send(embed=embed)

@bot.event
async def on_ready():
    print(f'✅ Bot is ready! Logged in as {bot.user}')
    try:
        await bot.tree.sync()
        print("✅ Synced all slash commands!")
    except Exception as e:
        print(f"❌ Failed to sync commands: {e}")

    try:
        await bot.change_presence(activity=discord.Game(name="JEEZ"))
        print("✅ About Me updated!")
    except Exception as e:
        print(f"❌ Failed to update About Me: {e}")

bot.run("MTQwMjMwMzE1NTcwNTc0MTMxMg.GF9Ynt.TAKXXcolBSxw3AdsrVvbZrOx5s2pzWiUzCDCoI"))