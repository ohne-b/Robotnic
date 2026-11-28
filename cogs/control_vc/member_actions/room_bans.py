import logging
import discord

logger = logging.getLogger(__name__)


def is_room_banned(bot, member):
    return (
        not member.bot
        and bot.repos.temp_room_bans.contains(member.guild.id, member.id)
        and not member.guild_permissions.administrator
    )


def is_blocked_from_room(bot, member, channel):
    if not is_room_banned(bot, member):
        return False
    room = bot.repos.temp_channels.get_info(channel.id)
    return room is not None and room.owner_id != member.id


async def enforce_room_ban(bot, member, channel):
    if not member.voice or member.voice.channel != channel or not is_blocked_from_room(bot, member, channel):
        return True
    try:
        await member.move_to(None)
    except discord.HTTPException:
        logger.warning("Could not disconnect member %s from temp room %s", member.id, channel.id, exc_info=True)
        return False
    return True


async def enforce_existing_room_bans(bot):
    for channel_id in bot.repos.temp_channels.get_ids():
        channel = bot.get_channel(channel_id)
        if isinstance(channel, discord.VoiceChannel):
            for member in channel.members:
                await enforce_room_ban(bot, member, channel)
