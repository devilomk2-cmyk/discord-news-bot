import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import logging
import random
import aiohttp
import json
from datetime import datetime, timedelta
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot configuration - Use environment variables for security
BOT_TOKEN = os.getenv('BOT_TOKEN', 'MTQyNzU2MTk1NDk4MTA1NjU4Mw.G2pNCM.xDcr95kDfodIzuNFWLBmjh1p6Al0AK4pGJ1o5w')
SERVER_INVITE = "https://discord.gg/UdpWnwFM"
OWNER_ID = "Dv.i0"  # معرف المالك

# Global variable to track if news sending should stop
news_sending_active = False

# Create bot instance with intents
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    """Event triggered when bot is ready"""
    logger.info(f'{bot.user} has connected to Discord!')
    print(f'{bot.user} is online and ready!')
    
    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.tree.command(name="news", description="Send news message to all DM members")
async def news(interaction: discord.Interaction, text: str):
    """
    Slash command to send news to all DM members
    Usage: /news <message>
    """
    global news_sending_active
    print(f"📢 News command received from {interaction.user}")
    try:
        # Check if user has permission to use this command (admin or owner)
        user_name = str(interaction.user)
        display_name = interaction.user.display_name
        username = interaction.user.name
        
        # Multiple ways to check if user is owner
        is_owner = (
            user_name == "dv.i0" or 
            user_name == "Dv.i0" or 
            display_name == "RN | Devil" or 
            username == "dv.i0" or
            username == "Dv.i0" or
            "dv.i0" in user_name.lower() or
            "dv.i0" in username.lower() or
            "devil" in display_name.lower()
        )
        
        if not interaction.user.guild_permissions.administrator and not is_owner:
            await interaction.response.send_message(f"❌ تحتاج صلاحيات الإدارة أو أن تكون المالك لاستخدام هذا الأمر!\n\nالمستخدم: {user_name}\nالاسم المعروض: {display_name}\nالمعرف: {username}", ephemeral=True)
            return
        
        # Set news sending as active
        news_sending_active = True
        
        # Add the server invite to the message
        full_message = f"{text}\n\n🔗 انضم إلى سيرفرنا: https://discord.gg/UdpWnwFM"
        
        # Get all members in the guild
        all_members = [member for member in interaction.guild.members if not member.bot and member != interaction.user]
        members = all_members  # We'll try to send to all, but some might fail
        dm_count = 0
        failed_dms = 0
        
        # Send initial response with total count
        initial_message = await interaction.response.send_message(
            f"📢 بدء إرسال الأخبار...\n"
            f"👥 إجمالي الأعضاء في السيرفر: {len(all_members)}\n"
            f"📤 سيتم محاولة الإرسال لجميع الأعضاء", 
            ephemeral=True
        )
        
        # Send DM to each member
        for i, member in enumerate(members, 1):
            # Check if news sending was stopped
            if not news_sending_active:
                await interaction.edit_original_response(content="⏹️ تم إيقاف إرسال الأخبار بواسطة المستخدم!")
                return
                
            try:
                # Try to send DM
                await member.send(full_message)
                dm_count += 1
                logger.info(f"Sent DM to {member.name}")
                
                # Update progress every 5 messages for better visibility
                if i % 5 == 0 or i == len(members):
                    # Create visual progress bar
                    progress_percent = int((i / len(members)) * 100)
                    progress_bar = "█" * (progress_percent // 5) + "░" * (20 - (progress_percent // 5))
                    progress = f"📤 **التقدم:** {i}/{len(members)} ({progress_percent}%)\n`{progress_bar}`\n✅ نجح: {dm_count} | ❌ فشل: {failed_dms}\n👥 إجمالي الأعضاء: {len(all_members)}\n\n⏹️ استخدم `/stop` لإيقاف الإرسال"
                    await interaction.edit_original_response(content=progress)
                
                # Very fast delay to avoid rate limits
                await asyncio.sleep(0.01)
                
            except discord.Forbidden:
                # User has DMs disabled
                failed_dms += 1
                logger.warning(f"Could not send DM to {member.name} - DMs disabled")
            except Exception as e:
                failed_dms += 1
                logger.error(f"Error sending DM to {member.name}: {e}")
        
        # Set news sending as inactive
        news_sending_active = False
        
        # Send completion message
        final_message = f"✅ تم إرسال الأخبار بنجاح!\n📊 **الإحصائيات:**\n• تم الإرسال بنجاح: {dm_count} رسالة\n• فشل الإرسال: {failed_dms} رسالة\n• إجمالي الأعضاء في السيرفر: {len(all_members)}\n• تم محاولة الإرسال لـ: {len(members)} عضو"
        await interaction.edit_original_response(content=final_message)
        
    except Exception as e:
        logger.error(f"Error in news command: {e}")
        await interaction.response.send_message(f"❌ حدث خطأ: {str(e)}", ephemeral=True)

@bot.tree.command(name="test", description="Test command to verify bot is working")
async def test(interaction: discord.Interaction):
    """Test command to check if bot is responding"""
    print(f"🧪 Test command received from {interaction.user}")
    await interaction.response.send_message(f"🤖 البوت يعمل بشكل مثالي! انضم إلى سيرفرنا: https://discord.gg/UdpWnwFM", ephemeral=True)

@bot.tree.command(name="stop", description="Stop the current news sending process")
async def stop(interaction: discord.Interaction):
    """Stop the current news sending process"""
    global news_sending_active
    print(f"⏹️ Stop command received from {interaction.user}")
    
    # Check if user has permission to use this command (admin or owner)
    user_name = str(interaction.user)
    display_name = interaction.user.display_name
    username = interaction.user.name
    
    # Multiple ways to check if user is owner
    is_owner = (
        user_name == "dv.i0" or 
        user_name == "Dv.i0" or 
        display_name == "RN | Devil" or 
        username == "dv.i0" or
        username == "Dv.i0" or
        "dv.i0" in user_name.lower() or
        "dv.i0" in username.lower() or
        "devil" in display_name.lower()
    )
    
    if not interaction.user.guild_permissions.administrator and not is_owner:
        await interaction.response.send_message(f"❌ تحتاج صلاحيات الإدارة أو أن تكون المالك لاستخدام هذا الأمر!", ephemeral=True)
        return
    
    if news_sending_active:
        news_sending_active = False
        await interaction.response.send_message("⏹️ تم إيقاف إرسال الأخبار بنجاح!", ephemeral=True)
    else:
        await interaction.response.send_message("ℹ️ لا يوجد عملية إرسال أخبار نشطة حالياً.", ephemeral=True)

@bot.tree.command(name="owner", description="Owner only command")
async def owner(interaction: discord.Interaction):
    """Owner only command"""
    user_name = str(interaction.user)
    display_name = interaction.user.display_name
    is_owner = (user_name == "dv.i0" or user_name == "Dv.i0" or display_name == "RN | Devil" or "dv.i0" in user_name.lower())
    
    if not is_owner:
        await interaction.response.send_message("❌ هذا الأمر للمالك فقط!", ephemeral=True)
        return
    
    await interaction.response.send_message("👑 مرحباً يا مالك البوت! البوت تحت سيطرتك الكاملة! 🚀", ephemeral=True)

@bot.command(name='ping')
async def ping(ctx):
    """Simple ping command to test if bot is responding"""
    print(f"🏓 Ping command received from {ctx.author}")
    await ctx.send(f"🏓 Pong! Bot is working! Latency: {round(bot.latency * 1000)}ms")

@bot.event
async def on_command_error(ctx, error):
    """Handle command errors"""
    if isinstance(error, commands.CommandNotFound):
        return
    logger.error(f"Command error: {error}")

@bot.event
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    """Handle slash command errors"""
    logger.error(f"Slash command error: {error}")
    if not interaction.response.is_done():
        await interaction.response.send_message("❌ حدث خطأ أثناء معالجة الأمر.", ephemeral=True)
    else:
        await interaction.followup.send("❌ حدث خطأ أثناء معالجة الأمر.", ephemeral=True)

if __name__ == "__main__":
    try:
        print("🚀 Starting Discord News Bot...")
        logger.info("Starting Discord News Bot...")
        print(f"📋 Bot Token: {BOT_TOKEN[:20]}...")
        print("🔄 Attempting to connect to Discord...")
        bot.run(BOT_TOKEN)
    except Exception as e:
        print(f"❌ Error starting bot: {e}")
        logger.error(f"Failed to start bot: {e}")
        input("Press Enter to exit...")
