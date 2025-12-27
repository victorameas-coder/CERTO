import discord
from discord import app_commands
from discord.ext import commands

from config import TOKEN, GUILD_ID, CATEGORY_ID, STAFF_ROLE_ID

# Intents
intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True  # privileged intent

bot = commands.Bot(command_prefix="!", intents=intents)
tickets_abertos = set()


@bot.event
async def on_ready():
    await bot.wait_until_ready()  # garante que todos os guilds carregaram
    print(f"🟢 Bot conectado como {bot.user}")

    # Depuração: mostrar todos os guilds que o bot consegue ver
    print("Guilds disponíveis:", bot.guilds)

    guild = bot.get_guild(GUILD_ID)
    if guild is None:
        # Bot não tem acesso ao guild, sincroniza globalmente
        await bot.tree.sync()
        print("⚠️ Bot não tem acesso ao guild, comandos registrados globalmente")
    else:
        try:
            await bot.tree.sync(guild=guild)
            print(f"🔁 Slash commands sincronizados no servidor: {guild.name}")
        except discord.errors.Forbidden:
            # Caso ainda dê erro, sincroniza globalmente
            await bot.tree.sync()
            print("⚠️ Erro de permissão, comandos sincronizados globalmente")


# Views e selects
class FecharTicketView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=None)
        self.user_id = user_id

    @discord.ui.button(label="🔒 Fechar Ticket", style=discord.ButtonStyle.red)
    async def fechar(self, interaction: discord.Interaction, button: discord.ui.Button):
        tickets_abertos.discard(self.user_id)
        await interaction.channel.delete()


class TicketSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Reset de HWID",
                description="Solicitar reset de hardware ID",
                emoji="🔧"
            ),
            discord.SelectOption(
                label="Problema com o produto",
                description="Erro, falha ou mau funcionamento",
                emoji="🧩"
            ),
            discord.SelectOption(
                label="Dúvidas comuns",
                description="Perguntas gerais",
                emoji="❓"
            ),
        ]

        super().__init__(
            placeholder="Selecione o motivo do atendimento",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        user = interaction.user
        if user.id in tickets_abertos:
            await interaction.response.send_message(
                "❌ Você já possui um ticket aberto.",
                ephemeral=True
            )
            return

        motivo = self.values[0]
        guild = interaction.guild
        categoria = guild.get_channel(CATEGORY_ID)
        staff_role = guild.get_role(STAFF_ROLE_ID)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            staff_role: discord.PermissionOverwrite(view_channel=True, send_messages=True),
        }

        canal = await guild.create_text_channel(
            name=f"ticket-{user.name}",
            category=categoria,
            overwrites=overwrites
        )

        tickets_abertos.add(user.id)

        embed = discord.Embed(
            title="🎟 Ticket Aberto",
            description=(
                f"**Usuário:** {user.mention}\n"
                f"**Categoria:** `{motivo}`\n\n"
                "Descreva seu problema com o máximo de detalhes possível.\n"
                "Nossa equipe responderá em breve."
            ),
            color=discord.Color.green()
        )

        await canal.send(embed=embed, view=FecharTicketView(user.id))

        await interaction.response.send_message(
            f"✅ Ticket criado: {canal.mention}",
            ephemeral=True
        )


class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())


@bot.tree.command(name="painel", description="Criar painel de tickets")
@app_commands.guilds(discord.Object(id=GUILD_ID))
@app_commands.checks.has_permissions(administrator=True)
async def painel(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Norwy Community ┃ Central de Suporte",
        description=(
            "-# Seja bem-vindo(a) ao nosso sistema oficial de atendimento.\n"
            "-# Para agilizar seu atendimento, selecione abaixo o motivo do contato."
        ),
        color=discord.Color.blurple()
    )

    await interaction.channel.send(embed=embed, view=TicketView())
    await interaction.response.send_message(
        "✅ Painel criado com sucesso.",
        ephemeral=True
    )


bot.run(TOKEN)
