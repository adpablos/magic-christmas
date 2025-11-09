"""Script generation for personalized video messages."""

from typing import Dict
from app.models.video import Character, Tone, VideoRequest


class ScriptGenerator:
    """Generate personalized scripts for video messages."""

    @staticmethod
    def generate_script(request: VideoRequest) -> str:
        """
        Generate a personalized script based on the request.

        Args:
            request: Video request with child details

        Returns:
            Personalized script text
        """
        if request.character == Character.SANTA:
            return ScriptGenerator._generate_santa_script(request)
        else:
            return ScriptGenerator._generate_wisemen_script(request)

    @staticmethod
    def _generate_santa_script(request: VideoRequest) -> str:
        """Generate Santa Claus script."""
        greeting = ScriptGenerator._get_greeting(request.tone)

        script_parts = [
            f"{greeting} {request.name}!",
            "",
            f"Ho ho ho! Es Santa Claus, llamándote desde el Polo Norte.",
            f"He estado revisando mi lista, y quiero decirte que estoy muy orgulloso de ti.",
            "",
            f"Sé que este año {request.achievement}. ¡Eso es maravilloso, {request.name}!",
            f"Cuando haces cosas así, tu nombre brilla con una luz especial en mi lista de niños buenos.",
            "",
        ]

        if request.wish:
            script_parts.extend([
                f"También me han contado que {request.wish}.",
                f"Voy a hablar con mis elfos para ver qué podemos preparar para ti.",
                "",
            ])

        if request.message:
            script_parts.extend([
                f"Tus papás me enviaron un mensaje especial. Dijeron que {request.message}.",
                f"Qué afortunado eres de tener una familia que te quiere tanto.",
                "",
            ])

        script_parts.extend([
            f"Sigue siendo ese niño maravilloso que eres, {request.name}.",
            f"¡La Navidad está cada vez más cerca!",
            "",
            f"Ho ho ho! ¡Feliz Navidad!",
        ])

        return "\n".join(script_parts)

    @staticmethod
    def _generate_wisemen_script(request: VideoRequest) -> str:
        """Generate Three Wise Men script."""
        greeting = ScriptGenerator._get_greeting(request.tone)

        script_parts = [
            f"{greeting} {request.name}.",
            "",
            f"Soy Melchor, uno de los Reyes Magos de Oriente.",
            f"Junto con Gaspar y Baltasar, hemos estado siguiendo la estrella",
            f"y preparando los regalos para todos los niños buenos.",
            "",
            f"Hemos sabido que este año {request.achievement}.",
            f"Estamos muy impresionados, {request.name}. Eso demuestra que eres un niño muy especial.",
            "",
        ]

        if request.wish:
            script_parts.extend([
                f"También nos han contado que {request.wish}.",
                f"Mis compañeros y yo tomaremos nota de esto mientras preparamos nuestro viaje.",
                "",
            ])

        if request.message:
            script_parts.extend([
                f"Tus padres nos enviaron un mensaje. Nos dijeron que {request.message}.",
                f"Es hermoso ver cuánto te quieren y aprecian.",
                "",
            ])

        script_parts.extend([
            f"Sigue siendo ese niño maravilloso, {request.name}.",
            f"La noche del 5 de enero, estaremos en camino.",
            "",
            f"¡Felices Reyes!",
        ])

        return "\n".join(script_parts)

    @staticmethod
    def _get_greeting(tone: Tone) -> str:
        """Get appropriate greeting based on tone."""
        greetings: Dict[Tone, str] = {
            Tone.WARM: "Hola",
            Tone.CHEERFUL: "¡Hola",
            Tone.GENTLE: "Querido",
        }
        return greetings.get(tone, "Hola")
