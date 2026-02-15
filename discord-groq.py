from dotenv import load_dotenv
from groq import Groq
import discord
import os

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DISCORD_TOKEN = os.getenv("TOKEN")

# Initialize Groq client
groq_client = Groq(api_key=GROQ_API_KEY)


def call_groq(question):
    completion = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"Respond like a expert to the following question: {question}"
            }
        ]
    )

    response = completion.choices[0].message.content
    #added new
    if len(response) > 2000:
        response = response[:1990] + "\n...[truncated]"

    print(response)
    return response




# Discord setup
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"We have logged in as {client.user}")

# Handle incoming messages

async def send_long_message(channel, text):
    
    #Sends long messages safely by splitting into 2000-char chunks.
    
    if len(text) <= 2000:
        await channel.send(text)
        return

    # If too long, summarize instead of splitting
    summary = summarize_text(text)
    await channel.send(summary)

#Summarizer

def summarize_text(text, max_length=1800):
    
   # Creates a readable summary instead of truncating.
    
    lines = text.split("\n")
    summary = []

    # Keep only the first 10 meaningful lines
    for line in lines:
        if len(summary) >= 10:
            break
        if line.strip():
            summary.append(line.strip())

    summary_text = "\n".join(summary)

    # For long text. If the summary is still too long, truncate it with a note.
    if len(summary_text) > max_length:
        summary_text = summary_text[:max_length] + "\n...[summary shortened]"

    return summary_text


@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith("$hello"):
        await message.channel.send("Good day!")

    if message.content.startswith("$question"):
        message_content = message.content.split("$question", 1)[1].strip()
        print(f"Question: {message_content}")

        response = call_groq(message_content)
        print("---")

       # await message.channel.send(response)
        await send_long_message(message.channel, response)


client.run(DISCORD_TOKEN)