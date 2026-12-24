import discord
from discord import app_commands
import subprocess
import os
import signal
import atexit
running = None
GUILD_ID = None
BOT_ID = None
update_command = None

def setup():
    try:
        #Read each line of the ini and update the parameters from it.
        with open("./bot.ini", "r") as cfg:
            for line in cfg:
                temp = line.split("=")
                if ((temp[0] or temp[1]) is not None):
                    temp[1] = temp[1].replace("\n", "")
                    temp[0] = temp[0].replace(" ", "")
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
        #If it fails to read the ini then terminate the program.
        print("Failed to read config file. Stopping.")
        quit()
    try:
        #Read each game and command from the csv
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

                #If the list from the csv is empty then stop the program.
                if(not name):
                    print("There are no games in the games file. Stopping.")
                    quit()

                #Sort the commands for neatness
                for x in sorted(name):
                    choices.append(app_commands.Choice(name=str(x),value=(x)))
    except:
        print("Failed to read games file. Stopping")
        quit()

#Run the just defined setup function
setup()

#Discord.py setup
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


#This function runs before starting any game, stops the running game and runs the update_command if provided.
def prestart():
    global running
    kill()
    if(update_command is not None):
        try:
            await client.change_presence(activity=discord.Game(name="UPDATING!"))
            running = subprocess.Popen(
                str(update_command),
                start_new_session=True, shell=True)
            running.wait()
            running = None
        except:
            print("Failed to run update command.")

#Stops the running game, self explanitory.
def kill():
    global running
    if (running is not None):
        print("Killing game.")
        os.killpg(os.getpgid(running.pid), signal.SIGINT)
        running.wait()
        running = None

#Registers for atexit in order to stop the currently running game when the bot is stopped.
atexit.register(kill)

@client.tree.command(name="stop", description="Stops the currently running game.")
async def stop(interaction: discord.Interaction):
    #So discord doesn't timeout the response, tell it to defer
    await interaction.response.defer()
    try:
        kill()
    except:
        await interaction.response.send_message('Failed.')
        return
    await client.change_presence(activity=discord.Game(name="NOTHING!"))
    await interaction.followup.send('Stopped currently running game.')



@client.tree.command(name="start", description="Starts specified game.")
@app_commands.describe(game="The game to start.")
@app_commands.choices(game=choices)
async def start_game(interaction: discord.Interaction, game: str) -> None:
    #Get the index of the command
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

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')
    await client.change_presence(activity=discord.Game(name="NOTHING!"))

client.run(str(BOT_ID))
