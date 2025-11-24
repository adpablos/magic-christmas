"""Tests for script generator service."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.models.video import Character, Tone, VideoRequest
from app.services.script_generator import ScriptGenerator


class TestScriptGenerator:
    """Tests for ScriptGenerator service."""

    @pytest.fixture
    def mock_openai_client(self):
        """Mock OpenAI client."""
        with patch("app.services.script_generator.AsyncOpenAI") as mock:
            client_instance = MagicMock()
            mock.return_value = client_instance
            
            # Mock completion response
            mock_response = MagicMock()
            mock_message = MagicMock()
            mock_message.content = "Ho ho ho! Merry Christmas!"
            mock_choice = MagicMock()
            mock_choice.message = mock_message
            mock_response.choices = [mock_choice]
            
            client_instance.chat.completions.create = AsyncMock(return_value=mock_response)
            yield client_instance

    @pytest.mark.asyncio
    async def test_generate_script_success(self, mock_openai_client, sample_video_request):
        """Test successful script generation."""
        generator = ScriptGenerator()
        request = VideoRequest(**sample_video_request)

        script = await generator.generate_script(
            character=request.character,
            name=request.name,
            age=request.age,
            achievement=request.achievement,
            wish=request.wish,
            tone=request.tone.value,
            special_message=request.message
        )

        assert script == "Ho ho ho! Merry Christmas!"
        mock_openai_client.chat.completions.create.assert_called_once()
        
        # Verify prompt construction arguments in call
        call_args = mock_openai_client.chat.completions.create.call_args
        assert call_args.kwargs["model"] == "gpt-4o-mini"
        messages = call_args.kwargs["messages"]
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"
        assert request.name in messages[1]["content"]

    @pytest.mark.asyncio
    async def test_generate_script_failure(self, mock_openai_client, sample_video_request):
        """Test failure handling when OpenAI API fails."""
        mock_openai_client.chat.completions.create.side_effect = Exception("API Error")
        
        generator = ScriptGenerator()
        request = VideoRequest(**sample_video_request)

        with pytest.raises(Exception) as excinfo:
            await generator.generate_script(
                character=request.character,
                name=request.name,
                age=request.age,
                achievement=request.achievement,
                wish=request.wish,
                tone=request.tone.value
            )
        
        assert "API Error" in str(excinfo.value)

    def test_create_santa_prompt_structure(self):
        """Test prompt construction logic."""
        generator = ScriptGenerator()
        prompt = generator._create_santa_prompt(
            name="Lucas",
            age=6,
            achievement="learned to read",
            wish="wants a bike",
            tone="cheerful",
            special_message="Be nice to sister"
        )

        assert "Lucas" in prompt
        assert "6 years old" in prompt
        assert "learned to read" in prompt
        assert "wants a bike" in prompt
        assert "jolly" in prompt  # Cheerful tone description
        assert "Be nice to sister" in prompt