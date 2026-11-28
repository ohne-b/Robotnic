import discord
from discord.ext import commands
from cogs.control_vc.member_actions import context_menus
from cogs.control_vc.member_actions.room_bans import enforce_room_ban
from config.i18n import t, command_kwargs, context_menu_kwargs


class Control_Vc_cog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    room_ban = discord.SlashCommandGroup(
        **command_kwargs("commands.room_ban"),
        default_member_permissions=discord.Permissions(administrator=True),
        contexts={discord.InteractionContextType.guild},
    )

    @room_ban.command(**command_kwargs("commands.room_ban.add"))
    async def add_room_ban(self, ctx: discord.ApplicationContext, member: discord.Member):
        lang = self.bot.repos.guild_settings.get_language(ctx.guild_id)
        if not ctx.guild or not ctx.author.guild_permissions.administrator:
            await ctx.respond(t("room_ban.admin_only", lang), ephemeral=True)
            return
        if member.bot or member.guild_permissions.administrator:
            await ctx.respond(t("room_ban.invalid_target", lang), ephemeral=True)
            return

        await ctx.defer(ephemeral=True)
        self.bot.repos.temp_room_bans.add(ctx.guild_id, member.id)
        key = "room_ban.added"
        if member.voice and member.voice.channel:
            if not await enforce_room_ban(self.bot, member, member.voice.channel):
                key = "room_ban.disconnect_failed"
        await ctx.respond(t(key, lang, mention=member.mention), ephemeral=True)

    @room_ban.command(**command_kwargs("commands.room_ban.remove"))
    async def remove_room_ban(self, ctx: discord.ApplicationContext, member: discord.Member):
        lang = self.bot.repos.guild_settings.get_language(ctx.guild_id)
        if not ctx.guild or not ctx.author.guild_permissions.administrator:
            await ctx.respond(t("room_ban.admin_only", lang), ephemeral=True)
            return

        removed = self.bot.repos.temp_room_bans.remove(ctx.guild_id, member.id)
        key = "room_ban.removed" if removed else "room_ban.not_banned"
        await ctx.respond(t(key, lang, mention=member.mention), ephemeral=True)

    # RIGHT CLICK USER -> APPS -> BAN USER
    @discord.user_command(**context_menu_kwargs("commands.ban_user"))
    async def ban_user(
        self,
        ctx: discord.ApplicationContext,
        user: discord.Member
    ):
        await context_menus.ban_user(self.bot, ctx, user)

    # RIGHT CLICK USER -> APPS -> ALLOW USER
    @discord.user_command(**context_menu_kwargs("commands.allow_user"))
    async def allow_user(
        self,
        ctx: discord.ApplicationContext,
        user: discord.Member
    ):
        await context_menus.allow_user(self.bot, ctx, user)

    @discord.user_command(**context_menu_kwargs("commands.mute_user"))
    async def mute_user(
        self,
        ctx: discord.ApplicationContext,
        user: discord.Member
    ):
        await context_menus.mute_user(self.bot, ctx, user)

    @discord.user_command(**context_menu_kwargs("commands.deafen_user"))
    async def deafen_user(
        self,
        ctx: discord.ApplicationContext,
        user: discord.Member
    ):
        await context_menus.deafen_user(self.bot, ctx, user)

    @discord.user_command(**context_menu_kwargs("commands.unmute_and_undeafen_user"))
    async def unmute_and_undeafen_user(
        self,
        ctx: discord.ApplicationContext,
        user: discord.Member
    ):
        await context_menus.unmute_and_undeafen_user(self.bot, ctx, user)


def setup(bot):
    bot.add_cog(Control_Vc_cog(bot))
