import discord
from discord.ext import commands
from discord import app_commands, ui
from dotenv import load_dotenv
import os
from datetime import datetime

from steam import search_game_smart, init_local_database
from db import cursor, conn

load_dotenv()

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


def get_score_color(score):
    """Get color based on review score"""
    if score >= 9:
        return discord.Color.gold()  # Masterpiece
    elif score >= 7.5:
        return discord.Color.green()  # Great
    elif score >= 6:
        return discord.Color.blue()  # Good
    elif score >= 4:
        return discord.Color.orange()  # Okay
    else:
        return discord.Color.red()  # Poor


def get_score_emoji(score):
    """Get star rating based on score - just placeholder"""
    return ""


def format_aspect_rating(score):
    """Format aspect rating as stars"""
    filled = int(score / 2)
    empty = 5 - filled
    return "★" * filled + "○" * empty


# =======================
# DUPLICATE REVIEW VIEW
# =======================
class DuplicateReviewView(ui.View):
    def __init__(self, interaction, final_title, existing_review_data, new_review_data):
        super().__init__()
        self.interaction = interaction
        self.final_title = final_title
        self.existing_data = existing_review_data
        self.new_data = new_review_data
        
    @ui.button(label="✎ Edit", style=discord.ButtonStyle.primary)
    async def edit_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.interaction.user:
            await interaction.response.send_message("❌ Only the original user can edit!", ephemeral=True)
            return
        
        # Update with new review data
        try:
            if cursor and conn:
                cursor.execute(
                    "UPDATE reviews SET score = ?, review = ?, image = ?, steam_url = ? WHERE title = ?",
                    (self.new_data["score"], self.new_data["review"], self.new_data["image"], self.new_data["url"], self.final_title)
                )
                conn.commit()
                
                confirm_embed = discord.Embed(
                    title="✓ Review Updated",
                    description=f"Your review for **{self.final_title}** has been updated!",
                    color=discord.Color.green()
                )
                await interaction.response.send_message(embed=confirm_embed, ephemeral=True)
                print(f"✓ Review updated: {self.final_title}")
        except Exception as e:
            await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)
            print(f"✗ Error updating review: {e}")
    
    @ui.button(label="◈ View", style=discord.ButtonStyle.secondary)
    async def view_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.interaction.user:
            await interaction.response.send_message("❌ Only the original user can view!", ephemeral=True)
            return
        
        # Show existing review
        embed = discord.Embed(
            title=f"► {self.final_title}",
            description=f"```\n{self.existing_data['review']}\n```",
            color=get_score_color(self.existing_data["score"]),
            timestamp=datetime.now()
        )
        embed.add_field(name="◆ SCORE", value=f"**{self.existing_data['score']}/10**", inline=True)
        embed.add_field(name="⚙ PLATFORMS", value=self.existing_data.get("platforms", "Unknown"), inline=True)
        
        if self.existing_data.get("image"):
            embed.set_image(url=self.existing_data["image"])
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @ui.button(label="✖ Remove", style=discord.ButtonStyle.danger)
    async def remove_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.interaction.user:
            await interaction.response.send_message("❌ Only the original user can remove!", ephemeral=True)
            return
        
        # Delete the review
        try:
            if cursor and conn:
                cursor.execute("DELETE FROM reviews WHERE title = ?", (self.final_title,))
                conn.commit()
                
                confirm_embed = discord.Embed(
                    title="✓ Review Removed",
                    description=f"Your review for **{self.final_title}** has been deleted.",
                    color=discord.Color.red()
                )
                await interaction.response.send_message(embed=confirm_embed, ephemeral=True)
                print(f"✓ Review removed: {self.final_title}")
        except Exception as e:
            await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)
            print(f"✗ Error removing review: {e}")
    
    @ui.button(label="⊘ Cancel", style=discord.ButtonStyle.secondary)
    async def cancel_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.interaction.user:
            await interaction.response.send_message("❌ Only the original user can cancel!", ephemeral=True)
            return
        
        cancel_embed = discord.Embed(
            title="⊘ Cancelled",
            description="Review submission cancelled.",
            color=discord.Color.greyple()
        )
        await interaction.response.send_message(embed=cancel_embed, ephemeral=True)


# =======================
# SMART REVIEW COMMAND
# =======================
@bot.tree.command(name="review")
async def review(
    interaction, 
    title: str, 
    score: float, 
    review: str,
    art_direction: float = None,
    gameplay: float = None,
    story: float = None,
    audio: float = None,
    replayability: float = None
):
    """Submit a game review with optional aspect ratings"""
    
    # Defer the response to give time for searching
    await interaction.response.defer()
    
    game = search_game_smart(title)

    final_title = game["name"] if game else title
    image = game["image"] if game else None
    url = game["url"] if game else None
    platforms = game["platforms"] if game else "Unknown"

    # Validate score
    score = max(0, min(score, 10))
    
    # Check if already reviewed
    already_reviewed = False
    existing_review = None
    if cursor and conn:
        try:
            cursor.execute("SELECT score, review, image, steam_url FROM reviews WHERE title = ?", (final_title,))
            result = cursor.fetchone()
            if result:
                already_reviewed = True
                existing_review = {
                    "score": result[0],
                    "review": result[1],
                    "image": result[2],
                    "url": result[3],
                    "platforms": platforms
                }
        except Exception as e:
            print(f"✗ Error checking for existing review: {e}")
    
    # If duplicate found, show dialog with options
    if already_reviewed and existing_review:
        new_review_data = {
            "score": score,
            "review": review,
            "image": image,
            "url": url
        }
        
        dialog_embed = discord.Embed(
            title="⚠ ALREADY REVIEWED",
            description=f"You've already submitted a review for **{final_title}**!\n\nWhat would you like to do?",
            color=discord.Color.orange()
        )
        dialog_embed.add_field(
            name="Current Review",
            value=f"Score: **{existing_review['score']}/10**",
            inline=False
        )
        
        view = DuplicateReviewView(interaction, final_title, existing_review, new_review_data)
        await interaction.followup.send(embed=dialog_embed, view=view)
        return

    # Create the main embed
    embed = discord.Embed(
        title=f"► {final_title}",
        description=f"```\n{review}\n```",
        color=get_score_color(score),
        timestamp=datetime.now()
    )

    # Add main review info
    embed.add_field(
        name="◆ SCORE",
        value=f"**{score}/10**",
        inline=True
    )

    embed.add_field(
        name="⚙ PLATFORMS",
        value=platforms,
        inline=True
    )

    # Add aspect ratings if provided
    aspects = []
    if art_direction is not None:
        art_direction = max(0, min(art_direction, 10))
        aspects.append(("◊ Art Direction", f"{art_direction}/10 {format_aspect_rating(art_direction)}"))
    
    if gameplay is not None:
        gameplay = max(0, min(gameplay, 10))
        aspects.append(("► Gameplay", f"{gameplay}/10 {format_aspect_rating(gameplay)}"))
    
    if story is not None:
        story = max(0, min(story, 10))
        aspects.append(("◈ Story", f"{story}/10 {format_aspect_rating(story)}"))
    
    if audio is not None:
        audio = max(0, min(audio, 10))
        aspects.append(("▌ Audio", f"{audio}/10 {format_aspect_rating(audio)}"))
    
    if replayability is not None:
        replayability = max(0, min(replayability, 10))
        aspects.append(("↻ Replayability", f"{replayability}/10 {format_aspect_rating(replayability)}"))

    if aspects:
        embed.add_field(name="▌ ASPECT RATINGS", value="", inline=False)
        for aspect_name, aspect_value in aspects:
            embed.add_field(name=aspect_name, value=aspect_value, inline=True)

    # Add game link if available
    if url:
        embed.add_field(
            name="◈ GAME LINK",
            value=f"[Click here to view]({url})",
            inline=False
        )

    # Set image if available
    if image:
        embed.set_image(url=image)

    # Add footer
    embed.set_footer(
        text=f"Review submitted",
        icon_url=interaction.user.avatar.url if interaction.user.avatar else None
    )

    # Set author as the reviewer
    embed.set_author(
        name=interaction.user.name,
        icon_url=interaction.user.avatar.url if interaction.user.avatar else None
    )

    await interaction.followup.send(embed=embed)

    # Save to database with error handling
    try:
        if cursor and conn:
            # Insert new review (duplicates handled above with button view)
            cursor.execute(
                "INSERT INTO reviews (title, score, review, image, steam_url) VALUES (?, ?, ?, ?, ?)",
                (final_title, score, review, image, url)
            )
            conn.commit()
            print(f"✓ Review saved: {final_title}")
        else:
            print(f"✗ Database connection not available")
    except Exception as e:
        print(f"✗ Error saving review: {e}")
        try:
            conn.rollback()
        except:
            pass


# =======================
# VIEW REVIEWS COMMAND
# =======================
@bot.tree.command(name="reviews")
async def view_reviews(interaction):
    """View all reviews submitted"""
    
    try:
        if not cursor or not conn:
            embed = discord.Embed(
                title="✗ Database Error",
                description="Database connection is not available",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        cursor.execute("SELECT title, score, review, image FROM reviews ORDER BY rowid DESC LIMIT 10")
        reviews = cursor.fetchall()

        if not reviews:
            embed = discord.Embed(
                title="◊ No reviews yet",
                description="Be the first to submit a review!",
                color=discord.Color.greyple()
            )
            await interaction.response.send_message(embed=embed)
            return

        # Create a summary embed
        embed = discord.Embed(
            title="◆ Latest Game Reviews",
            description=f"Showing **{len(reviews)} recent reviews**",
            color=discord.Color.purple(),
            timestamp=datetime.now()
        )

        for idx, (game_title, score, review_text, image) in enumerate(reviews, 1):
            review_snippet = review_text[:100] + "..." if len(review_text) > 100 else review_text
            
            embed.add_field(
                name=f"{idx}. {game_title}",
                value=f"**Score:** {score}/10\n**Review:** {review_snippet}",
                inline=False
            )

        embed.set_footer(text="► Use /review to submit your own review!")
        await interaction.response.send_message(embed=embed)
    
    except Exception as e:
        print(f"✗ Error retrieving reviews: {e}")
        embed = discord.Embed(
            title="✗ Error",
            description=f"Failed to retrieve reviews: {str(e)}",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)


# =======================
# DIAGNOSTIC COMMAND
# =======================
@bot.tree.command(name="status")
async def status_check(interaction):
    """Check bot and database status"""
    
    # Check database connection
    db_status = "✓ Connected" if cursor and conn else "✗ Disconnected"
    
    try:
        if cursor and conn:
            cursor.execute("SELECT COUNT(*) FROM reviews")
            count = cursor.fetchone()[0]
            db_info = f"{db_status}\n{count} reviews stored"
        else:
            db_info = db_status
    except Exception as e:
        db_info = f"✗ Error: {str(e)}"
    
    embed = discord.Embed(
        title="▌ Bot Status",
        color=discord.Color.green() if "Connected" in db_status else discord.Color.red()
    )
    
    embed.add_field(name="◆ Database", value=db_info, inline=False)
    embed.add_field(name="► Bot Version", value="1.0 - RAWG Powered", inline=True)
    
    await interaction.response.send_message(embed=embed)


# =======================
# REMOVE REVIEW COMMAND
# =======================
@bot.tree.command(name="remove")
async def remove_review(interaction, game: str):
    """Remove a review by game title"""
    
    try:
        if not cursor or not conn:
            embed = discord.Embed(
                title="✗ Database Error",
                description="Database connection is not available",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        # Find the game
        cursor.execute("SELECT COUNT(*) FROM reviews WHERE title LIKE ?", (f"%{game}%",))
        count = cursor.fetchone()[0]
        
        if count == 0:
            embed = discord.Embed(
                title="✗ Not Found",
                description=f"No review found for **{game}**",
                color=discord.Color.orange()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        # Delete the review
        cursor.execute("DELETE FROM reviews WHERE title LIKE ?", (f"%{game}%",))
        conn.commit()
        
        embed = discord.Embed(
            title="✓ Review Removed",
            description=f"Deleted review for **{game}**",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed)
        print(f"✓ Review removed: {game}")
        
    except Exception as e:
        embed = discord.Embed(
            title="✗ Error",
            description=f"Failed to remove review: {str(e)}",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
        print(f"✗ Error removing review: {e}")


# =======================
# EDIT REVIEW COMMAND
# =======================
@bot.tree.command(name="edit")
async def edit_review(interaction, game: str, new_score: float = None, new_review: str = None):
    """Edit an existing review"""
    
    try:
        if not cursor or not conn:
            embed = discord.Embed(
                title="✗ Database Error",
                description="Database connection is not available",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        # Find the game
        cursor.execute("SELECT title, score, review, image, steam_url FROM reviews WHERE title LIKE ?", (f"%{game}%",))
        result = cursor.fetchone()
        
        if not result:
            embed = discord.Embed(
                title="✗ Not Found",
                description=f"No review found for **{game}**",
                color=discord.Color.orange()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        existing_title, existing_score, existing_review, existing_image, existing_url = result
        
        # Use new values or keep old ones
        final_score = new_score if new_score is not None else existing_score
        final_review = new_review if new_review else existing_review
        
        # Validate score
        final_score = max(0, min(final_score, 10))
        
        # Update in database
        cursor.execute(
            "UPDATE reviews SET score = ?, review = ? WHERE title = ?",
            (final_score, final_review, existing_title)
        )
        conn.commit()
        
        embed = discord.Embed(
            title="✓ Review Updated",
            description=f"Review for **{existing_title}** has been updated!",
            color=discord.Color.green()
        )
        embed.add_field(name="► Old Score", value=f"**{existing_score}/10**", inline=True)
        embed.add_field(name="► New Score", value=f"**{final_score}/10**", inline=True)
        embed.add_field(name="► Review", value=f"```\n{final_review}\n```", inline=False)
        
        await interaction.response.send_message(embed=embed)
        print(f"✓ Review updated: {existing_title}")
        
    except Exception as e:
        embed = discord.Embed(
            title="✗ Error",
            description=f"Failed to update review: {str(e)}",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
        print(f"✗ Error updating review: {e}")


# =======================
# DATABASE COMMAND
# =======================
@bot.tree.command(name="database")
async def show_database(interaction):
    """View entire database of reviews"""
    
    try:
        if not cursor or not conn:
            embed = discord.Embed(
                title="✗ Database Error",
                description="Database connection is not available",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        cursor.execute("SELECT title, score, review FROM reviews ORDER BY rowid DESC")
        reviews = cursor.fetchall()
        
        if not reviews:
            embed = discord.Embed(
                title="▌ Database Empty",
                description="No reviews in database yet",
                color=discord.Color.greyple()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        # Create database overview
        embed = discord.Embed(
            title="▌ Complete Database",
            description=f"**Total Reviews: {len(reviews)}**",
            color=discord.Color.blue(),
            timestamp=datetime.now()
        )
        
        for idx, (title, score, review_text) in enumerate(reviews, 1):
            review_snippet = review_text[:80] + "..." if len(review_text) > 80 else review_text
            embed.add_field(
                name=f"{idx}. {title}",
                value=f"**Score:** {score}/10\n**Review:** {review_snippet}",
                inline=False
            )
        
        embed.set_footer(text=f"Database has {len(reviews)} total reviews")
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="✗ Error",
            description=f"Failed to retrieve database: {str(e)}",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
        print(f"✗ Error retrieving database: {e}")


@bot.event
async def on_ready():
    print(f"✓ Logged in as {bot.user}")
    print(f"► Ready to receive reviews!")
    init_local_database()
    await bot.tree.sync()


bot.run(TOKEN)