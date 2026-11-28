import discord
from cogs.control_vc.member_actions.room_bans import enforce_room_ban, is_room_banned
from cogs.manage_vcs.owner_role import give_owner_role, remove_owner_role
from cogs.manage_vcs.owner_prefix import give_owner_prefix, remove_owner_prefix
from cogs.manage_vcs.update_name import update_channel_name_and_control_msg
from config.i18n import t


class GiveOwnershipView(discord.ui.View):
    def __init__(self, bot, channel):
        super().__init__(timeout=60)
        self.bot = bot
        self.channel = channel
        self.message = None
        lang = bot.repos.guild_settings.get_language(channel.guild.id)
        self.lang = lang

        class SelectUserMenu(discord.ui.Select):
            def __init__(self, bot, channel):
                self.bot = bot
                self.channel = channel

                owner_id = self.bot.repos.temp_channels.get_info(channel.id).owner_id

                options = []
                options.append(
                    discord.SelectOption(
                        label=t("control.give.noone", lang),
                        description=f"",
                        value=f"None",
                        emoji="❌"
                    )
                )
                for member in channel.members:
                    if member.id == owner_id or is_room_banned(self.bot, member):
                        continue
                    options.append(
                        discord.SelectOption(
                            label=f"{member.display_name}",
                            description=f"",
                            value=f"{member.id}",
                            emoji="👥"
                        )
                    )

                super().__init__(placeholder=t("control.give.placeholder", lang), options=options, min_values=1, max_values=1)

            async def callback(self, interaction: discord.Interaction):
                owner_perms = {'connect': True, 'view_channel': True}
                if self.values[0] == "None":
                    selected_member = None

                    embed = discord.Embed(
                        title=t("control.give.released_title", lang),
                        description=t("control.give.released_description", lang),
                        color=0x00ff00
                    )
                    embed.set_footer(text=t("common.disappear_seconds", lang, seconds=20))
                    await interaction.response.send_message(embed=embed, ephemeral=True, delete_after=20)

                    self.bot.repos.temp_channels.set_owner_id(self.channel.id, None)
                    await enforce_room_ban(self.bot, interaction.user, self.channel)
                    await remove_owner_role(self.bot, interaction.user)
                    await remove_owner_prefix(self.bot, interaction.user)

                    await self.bot.EmbedUpdateScheduler.schedule(self.channel)

                else:
                    selected_member = interaction.guild.get_member(int(self.values[0]))

                if selected_member:
                    if is_room_banned(self.bot, selected_member):
                        await interaction.response.send_message(t("room_ban.transfer_blocked", lang), ephemeral=True)
                        return
                    await self.channel.set_permissions(
                        selected_member,
                        **owner_perms
                    )

                    self.bot.repos.temp_channels.set_owner_id(self.channel.id, selected_member.id)
                    await enforce_room_ban(self.bot, interaction.user, self.channel)
                    await give_owner_role(self.bot, selected_member)
                    await give_owner_prefix(self.bot, selected_member)
                    await remove_owner_role(self.bot, interaction.user)
                    await remove_owner_prefix(self.bot, interaction.user)
                    await update_channel_name_and_control_msg(self.bot, [self.channel.id])

                    embed = discord.Embed(
                        title=t("control.give.transferred_title", lang),
                        description=t("control.give.transferred_description", lang, mention=selected_member.mention),
                        color=0x00ff00
                    )
                    embed.set_footer(text=t("common.disappear_seconds", lang, seconds=20))
                    await interaction.response.send_message(embed=embed, ephemeral=True, delete_after=20)

                    embed = discord.Embed(
                        title=t("control.give.new_owner_title", lang),
                        description=t("control.give.new_owner_description", lang),
                        color=discord.Color.blue()
                    )
                    embed.set_footer(text=t("common.disappear_seconds", lang, seconds=60))
                    await self.channel.send(f"{selected_member.mention}", embed=embed, delete_after=60)

        self.add_item(SelectUserMenu(bot, self.channel))

    async def send_initial_message(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=t("control.give.title", self.lang),
            description=t("control.give.description", self.lang),
            footer=discord.EmbedFooter(t("control.give.footer", self.lang)),
            color=0x00ff00
        )
        self.message = await interaction.followup.send(embed=embed, view=self, ephemeral=True, wait=True)  # wait ensures that self.message is set before continuing

    async def on_timeout(self):
        if self.message:
            try:
                await self.message.delete()
            except discord.NotFound:
                pass
