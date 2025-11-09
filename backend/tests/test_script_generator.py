"""Tests for script generator service."""

import pytest
from app.services.script_generator import ScriptGenerator
from app.models.video import Character, Tone, VideoRequest


class TestScriptGenerator:
    """Tests for ScriptGenerator service."""

    def test_generate_santa_script(self, sample_video_request):
        """Test generating Santa Claus script."""
        request = VideoRequest(**sample_video_request)
        script = ScriptGenerator.generate_script(request)

        assert "Santa Claus" in script
        assert request.name in script
        assert request.achievement in script
        assert "Ho ho ho" in script

    def test_generate_wisemen_script(self, sample_video_request_wisemen):
        """Test generating Wise Men script."""
        request = VideoRequest(**sample_video_request_wisemen)
        script = ScriptGenerator.generate_script(request)

        assert "Melchor" in script or "Reyes Magos" in script
        assert request.name in script
        assert request.achievement in script

    def test_script_includes_wish(self, sample_video_request):
        """Test that script includes the wish."""
        request = VideoRequest(**sample_video_request)
        script = ScriptGenerator.generate_script(request)

        assert request.wish in script

    def test_script_includes_parent_message(self, sample_video_request):
        """Test that script includes parent message if provided."""
        request = VideoRequest(**sample_video_request)
        script = ScriptGenerator.generate_script(request)

        assert request.message in script

    def test_script_without_parent_message(self, sample_video_request):
        """Test script generation without parent message."""
        del sample_video_request["message"]
        request = VideoRequest(**sample_video_request)
        script = ScriptGenerator.generate_script(request)

        # Should not crash, script should still be generated
        assert len(script) > 0
        assert request.name in script

    def test_warm_tone_greeting(self):
        """Test warm tone greeting."""
        request = VideoRequest(
            character=Character.SANTA,
            name="Test",
            age=5,
            achievement="being great",
            wish="a toy",
            tone=Tone.WARM
        )
        script = ScriptGenerator.generate_script(request)
        assert "Hola" in script or "Test" in script

    def test_cheerful_tone_greeting(self):
        """Test cheerful tone greeting."""
        request = VideoRequest(
            character=Character.SANTA,
            name="Test",
            age=5,
            achievement="being great",
            wish="a toy",
            tone=Tone.CHEERFUL
        )
        script = ScriptGenerator.generate_script(request)
        assert "Test" in script

    def test_script_not_empty(self, sample_video_request):
        """Test that generated script is not empty."""
        request = VideoRequest(**sample_video_request)
        script = ScriptGenerator.generate_script(request)

        assert len(script) > 100  # Should be a reasonable length

    def test_script_has_multiple_paragraphs(self, sample_video_request):
        """Test that script has structure (multiple paragraphs)."""
        request = VideoRequest(**sample_video_request)
        script = ScriptGenerator.generate_script(request)

        # Should have line breaks indicating structure
        assert "\n" in script
