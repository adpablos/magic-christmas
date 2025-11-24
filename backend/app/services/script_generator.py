"""OpenAI service for generating personalized Christmas scripts using GPT-4o mini."""

import logging

from openai import AsyncOpenAI

from app.core.config import settings
from app.models.video import Character

logger = logging.getLogger(__name__)


class ScriptGenerator:
    """Service for generating personalized Christmas scripts using OpenAI."""
    # pylint: disable=too-few-public-methods

    def __init__(self):
        """Initialize the OpenAI service."""
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = "gpt-4o-mini"  # Most affordable with good quality

    async def generate_script(
        self,
        character: Character,
        name: str,
        age: int,
        achievement: str,
        wish: str,
        tone: str = "warm",
        special_message: str | None = None
    ) -> str:
        """
        Generate a personalized Christmas script using GPT-4o mini.

        Args:
            character: Character type (santa)
            name: Child's name
            age: Child's age
            achievement: Recent achievement to celebrate
            wish: Christmas wish to acknowledge
            tone: Tone of the message (warm, cheerful, gentle)
            special_message: Optional special message from parents

        Returns:
            Generated script text (30-45 seconds spoken)

        Raises:
            Exception: If OpenAI API call fails
        """
        # pylint: disable=too-many-arguments,too-many-positional-arguments
        try:
            if character == Character.SANTA:
                prompt = self._create_santa_prompt(name, age, achievement, wish, tone, special_message)
            else:
                prompt = self._create_santa_prompt(name, age, achievement, wish, tone, special_message)

            logger.info("Generating %s script for %s using GPT-4o mini", character.value, name)

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a creative writer specializing in personalized Christmas messages."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.8,  # Creative but not too random
                max_tokens=200,   # ~150 words max for 45 seconds
                top_p=0.9
            )

            script = response.choices[0].message.content.strip()
            logger.info("Generated script (%d chars): %s...", len(script), script[:100])

            return script

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to generate script with OpenAI: %s", e)
            raise

    def _create_santa_prompt(
        self,
        name: str,
        age: int,
        achievement: str,
        wish: str,
        tone: str = "warm",
        special_message: str | None = None
    ) -> str:
        """Create the prompt for Santa Claus scripts."""
        # pylint: disable=too-many-arguments,too-many-positional-arguments

        # Determine tone description
        tone_guidance = {
            "warm": "warm and caring, like a loving grandparent",
            "cheerful": "extra jolly and enthusiastic, full of Christmas spirit",
            "gentle": "soft, tender and comforting"
        }.get(tone, "warm and caring")

        # Build the prompt with all available information
        prompt_parts = [
            f"You are Santa Claus creating a personal video message for a {age}-year-old child named {name}.",
            "",
            "Child's Information:",
            f"- Name: {name}",
            f"- Age: {age} years old",
            f"- Recent achievement: {achievement}",
            f"- Christmas wish: {wish}",
        ]

        if special_message:
            prompt_parts.append(f"- Special message from parents: {special_message}")

        prompt_parts.extend([
            "",
            f"Tone: {tone_guidance}",
            "",
            "Requirements:",
            "1. Speak naturally as Santa in first person ('I've been watching', 'I'm so proud')",
            f"2. Mention the child's age naturally (e.g., 'Now that you're {age}', 'For a {age}-year-old')",
            "3. Celebrate their specific achievement with genuine pride and enthusiasm",
            "4. Acknowledge their Christmas wish warmly (don't promise, but show you're listening)",
        ])

        if special_message:
            prompt_parts.append(
                "5. Naturally incorporate the parents' special message "
                "(they wanted Santa to tell you this)"
            )

        prompt_parts.extend([
            f"{6 if special_message else 5}. Include 1-2 'ho ho ho' at natural moments",
            f"{7 if special_message else 6}. Use simple, conversational language perfect for a {age}-year-old",
            f"{8 if special_message else 7}. Make it feel personal and magical, not generic",
            f"{9 if special_message else 8}. Keep under 120 words for video length",
            f"{10 if special_message else 9}. End with a warm Christmas blessing",
            "",
            "Output ONLY the script text, no stage directions or explanations."
        ])

        return "\n".join(prompt_parts)
