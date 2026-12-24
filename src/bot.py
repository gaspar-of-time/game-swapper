import discord
from discord import app_commands
import subprocess
import os
import signal
import atexit
running = None
env = os.environ.copy()

def setup():
    try:
        with open("./bot.ini", "r") as cfg:
            for line in cfg:
                temp = line.split("=")
                if ((temp[0] or temp[1]) is not None):
                    temp[1] = temp[1].replace("\n", "")
                    temp[0] = temp[0].replace(" ", "")
                    print(temp)
                    match temp[0]:
                        case "GUILD_ID":
                            global MY_GUILD
                            MY_GUILD = discord.Object(id=str(temp[1]))
                        case "BOT_ID":
                            global BOT_ID
                            BOT_ID=temp[1]
                        case "UPDATE_COMMAND":
                            global update_command
                            update_command = temp[1]
    except:
        print("Failed to read config file. Stopping.")
        quit()
    try:
        with open("./games.csv") as games:
                global name
                global command
                global choices
                name = []
                command = []
                choices = []

                #Skip first line of csv file
                next(games)

                #For each line append each element to its respective list
                for line in games:
                    temp = line.split(",")
                    if ((temp[0] or temp[1]) is not None):
                        name.append(temp[0])
                        command.append(temp[1])
                for x in sorted(name):
                    choices.append(app_commands.Choice(name=str(x),value=(x)))
    except:
        print("Failed to read games file. Stopping")
        quit()
setup()
class MyClient(discord.Client):
    # Suppress error on the User attribute being None since it fills up later
    user: discord.ClientUser

    def __init__(self, *, intents: discord.Intents):
        super().__init__(intents=intents)
        # A CommandTree is a special type that holds all the application command
        # state required to make it work. This is a separate class because it
        # allows all the extra state to be opt-in.
        # Whenever you want to work with application commands, your tree is used
        # to store and work with them.
        # Note: When using commands.Bot instead of discord.Client, the bot will
        # maintain its own tree instead.
        self.tree = app_commands.CommandTree(self)

    # In this basic example, we just synchronize the app commands to one guild.
    # Instead of specifying a guild to every command, we copy over our global commands instead.
    # By doing so, we don't have to wait up to an hour until they are shown to
    # the end-user.
    async def setup_hook(self):
        # This copies the global commands over to your guild.
        self.tree.copy_global_to(guild=MY_GUILD)
        await self.tree.sync(guild=MY_GUILD)

intents = discord.Intents.default()
client = MyClient(intents=intents)



def prestart():
    global running
    if (running is not None):
        print("Killing game.")
        os.killpg(os.getpgid(running.pid), signal.SIGINT)
        running.wait()
    print(str(update_command))
    running = subprocess.Popen(
        str(update_command),
        start_new_session=True, shell=True)
    running.wait()
    running = None


def kill():
    if (running is not None):
        print("Killing game.")
        os.killpg(os.getpgid(running.pid), signal.SIGINT)
        running.wait()

atexit.register(kill)

@client.tree.command()
async def stop(interaction: discord.Interaction):
    """Stops currently running game."""
    global running
    await interaction.response.defer()
    prestart()
    try:
        kill()
        running = None
    except:
        await interaction.response.send_message('Failed.')
        return
    await client.change_presence(activity=discord.Game(name="NOTHING!"))
    await interaction.followup.send('Stopped currently running game.')


@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')
    await client.change_presence(activity=discord.Game(name="NOTHING!"))


@client.tree.command(name="start", description="Starts specified game.")
@app_commands.describe(game="The game to start.")
@app_commands.choices(game=choices)
async def start_game(interaction: discord.Interaction, game: str) -> None:
    index = name.index(game)
    global running
    await interaction.response.defer()
    prestart()
    try:
        running = subprocess.Popen(
            str(command[index]),
            shell=True,
            start_new_session=True
            )
    except:
        await interaction.followup.send(f'Failed to start {game}.')
        return
    await interaction.followup.send(f'{game} started.')
    await client.change_presence(activity=discord.Game(game))


client.run(str(BOT_ID))
