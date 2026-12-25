# game-swapper
### Made using [discord.py](https://github.com/Rapptz/discord.py)
A tool for changing the currently running game on a server, via a discord bot.  
This was initially made for my personal server but was refactored to be usable by anyone.  
Proudly made without the use of Generative AI.
## Setup
>[!Warning]
>Tested on Python 3.13.5 on Debian 13 Linux, it may not work on other Python versions and likely will not work on non-Linux OS.  
### Installation
 Follow the installation instructions for discord.py without voice support, which can be found [here](https://github.com/Rapptz/discord.py#installing), then download or clone this git repository onto your device.
### Setup bot.ini
Put your Discord server's Server ID (which can be obtained by right clicking on your server with your client set to developer mode) and your Discord bot's token into a bot.ini file, following the format shown in the example.bot.ini file. Optionally you can also add an update command to your bot.ini, which is run before each game start.  


**bot.ini Example:**  
```GUILD_ID = 560557845993488386```  
```BOT_ID = long string of letters and numbers```  
```UPDATE_COMMAND = /usr/games/steamcmd +runscript ./example.txt```
### Setup games.csv
>[!Warning]
>Discord only supports up to 25 entries in a parameter list, due to this only 25 games are supported.

To add games to the bot: put the game's name and the command to run the game in a games.csv file, following the formatting shown in example.games.csv. Each game should be on its own line.  
  
**games.csv Example:**  
```name,command```  
```Open Fortress,/opt/srcds2013/srcds_run -console -game open_fortress```  
```Team Fortress 2,/opt/tf2ds/srcds_run_64 -console -game tf```
