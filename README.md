# game-swapper
A tool for changing the currently running game on a server, via a discord bot.
This was initially made for my personal server but was refactored to be usable by anyone.

## How to use:
### Setup bot.ini
Put your Discord server's Server ID (which can be obtained by right clicking on your server with your client set to developer mode) and your Discord bot's token into a bot.ini file, following the format shown in the example.bot.ini file. Optionally you can also add an update command to your bot.ini, which is run before each game start. 
### Setup games.csv
To add games to the bot: put the game's name and the command to run the game in a games.csv file, following the formatting shown in example.games.csv. Each game should be on its own line.
