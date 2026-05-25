# tg @skladmaterialov
# version 1
import subprocess

parser_process = subprocess.Popen(["python", "parser.py"])

bot_process = subprocess.Popen(["python", "bot.py"])

try:
    parser_process.wait()
    bot_process.wait()
except KeyboardInterrupt:
    parser_process.terminate()
    bot_process.terminate()